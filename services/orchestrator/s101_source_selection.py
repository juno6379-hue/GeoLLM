"""Select a registered cell by query geometry and feature; validation stays separate."""
import hashlib
import json
from pathlib import Path

from shapely import wkt
from shapely.errors import ShapelyError

ROOT = Path(__file__).resolve().parents[2]


def assess_registered_radius_sources(layers, requested, targets, *, root=ROOT, operation='feature_search_by_radius'):
    """Preserve rejected sources without granting execution or live inventory authority.

    The requested geometry is the executor's conservative radius envelope. Its
    relation to a pinned original cell is distinct from the existence of target
    objects and from a successful runtime database inventory validation.
    """
    choices, candidates, polygons = [], [], {}
    base = Path(root).resolve()
    target_set = set(targets or [])
    for layer_id, layer in layers.items():
        contract = layer.get('corpus_contract') or {}
        if contract.get('kind') not in {'s101_cell_inventory_v3', 's101_target_inventory_v2'}:
            continue
        row = {'dataset_id': layer_id, 'relation': layer.get('physical_table'),
               'inventory_asset': contract.get('source_asset'),
               'inventory_sha256': contract.get('source_sha256'),
               'declared_targets': contract.get('target_features') or [],
               'source_status': 'UNVERIFIED', 'reason_code': 'SOURCE_UNVERIFIED',
               'target_inventory_registered': None, 'coverage_relation': 'UNVERIFIED',
               'target_registration_scope': 'ALL_REQUESTED_TARGETS_IN_ONE_SOURCE',
               'missing_target_features': None,
               'request_coverage_geometry': ('CONSERVATIVE_RADIUS_ENVELOPE' if operation=='feature_search_by_radius' else 'REQUEST_REFERENCE_OR_DISTANCE_ENVELOPE'),
               'live_inventory_verified': False, 'execution_authorized': False}
        candidates.append(row)
        try:
            path = (base / contract['source_asset']).resolve()
            if not path.is_relative_to((base / 'data/source_inventory').resolve()):
                raise ValueError('SOURCE_ASSET_PATH_INVALID')
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != contract['source_sha256']:
                raise ValueError('SOURCE_ASSET_HASH_MISMATCH')
            source = json.loads(raw)
            if (source['schema_version'] != contract['kind'] or source['dataset_id'] != layer_id
                    or source['relation'] != layer.get('physical_table')
                    or (contract['kind'] == 's101_cell_inventory_v3'
                        and source['source_dataset_ids'] != contract.get('source_dataset_ids'))
                    or source['snapshot_version'] != contract.get('snapshot_version')
                    or set(source['target_features']) != set(contract['target_features'])
                    or source['source_scope']['kind'] != 'SOURCE_DECLARED_DATA_COVERAGE'
                    or source['source_scope']['crs'] != 'EPSG:4326'):
                raise ValueError('SOURCE_METADATA_MISMATCH')
            polygon = wkt.loads(source['source_scope']['geometry_wkt'])
            if (polygon.geom_type not in ('Polygon','MultiPolygon') or polygon.is_empty
                    or not polygon.is_valid):
                raise ValueError('SOURCE_GEOMETRY_INVALID')
            proof = source['source_proof']
            original_path = (base / proof['source_asset']).resolve()
            if not original_path.is_relative_to((base / 'data/source_inventory').resolve()):
                raise ValueError('ORIGINAL_SOURCE_PATH_INVALID')
            original_bytes = original_path.read_bytes()
            if hashlib.sha256(original_bytes).hexdigest() != proof['source_sha256']:
                raise ValueError('ORIGINAL_SOURCE_HASH_MISMATCH')
            from services.orchestrator.s101_source_coverage import reconstruct_coverage
            original_polygon, _ = reconstruct_coverage(original_bytes, proof['feature_record_id'])
            if not original_polygon.equals(polygon):
                raise ValueError('ORIGINAL_SOURCE_GEOMETRY_MISMATCH')
            registered = bool(target_set) and target_set <= set(source['target_features'])
            relation = ('FULL' if polygon.covers(requested) else
                        'PARTIAL' if polygon.intersects(requested) else 'OUTSIDE')
            selectable = (contract['kind'] in ('s101_cell_inventory_v3', 's101_target_inventory_v2')
                          and layer.get('execution_status') == 'executable'
                          and operation in contract.get('allowed_operations', [])
                          and (operation != 'feature_search_by_radius' or bool(layer.get('radius_query_template'))))
            row.update(source_status='PINNED_ORIGINAL_BOUNDARY_VERIFIED',
                       source_asset=proof['source_asset'], source_sha256=proof['source_sha256'],
                       source_dataset_ids=source.get('source_dataset_ids'),
                       snapshot_version=source['snapshot_version'],
                       target_inventory_registered=registered, coverage_relation=relation,
                       missing_target_features=sorted(target_set-set(source['target_features'])),
                       selector_supported=selectable,
                       reason_code=('TARGET_NOT_REGISTERED' if not registered else
                                    'OUT_OF_COVERAGE' if relation == 'OUTSIDE' else
                                    'SOURCE_PARTIALLY_COVERED' if relation == 'PARTIAL' else
                                    'SOURCE_SELECTION_UNSUPPORTED' if not selectable else
                                    'SOURCE_BOUND_CANDIDATE'))
            polygons[layer_id] = polygon
            if registered and relation == 'FULL' and selectable:
                choices.append((polygon.area, layer_id, layer))
        except (OSError, KeyError, ValueError, TypeError, ShapelyError) as exc:
            # This is diagnostic data, never an alternative execution approval.
            row['verification_failure'] = str(exc) if isinstance(exc, ValueError) and str(exc).isupper() else type(exc).__name__
    selected = None
    if choices:
        _, layer_id, layer = min(choices, key=lambda item: (item[0], item[1]))
        selected = (layer_id, layer)
    return {'selected': selected, 'candidates': candidates, 'verified_polygons': polygons,
            'assessment_version': 's101_registered_source_selection.v2'}


def select_registered_radius_source(layers, requested, targets, *, root=ROOT):
    """Compatibility projection: eligibility still requires native validation."""
    return assess_registered_radius_sources(layers, requested, targets, root=root)['selected']
