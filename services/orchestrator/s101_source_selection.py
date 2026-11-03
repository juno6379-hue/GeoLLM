"""Select a registered cell by query geometry and feature; validation stays separate."""
import hashlib
import json
from pathlib import Path

from shapely import wkt
from shapely.errors import ShapelyError

ROOT = Path(__file__).resolve().parents[2]


def select_registered_radius_source(layers, requested, targets, *, root=ROOT):
    """No place names, preferred coordinates, client authority or scope expansion."""
    choices = []
    base = Path(root).resolve()
    for layer_id, layer in layers.items():
        contract = layer.get('corpus_contract') or {}
        if (contract.get('kind') != 's101_cell_inventory_v3'
                or layer.get('execution_status') != 'executable'
                or not targets or not set(targets) <= set(contract.get('target_features') or [])
                or 'feature_search_by_radius' not in contract.get('allowed_operations', [])
                or not layer.get('radius_query_template')):
            continue
        try:
            path = (base / contract['source_asset']).resolve()
            if not path.is_relative_to((base / 'data/source_inventory').resolve()):
                continue
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != contract['source_sha256']:
                continue
            source = json.loads(raw)
            if (source['schema_version'] != contract['kind'] or source['dataset_id'] != layer_id
                    or source['relation'] != layer.get('physical_table')
                    or source['source_dataset_ids'] != contract.get('source_dataset_ids')
                    or source['snapshot_version'] != contract.get('snapshot_version')
                    or set(source['target_features']) != set(contract['target_features'])
                    or source['source_scope']['kind'] != 'SOURCE_DECLARED_DATA_COVERAGE'
                    or source['source_scope']['crs'] != 'EPSG:4326'):
                continue
            polygon = wkt.loads(source['source_scope']['geometry_wkt'])
            if (polygon.geom_type not in ('Polygon','MultiPolygon') or polygon.is_empty
                    or not polygon.is_valid or not polygon.covers(requested)):
                continue
            proof = source['source_proof']
            original_path = (base / proof['source_asset']).resolve()
            if not original_path.is_relative_to((base / 'data/source_inventory').resolve()):
                continue
            original_bytes = original_path.read_bytes()
            if hashlib.sha256(original_bytes).hexdigest() != proof['source_sha256']:
                continue
            from services.orchestrator.s101_source_coverage import reconstruct_coverage
            original_polygon, _ = reconstruct_coverage(original_bytes, proof['feature_record_id'])
            if not original_polygon.equals(polygon):
                continue
            choices.append((polygon.area, layer_id, layer))
        except (OSError, KeyError, ValueError, TypeError, ShapelyError):
            continue
    if not choices:
        return None
    _, layer_id, layer = min(choices, key=lambda item: (item[0], item[1]))
    return layer_id, layer
