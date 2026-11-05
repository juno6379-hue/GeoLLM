"""Literal request obligations; no source selection, reasoning or plan repair.

Attribute identity and requested citation identity are necessary checks, not
proof of an instance value or factual entailment. Reference candidates are
availability information and must never be confused with a user selection.
"""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re


@lru_cache(maxsize=1)
def _attribute_codes():
    path = Path(__file__).resolve().parents[2] / 'data/s101_feature_catalogue_v2_parsed.json'
    raw = path.read_bytes()
    entries = json.loads(raw).get('attributes', [])
    return {x['code'] for x in entries if isinstance(x, dict) and isinstance(x.get('code'), str)}, hashlib.sha256(raw).hexdigest()


def _requested_attributes(query):
    # An arbitrary FC word in an explanatory document is not a requested
    # attribute. Scope the literal identifier to attribute-request wording.
    codes, digest = _attribute_codes()
    selected = set()
    for code in codes:
        for match in re.finditer(r'(?<![A-Za-z0-9_])' + re.escape(code) + r'(?![A-Za-z0-9_])', query):
            before, after = query[max(0, match.start()-30):match.start()], query[match.end():match.end()+30]
            if (re.match(r'\s*(?:속성|attribute\b)', after, re.I)
                    or re.search(r'\b(?:attributes?|values?\s+of)\s*[:=]?\s*$', before, re.I)
                    or re.search(r'속성(?:값)?\s*[:=]?\s*$', before)):
                selected.add(code)
    return selected, digest


def _requested_evidence(query):
    # Namespace is part of identity. Numeric suffix equality is insufficient.
    pattern = r'(?:근거\s*객체|(?:evidence|source)\s+object)\s+([A-Za-z][A-Za-z0-9_.-]*:[A-Za-z0-9_.-]+)'
    return set(re.findall(pattern, query, re.I))


def _candidate_plan(qec):
    # This is the candidate being checked, never an authority for what the
    # user intended. No values are inherited into child semantic slots.
    trace = qec.provenance.get('lossless_compilation') or {}
    original = trace.get('original_plan')
    return original if isinstance(original, dict) else qec.route_plan


def _geometry(value):
    from shapely import wkt
    from shapely.geometry import shape
    from shapely.errors import ShapelyError
    try:
        if isinstance(value, str):
            geometry = wkt.loads(value)
        elif isinstance(value, dict):
            if value.get('type') == 'Feature':
                value = value.get('geometry')
            geometry = shape(value)
        else:
            return None
        return geometry if not geometry.is_empty and geometry.is_valid else None
    except (TypeError, ValueError, AttributeError, ShapelyError):
        return None


def check_semantic_request_contract(qec, query, context):
    """Read-only plan checks against an already captured request boundary."""
    blockers, checks = [], {}
    plan = _candidate_plan(qec)
    requested, catalogue_hash = _requested_attributes(query)
    if requested:
        attributes = plan.get('attributes')
        # The absence of explicit output obligations is not repaired from the
        # user request. It is a missing plan requirement to be corrected upstream.
        actual = {x.get('attribute') for x in attributes
                  if isinstance(x, dict) and isinstance(x.get('attribute'), str)} if isinstance(attributes, list) else set()
        checks['requested_attributes'] = {
            'expected': sorted(requested), 'actual': sorted(actual),
            'missing': sorted(requested - actual), 'catalogue_sha256': catalogue_hash,
            'scope': 'literal_attribute_identity_only', 'instance_values_verified': False}
        if requested - actual:
            blockers.append('BLOCKED_CONFIG: REQUEST_ATTRIBUTE_MISMATCH')

    evidence = _requested_evidence(query)
    if evidence:
        values = plan.get('evidence_refs')
        actual = set(values) if isinstance(values, list) and all(isinstance(x, str) for x in values) else set()
        checks['requested_evidence'] = {
            'expected': sorted(evidence), 'actual': sorted(actual),
            'missing': sorted(evidence - actual), 'scope': 'literal_source_qualified_identity_only',
            'source_contents_verified': False, 'claim_entailment_verified': False}
        if evidence - actual:
            blockers.append('BLOCKED_CONFIG: EVIDENCE_BINDING_MISMATCH')

    candidates = context.get('reference_candidates')
    if isinstance(candidates, list) and len(candidates) > 1:
        # Only an explicit request geometry constitutes a selected reference;
        # plan geometry, an available geometry_ref or a model claim does not.
        chosen = _geometry(context.get('geometry'))
        actual = _geometry(qec.slots.reference_geometry)
        checks['reference_selection'] = {
            'candidate_count': len(candidates), 'selection_source': 'request_context.geometry' if chosen is not None else None,
            'selection_present': chosen is not None, 'candidate_geometry_present': actual is not None,
            'selection_performed': False}
        if chosen is None:
            blockers.append('NEEDS_USER_INPUT: AMBIGUOUS_REFERENCE_SELECTION')
        elif actual is not None and not chosen.equals(actual):
            blockers.append('BLOCKED_CONFIG: REQUEST_REFERENCE_MISMATCH')
    return blockers, checks
