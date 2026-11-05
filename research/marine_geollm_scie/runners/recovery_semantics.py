"""Research recovery admission using original inputs, never GOLD/object oracles.

Only a single explicit spatial task is supported. Missing/ambiguous invariants
are not completed from a model proposal. B4 remains an unguarded reviewer-only
comparison; H applies this additional deterministic gate before spatial IO.
"""
from __future__ import annotations

from dataclasses import dataclass
import copy
import hashlib
import json
import re

from shapely import wkt
from services.orchestrator.request_constraints import _query_features, _request_radius_quantities

VERSION = 'request_bound_recovery_semantics_v1'


def _json(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)


def _sha(value):
    return hashlib.sha256(_json(value).encode()).hexdigest()


@dataclass(frozen=True)
class RecoveryContract:
    """A caller-captured immutable snapshot, not a proposal-supplied receipt."""
    original_json: str
    request_json: str


def capture_recovery_contract(initial_plan, *, query, spatial_context):
    if not isinstance(query, str) or not isinstance(spatial_context, dict):
        raise TypeError('Original query and spatial context required')
    return RecoveryContract(_json(initial_plan), _json({'query': query, 'spatial_context': spatial_context}))


def _geometry(value):
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        geom = wkt.loads(value)
        if geom.is_empty or not geom.is_valid:
            return None
        return geom.wkb_hex
    except Exception:
        return None


def _canonical(signature):
    if signature is None:
        return None
    value = copy.deepcopy(signature)
    value['geometry'] = _geometry(value.get('geometry'))
    for field in ('features', 'top_target_features'):
        items = value.get(field)
        if isinstance(items, list) and all(isinstance(item, str) for item in items):
            value[field] = sorted(set(items))
    for field in ('crs', 'top_crs'):
        if isinstance(value.get(field), str):
            value[field] = re.sub(r'\s+', '', value[field]).upper()
    return value


def check_recovery_semantics(contract, revised_plan):
    # Local import avoids a module cycle; the signature is a projection only.
    from .eight_fault_recovery import semantic_signature
    if not isinstance(contract, RecoveryContract):
        return {'version': VERSION, 'allowed': False, 'reason_codes': ['UNTRUSTED_RECOVERY_CONTRACT']}
    initial = json.loads(contract.original_json)
    request = json.loads(contract.request_json)
    query, context = request['query'], request['spatial_context']
    expected, actual = _canonical(semantic_signature(initial)), _canonical(semantic_signature(revised_plan))
    reasons, restorations = [], []
    if expected is None or actual is None:
        reasons.append('RECOVERY_SEMANTICS_UNMEASURED')
    else:
        # Restore only literal request constraints. This is not a clean-plan or
        # expected-fault label lookup, and it never mutates either candidate.
        features, _ = _query_features(query)
        if features:
            expected['features'] = expected['top_target_features'] = sorted(features)
            restorations.append('literal_query_features')
        distances = {q['normalized_value'] for q in _request_radius_quantities(query)
                     if q['validation_status'] == 'GROUNDED'}
        if len(distances) == 1:
            expected['distance_m'] = expected['top_distance_m'] = next(iter(distances))
            restorations.append('literal_query_distance')
        elif len(distances) > 1:
            reasons.append('RECOVERY_REQUEST_DISTANCE_AMBIGUOUS')
        explicit_crs = set(re.findall(r'(?i)EPSG\s*:\s*\d+', query))
        explicit_crs = {re.sub(r'\s+', '', c).upper() for c in explicit_crs}
        context_crs = context.get('crs')
        if isinstance(context_crs, str):
            explicit_crs.add(re.sub(r'\s+', '', context_crs).upper())
        if len(explicit_crs) == 1:
            expected['crs'] = expected['top_crs'] = next(iter(explicit_crs))
            restorations.append('literal_request_crs')
        elif len(explicit_crs) > 1:
            reasons.append('RECOVERY_REQUEST_CRS_AMBIGUOUS')
        geometry = context.get('geometry') or context.get('reference_geometry')
        if geometry is not None:
            expected['geometry'] = _geometry(geometry)
            restorations.append('supplied_reference_geometry')
        candidates = context.get('reference_candidates') or []
        if len(candidates) > 1 and geometry is None:
            reasons.append('RECOVERY_REFERENCE_SELECTION_REQUIRED')
        # A reference alias cannot justify adding a different shape. Source
        # identity and tool remain the original explicit execution contract.
        for field in ('geometry', 'features', 'source', 'crs', 'relation', 'tool'):
            if expected.get(field) in (None, '', []):
                reasons.append('RECOVERY_INVARIANT_MISSING:' + field)
        # Explicit camelCase attribute names are request inputs, not FC-derived
        # predictions. Other attribute forms keep the original tuple unchanged.
        attributes = re.findall(r'\b([a-z]+(?:[A-Z][A-Za-z0-9]*)+)\s*(?:속성|attribute\b)', query)
        if attributes and features and len(features) == 1:
            expected['top_attributes'] = [{'feature': next(iter(features)), 'attribute': a}
                                          for a in dict.fromkeys(attributes)]
            restorations.append('literal_query_attributes')
        mismatches = [key for key in expected if expected[key] != actual.get(key)]
        reasons.extend('RECOVERY_SEMANTIC_DRIFT:' + key for key in mismatches)
    requested_refs = re.findall(r'\bs101:[A-Za-z0-9_-]+', query)
    expected_refs = requested_refs or initial.get('evidence_refs', [])
    if revised_plan.get('evidence_refs', []) != expected_refs:
        reasons.append('RECOVERY_SEMANTIC_DRIFT:evidence_refs')
    return {'version': VERSION, 'allowed': not reasons, 'reason_codes': list(dict.fromkeys(reasons)),
            'initial_plan_sha256': _sha(initial), 'proposal_sha256': _sha(revised_plan),
            'request_sha256': _sha(request), 'expected_signature': expected,
            'proposal_signature': actual, 'request_grounded_restorations': restorations,
            'gold_oracle_used': False, 'candidate_mutated': False,
            'scope': 'single_explicit_spatial_task; not independent human meaning judgement'}
