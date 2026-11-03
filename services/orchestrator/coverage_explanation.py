"""Explain missing coverage without claiming a spatial result or approving it."""
import hashlib
import json
import math
from pathlib import Path

import yaml
from shapely import wkt
from shapely.errors import ShapelyError
from shapely.geometry import Point
from shapely.ops import transform

ROOT = Path(__file__).resolve().parents[2]


def explain_coverage_failure(qec, code, *, root=ROOT):
    radius = qec.slots.distance_m
    target = '·'.join(qec.slots.target_features or []) or '요청한 객체'
    area = f'선택 위치 반경 {radius / 1000:g}km' if radius and math.isfinite(radius) else '요청 영역'
    reason = ('현재 검증된 데이터 범위가 요청 영역을 충족하지 않습니다.'
              if code == 'DATA_OUT_OF_SCOPE' else '요청한 객체의 원천 또는 공간 범위 검증이 완료되지 않았습니다.')
    text = f'{area}의 {target} 공간 검색을 실행하지 않았습니다. {reason}'
    diagnostic = {'object_presence': 'UNKNOWN', 'object_count': None,
                  'nearest_object_distance_m': None, 'execution_authorized': False,
                  'registered_source_boundaries': []}
    try:
        if (qec.slots.crs != 'EPSG:4326' or not radius or not 0 < radius <= 50000
                or not qec.slots.reference_geometry):
            raise ValueError('No bounded geographic request')
        point = wkt.loads(qec.slots.reference_geometry)
        if (point.geom_type != 'Point' or point.is_empty or not point.is_valid
                or not -180 <= point.x <= 180 or not -85 < point.y < 85):
            raise ValueError('No usable reference point')
        root = Path(root).resolve()
        inventory_root = (root / 'data/source_inventory').resolve()
        layers = yaml.safe_load((root / 'data/spatial_layer_registry.yaml').read_text(encoding='utf-8'))['layers']
        from services.orchestrator.s101_source_coverage import reconstruct_coverage
        # Local WGS84 tangent-plane approximation for explanatory distance only.
        # It is never a coverage approval or a spatial result distance oracle.
        latitude = math.radians(point.y)
        e2 = 6.6943799901413165e-3
        denom = 1 - e2 * math.sin(latitude) ** 2
        east_scale = 6378137 / math.sqrt(denom) * math.cos(latitude) * math.pi / 180
        north_scale = 6378137 * (1 - e2) / denom ** 1.5 * math.pi / 180
        def project(x, y, z=None):
            return ((x - point.x) * east_scale, (y - point.y) * north_scale)
        for binding in qec.data_bindings:
            contract = (layers.get(binding.dataset_id) or {}).get('corpus_contract') or {}
            if contract.get('kind') not in ('s101_target_inventory_v2', 's101_cell_inventory_v3'):
                continue
            path = (root / contract['source_asset']).resolve()
            if not path.is_relative_to(inventory_root):
                continue
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != contract['source_sha256']:
                continue
            manifest = json.loads(raw)
            if manifest['relation'] != binding.relation or manifest['dataset_id'] != binding.dataset_id:
                continue
            proof = manifest['source_proof']
            source_path = (root / proof['source_asset']).resolve()
            if not source_path.is_relative_to(inventory_root):
                continue
            source = source_path.read_bytes()
            if hashlib.sha256(source).hexdigest() != proof['source_sha256']:
                continue
            polygon, _ = reconstruct_coverage(source, proof['feature_record_id'])
            if not polygon.equals(wkt.loads(manifest['source_scope']['geometry_wkt'])):
                continue
            xmin, ymin, xmax, ymax = polygon.bounds
            if max(abs(xmin-point.x), abs(xmax-point.x), abs(ymin-point.y), abs(ymax-point.y)) > 1:
                continue
            local = transform(project, polygon)
            distance = local.boundary.distance(Point(0, 0))
            disk = Point(0, 0).buffer(radius, resolution=180)
            row = {'source_asset': proof['source_asset'], 'source_sha256': proof['source_sha256'],
                   'distance_kind': 'REFERENCE_TO_REGISTERED_SOURCE_BOUNDARY_NOT_OBJECT',
                   'boundary_distance_m_approx': round(distance, 1),
                   'distance_method': 'local_WGS84_tangent_plane_approximation_not_object_oracle',
                   'query_intersects_boundary_domain': local.intersects(disk),
                   'query_fully_in_boundary_domain': local.covers(disk),
                   'target_inventory_registered': set(qec.slots.target_features or []) <= set(manifest['target_features']),
                   'authority': 'ORIGINAL_CELL_BOUNDARY_DIAGNOSTIC_ONLY_NOT_LIVE_INVENTORY_APPROVAL'}
            diagnostic['registered_source_boundaries'].append(row)
            if not row['query_intersects_boundary_domain']:
                text += (f' 등록된 참고 원천 {source_path.name}의 경계까지는 약 {distance / 1000:.2f}km이며,'
                         f' 이 원천은 선택한 {radius / 1000:g}km 검색 영역과 겹치지 않습니다.'
                         ' 이 거리는 장애물까지의 거리가 아닙니다.')
            if not row['target_inventory_registered']:
                text += f' 이 원천의 조회 계약에는 {target} 대상도 아직 등록되지 않았습니다.'
    except (OSError, KeyError, ValueError, TypeError, yaml.YAMLError, ShapelyError):
        # Diagnostic failures must neither hide the denial nor fabricate distance.
        pass
    text += (f' 따라서 {area}에 {target}이 있는지 없는지는 확인하지 못했습니다.'
             ' 검색 결과가 0건이라는 뜻은 아닙니다. 실제 객체의 부재도 뜻하지 않습니다.'
             ' 해당 영역과 객체 유형을 포함하는 원천을 연결·검증한 뒤 조회해야 합니다.')
    return text, diagnostic
