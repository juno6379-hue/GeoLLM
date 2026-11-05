"""Answer-free public references for generation, not reference selection.

The source registry is shared by every comparison method. Large polygon WKT is
kept server-side; a model may explicitly name an available geometry_ref, but an
available candidate never becomes the user's selected area in this adapter.
"""
import copy
import hashlib
import json
import math
import re
from pathlib import Path

VERSION = 'public_planning_context_v1'
REFERENCE_INPUT = 'research/marine_geollm_scie/protocol/public_reference_inputs_v1.json'


def verified_anchor_references(root, snapshot, anchors):
    """Expose only pinned, explicitly approved *input* anchors as references.

    No answer contract, spatial GOLD, Oracle result, query text, model response,
    or external resolver is read. CRS is an explicit research input policy, not
    inferred from coordinate magnitudes or from a source coverage bounding box.
    """
    root = Path(root)
    pins = {record['path']: record['sha256'] for record in snapshot['files']}

    def pinned(relative):
        path = root / relative
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if pins.get(relative) != actual:
            raise ValueError('Public reference input must be included in the source freeze')
        return json.loads(path.read_text(encoding='utf-8')), actual

    policy, policy_hash = pinned(REFERENCE_INPUT)
    if (set(policy) != {'version', 'contains_gold_answers', 'source_path',
                       'source_sha256', 'entries', 'approval_scope'}
            or policy['version'] != 'public_reference_inputs.v1'
            or policy['contains_gold_answers'] is not False
            or policy['source_path'] != 'data/public_place_anchors.json'):
        raise ValueError('Explicit answer-free public reference input required')
    registry, registry_hash = pinned(policy['source_path'])
    if registry_hash != policy['source_sha256']:
        raise ValueError('Public anchor source differs from approved input')
    by_id = {}
    for value in registry['places']:
        source_id = value['place_id']
        if source_id in by_id:
            raise ValueError('Ambiguous public anchor source ID')
        by_id[source_id] = value
    approved = {}
    for value in policy['entries']:
        if (set(value) != {'source_id', 'crs', 'crs_basis', 'selection_policy'}
                or value['crs'] != 'EPSG:4326' or not value['crs_basis']
                or value['source_id'] in approved):
            raise ValueError('Unique explicit public reference CRS policy required')
        approved[value['source_id']] = value
    references = {}
    for anchor in anchors:
        source_id = anchor['source_id']
        record, declaration = by_id.get(source_id), approved.get(source_id)
        if record is None or declaration is None:
            raise ValueError('Profile anchor has no approved public reference input')
        lon, lat = record['longitude'], record['latitude']
        if (type(lon) not in (int, float) or type(lat) not in (int, float)
                or not math.isfinite(lon) or not math.isfinite(lat)
                or not -180 <= lon <= 180 or not -90 <= lat <= 90
                or anchor.get('geometry') != {'type': 'Point', 'coordinates': [lon, lat]}
                or anchor.get('name') != record['label']
                or anchor.get('aliases', []) != record.get('aliases', [])):
            raise ValueError('Profile anchor differs from pinned source coordinates or identity')
        key = 'source_anchor:' + source_id
        if key in references:
            raise ValueError('Duplicate profile anchor reference')
        references[key] = {
            'name': record['label'], 'aliases': copy.deepcopy(record.get('aliases', [])),
            'source_id': source_id, 'source_sha256': registry_hash,
            'geometry_wkt': f'POINT({lon} {lat})', 'crs': declaration['crs'],
            'geometry_role': record.get('coordinate_role'),
            'coverage_scope': 'Reference point only; not target dataset coverage or world completeness.',
            'input_provenance': {'source_path': policy['source_path'],
                                 'policy_path': REFERENCE_INPUT,
                                 'policy_sha256': policy_hash,
                                 'crs_basis': declaration['crs_basis'],
                                 'selection_policy': declaration['selection_policy']}}
    return references, {'path': REFERENCE_INPUT, 'sha256': policy_hash,
                        'version': policy['version']}


def build_public_context(profile, case):
    references = {}
    for key, value in profile.get('reference_geometries', {}).items():
        if not isinstance(value, dict):
            continue
        record = {name: copy.deepcopy(value.get(name)) for name in
                  ('name', 'aliases', 'source_id', 'source_sha256', 'crs',
                   'geometry_role', 'coverage_scope', 'input_provenance')}
        geometry = value.get('geometry_wkt')
        kind = (re.match(r'^\s*(POINT|LINESTRING|POLYGON|MULTIPOINT|MULTILINESTRING|MULTIPOLYGON|GEOMETRYCOLLECTION)\s*(?:(?:ZM|Z|M)\s*)?\(',
                         geometry, re.I) if isinstance(geometry, str) else None)
        record['geometry_type'] = kind.group(1).upper() if kind else None
        record['selection_status'] = 'AVAILABLE_REFERENCE_NOT_USER_SELECTION'
        references[key] = record
    # Preserve supplied geometry/CRS and missing/null values. No source lookup,
    # name matching, fallback reference, or per-query selection happens here.
    context = {key: copy.deepcopy(value)
               for key, value in (case.get('spatial_context') or {}).items()
               if key != 'reference_geometries'}
    return {'map': context, 'reference_geometry_registry': references,
            'source_scope': copy.deepcopy(profile.get('coverage', {})),
            'reference_input_contract': {
                'version': VERSION,
                'map_geometry': 'Supplied query/map input; preserve geometry and explicit CRS.',
                'registry': 'Available source references only, not selected areas. Do not select the first candidate.',
                'missing_input': 'Missing selected geometry remains missing even when registry candidates exist.',
                'runtime_binding': 'An explicit geometry_ref is dereferenced without changing its geometry.'}}
