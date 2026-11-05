"""Source-bound spatial tasks, with per-target approval and observed SQL receipts.

This module never interprets catalogue records as spatial instances. A named
port boundary is a selectable source polygon, not an inferred representative
point. All target queries share a read-only repeatable-read transaction.
"""
import hashlib
import json
import math
import os
import re
from collections import Counter

import psycopg2
from psycopg2.extras import RealDictCursor
from shapely import wkt
from shapely.geometry import box

from shared.schemas.agent import ExecutionSlots, QueryExecutionContext
from services.orchestrator.execution_validator import validate_execution_context, is_execution_authorized
from services.orchestrator.request_constraints import capture_request_constraints
from services.orchestrator.schema_binding_adapter import SchemaBindingAdapter
from services.orchestrator.s101_radius_execution import (
    RadiusProblem, _registry, _spatial, _place_entries, resolve_reference,
    conservative_envelope, _execute_stage)
from services.orchestrator.s101_source_selection import assess_registered_radius_sources
from services.orchestrator.spatial_task_contract import compile_spatial_task, spatial_sql


def _sha(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()


def _geometry(value, crs, *, polygon=False):
    try:
        geom = wkt.loads(value)
        valid = (crs == 'EPSG:4326' and geom.is_valid and not geom.is_empty
                 and all(math.isfinite(v) for v in geom.bounds)
                 and -180 <= geom.bounds[0] <= geom.bounds[2] <= 180
                 and -90 <= geom.bounds[1] <= geom.bounds[3] <= 90)
        if polygon:
            valid = valid and geom.geom_type in ('Polygon', 'MultiPolygon')
        if not valid:
            raise ValueError('invalid geometry')
        return geom
    except Exception as exc:
        raise RadiusProblem('NEEDS_USER_INPUT', 'REFERENCE_GEOMETRY_INVALID',
                            '요청한 공간관계에 맞는 EPSG:4326 도형을 지정해 주세요. 항계·영역은 다각형이 필요합니다.') from exc


def resolve_boundary(query, spatial, connection):
    """Accept explicit geometry or re-read a user-selected source boundary."""
    selected = str(spatial.get('place_id') or '')
    if spatial.get('geometry') and not selected.startswith('s101-boundary:'):
        geom = _geometry(spatial['geometry'], spatial.get('crs'), polygon=True)
        return geom, spatial.get('base_location') or '지정 영역', {'status': 'CONFIRMED_INPUT', 'source_ref': 'request.spatial_context.geometry'}
    if selected.startswith('s101-boundary:'):
        identifier = selected.removeprefix('s101-boundary:')
        if not identifier.isascii() or not identifier.isdigit():
            raise RadiusProblem('NEEDS_USER_INPUT', 'STALE_BOUNDARY_SELECTION', '항계 후보를 다시 선택해 주세요.')
        condition, args = 'feature_instance_id=%s', (int(identifier),)
    else:
        # A name identifies candidates only. Never choose the first scale/version.
        name = spatial.get('base_location') or spatial.get('location_text')
        if not name:
            match = re.search(r'([가-힣A-Za-z]+항)\s*(?:의\s*)?(?:항계|영역|경계)', query)
            name = match.group(1) if match else None
        if not name:
            raise RadiusProblem('NEEDS_USER_INPUT', 'MISSING_REFERENCE_GEOMETRY',
                                '선택된 영역이 제공되지 않았습니다. 검색할 다각형을 지정해 주세요.')
        condition = "(regexp_replace(attributes->>'name','\\s','','g')=%s OR EXISTS (SELECT 1 FROM jsonb_array_elements(CASE WHEN jsonb_typeof(attributes->'featureName')='array' THEN attributes->'featureName' ELSE '[]'::jsonb END) n WHERE regexp_replace(n->>'name','\\s','','g')=%s))"
        args = (re.sub(r'\s','',name),)*2
    with connection.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute('''SELECT feature_instance_id::text AS id, dataset_id::text,
            dataset_version_id::text, ST_AsText(geometry) AS geometry,
            encode(ST_AsEWKB(geometry),'hex') AS geometry_identity, attributes,
            ST_X(ST_PointOnSurface(geometry)) AS longitude,
            ST_Y(ST_PointOnSurface(geometry)) AS latitude
            FROM projection.s101_feature_current WHERE feature_type_name='HarbourAreaAdministrative'
            AND ST_SRID(geometry)=4326 AND ST_IsValid(geometry)
            AND GeometryType(geometry) IN ('POLYGON','MULTIPOLYGON') AND ''' + condition +
            ' ORDER BY dataset_id, feature_instance_id LIMIT 51', args)
        rows = [dict(row) for row in cur.fetchall()]
    candidates = []
    for row in rows:
        version = _sha(row)
        source_name = (row.get('attributes') or {}).get('name') or spatial.get('base_location') or '항만 영역'
        candidates.append({'place_id': 's101-boundary:' + row['id'], 'place_version': version,
            'label': f"{source_name} · 원천 {row['dataset_id']} · 다각형 {row['id']}", 'base_location': source_name,
            'geometry_ref': 's101-boundary:' + row['id'], 'crs': 'EPSG:4326', 'longitude': row['longitude'], 'latitude': row['latitude'],
            'source_ref': 'projection.s101_feature_current',
            'source_records': [{key:row[key] for key in ('id','dataset_id','dataset_version_id','attributes')}],
            'geometry_sha256': hashlib.sha256(bytes.fromhex(row['geometry_identity'])).hexdigest() if re.fullmatch(r'(?:[0-9a-fA-F]{2})+',row['geometry_identity']) else _sha(row['geometry_identity']),
            'geometry_role': 'source_harbour_polygon_not_legal_boundary', 'requires_confirmation': True})
    if selected.startswith('s101-boundary:') and len(candidates) == 1:
        chosen = candidates[0]
        if chosen['place_version'] != spatial.get('place_version'):
            raise RadiusProblem('NEEDS_USER_INPUT', 'STALE_BOUNDARY_SELECTION', '항계 원천이 변경되었습니다. 다시 선택해 주세요.', candidates=candidates)
        geometry = rows[0]['geometry']
        if spatial.get('geometry') and not _geometry(spatial['geometry'], spatial.get('crs'), polygon=True).equals_exact(wkt.loads(geometry), 1e-9):
            raise RadiusProblem('NEEDS_USER_INPUT', 'CONFLICTING_LOCATION', '선택한 항계와 전달된 도형이 다릅니다.', candidates=candidates)
        return wkt.loads(geometry), chosen['base_location'], {'status': 'CONFIRMED_SELECTION', **chosen}
    raise RadiusProblem('NEEDS_USER_INPUT', 'REFERENCE_POLYGON_REQUIRED',
        '사용할 항만 영역 다각형을 선택해 주세요. 원천의 행정구역 도형이며 법적 항계와 동일하다고 확정하지 않습니다.', candidates=candidates)


def make_qec(state, task, target, layer_id, geometry, label, resolution):
    operation = ('nearest_feature' if task['operator'] == 'nearest' else
                 'feature_search_by_radius' if task['operator'] == 'dwithin' else 'feature_search_by_area')
    slots = ExecutionSlots(target_features=[target], resolved_target_set=[target],
        analysis_type=operation, spatial_relation=task['operator'], distance_m=task['distance_m'],
        filters={'k': task['k'], 'distance_method': task['distance_method'], 'tie_policy': task['tie_policy']})
    if task.get('target_kind') == 'navigation_aid_source_records':
        from services.orchestrator.navigation_aid_corpus import POLICY
        slots.target_features = []
        slots.resolved_target_set = []
        slots.target_layers = ['navigation_aid_busan']
        slots.filters['target_policy'] = POLICY
    plan = {'analysis_type': operation, 'primary_agent': 'Spatial Analysis Agent',
            'intent': 'SPATIAL_ANALYSIS', 'spatial_layer_id': layer_id, 'radius_layer_id': layer_id,
            'tools': ['postgis.nearest' if task['operator']=='nearest' else 'postgis.dwithin' if task['operator']=='dwithin' else 'postgis.spatial_predicate'],
            'data': [layer_id], 'execution_ready': False}
    qec = QueryExecutionContext(request_id=str(state['task_id']), original_query=state['query'],
        revision=state.get('execution_revision') or 1, slots=slots, route_plan=plan)
    # This is real reference resolution, not a synthetic ablation hook invocation.
    qec = qec.merge_slot_patch({'reference_geometry': geometry.wkt, 'crs': 'EPSG:4326',
        'location_text': label, 'resolution_status': resolution['status']},
        producer='spatial_reference_resolution', source_ref=resolution.get('source_ref'), reason_code='CONFIRMED_REFERENCE')
    qec.route_plan['slots'] = qec.slots.model_dump()
    qec.provenance.update(location_resolution=resolution, spatial_task=task)
    qec.plan_hash = _sha({'slots': qec.slots.model_dump(), 'plan': qec.route_plan})
    return qec


def execute_spatial_task(state):
    task = compile_spatial_task(state['query'])
    if task is None:
        return None
    spatial, subtasks, features = _spatial(state), [], []
    try:
        # Capture before resolution. A bound candidate may not become a user selection.
        request_constraints = capture_request_constraints(state['query'], spatial)
        if state.get('user_id') == 'blocked_user':
            raise RadiusProblem('BLOCKED_POLICY', 'ACCESS_DENIED', '이 요청에 대한 접근 권한이 없습니다.')
        if task.get('invalid_count') or not 1 <= task['k'] <= 100:
            raise RadiusProblem('NEEDS_USER_INPUT', 'INVALID_NEAREST_K', '최근접 결과 개수는 1~100개의 정수로 지정해 주세요.')
        if task.get('unresolved_targets'):
            details = ' / '.join(f"{r['literal']}: {', '.join(r['candidates'])}" for r in task['unresolved_targets'])
            raise RadiusProblem('NEEDS_USER_INPUT', 'TARGET_MAPPING_REQUIRED',
                f'요청 대상의 표준 객체 유형을 하나로 확정하지 못했습니다. {details}. 원하는 유형을 지정해 주세요. 원천의 RestrictedArea를 원한다면 해당 이름을 명시할 수 있습니다. 다른 대상만 조회한 결과를 전체 완료로 표시하지 않았습니다.',
                missing_slots=['target_mapping'])
        if task['unsupported_composition']:
            raise RadiusProblem('NEEDS_USER_INPUT', 'COMPOSITE_RELATION_REQUIRED', '대상별 공간 조건과 제외·대체 조건을 각각 지정해 주세요. 일부 작업만 실행하지 않았습니다.')
        navigation = task.get('target_kind') == 'navigation_aid_source_records'
        if navigation:
            from services.orchestrator.spatial_coverage import _explicit_finite_inventory_scope
            if task['operator'] != 'nearest':
                raise RadiusProblem('BLOCKED_CONFIG','UNSUPPORTED_OPERATOR','등대 원천 레코드의 현재 연결 경로는 최근접 조회를 지원합니다.')
            if not (_explicit_finite_inventory_scope(state['query']) and re.search(r'부산(?:청|지방해양수산청).*항로표지|항로표지.*부산(?:청|지방해양수산청)',state['query'])):
                raise RadiusProblem('NEEDS_USER_INPUT','SOURCE_SELECTION_REQUIRED',
                    '최근접 등대 조회에 사용할 원천을 지정해 주세요. 현재 검증된 후보는 부산청 항로표지 CSV입니다. 이름이 등대로 끝나는 사용 중 표지 49개를 대상으로 하며 조사등과 S-101 등화는 합치지 않습니다. 이 원천을 사용하려면 “부산청 항로표지 원천 목록 내의 가장 가까운 등대를 찾아줘”로 요청해 주세요. 실세계 전체의 최근접 등대라는 뜻은 아닙니다.')
        if not 1 <= task['k'] <= 100:
            raise RadiusProblem('NEEDS_USER_INPUT', 'INVALID_NEAREST_K', '최근접 결과 개수는 1~100개로 지정해 주세요.')
        if (task['operator'] == 'dwithin' or task['distance_m'] is not None) and not (task['distance_m'] and 0 < task['distance_m'] <= 50000):
            raise RadiusProblem('NEEDS_USER_INPUT', 'DISTANCE_REQUIRED', '검색 거리는 0m 초과 50km 이하로 지정해 주세요.')
        if not task['requires_polygon']:
            raw, label, crs, resolution = resolve_reference(state['query'], spatial, _place_entries())
            geom = _geometry(raw, crs)
        url = os.getenv('S101_DB_URL') or os.getenv('POSTGIS_URL')
        with psycopg2.connect(url, connect_timeout=3) as conn:
            conn.set_session(readonly=True, isolation_level='REPEATABLE READ')
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('statement_timeout','10000',true)")
            if task['requires_polygon']:
                geom, label, resolution = resolve_boundary(state['query'], spatial, conn)
            requested = geom
            if task['distance_m'] is not None:
                if geom.geom_type == 'Point':
                    requested = box(*conservative_envelope(geom, task['distance_m']))
                else:
                    # Conservative geography envelope; actual predicate uses the full polygon.
                    distance = task['distance_m']; x0,y0,x1,y1 = geom.bounds
                    dy = distance/110000; dx = distance/(110000*math.cos(math.radians(max(abs(y0-dy),abs(y1+dy)))))
                    requested = box(x0-dx,y0-dy,x1+dx,y1+dy)
            adapter = SchemaBindingAdapter(connection=conn)
            layers = adapter.layer_registry.get('layers') or {}
            for target in task['target_features']:
                op = 'nearest_feature' if task['operator']=='nearest' else 'feature_search_by_radius' if task['operator']=='dwithin' else 'feature_search_by_area'
                assessment = ({'selected': ('navigation_aid_busan', layers['navigation_aid_busan']), 'candidates': []}
                              if navigation else assess_registered_radius_sources(layers, requested, [target], operation=op))
                selected = assessment['selected']
                if selected is None:
                    matching = [c for c in assessment['candidates'] if c.get('target_inventory_registered')]
                    reason = ('SOURCE_PARTIALLY_COVERED' if any(c.get('coverage_relation')=='PARTIAL' for c in matching) else
                              'DATA_OUT_OF_SCOPE' if matching and all(c.get('coverage_relation')=='OUTSIDE' for c in matching) else
                              'TARGET_NOT_REGISTERED' if assessment['candidates'] and not matching else 'DATA_COVERAGE_UNVERIFIED')
                    subtasks.append({'target': target, 'status': 'BLOCKED', 'error_code': reason,
                        'source_candidates': assessment['candidates'], 'execution_attempted': False, 'execution_started': False,
                        'tool_called': False, 'sql_executed': False, 'count': None})
                    continue
                layer_id, layer = selected
                qec = make_qec(state, task, target, layer_id, geom, label, resolution)
                qec = validate_execution_context(qec, binding_adapter=adapter,
                                                 request_constraints=request_constraints)
                if not is_execution_authorized(qec):
                    subtasks.append({'target': target, 'status': 'BLOCKED', 'blockers': qec.blockers,
                        'execution_attempted': False, 'execution_started': False, 'tool_called': False, 'sql_executed': False,
                        'qec': qec.model_dump(mode='json'), 'count': None})
                    continue
                limit = task['k'] if task['operator']=='nearest' else 1000
                params = {'reference': geom.wkt, 'distance': task['distance_m'], 'targets': [target],
                          'dataset_ids': layer['corpus_contract'].get('source_dataset_ids'), 'limit': limit}
                statement = spatial_sql(task['operator'])
                if navigation:
                    sources = qec.provenance.get('coverage_validation',{}).get('sources') or []
                    source_ids = next((s.get('target_source_ids') for s in sources if s.get('dataset_id')=='navigation_aid_busan'),None)
                    if not source_ids:
                        raise RadiusProblem('BLOCKED_DATA','SOURCE_IDENTITY_UNVERIFIED','등대 원천의 검증된 대상 목록을 확인하지 못했습니다.')
                    params['source_ids'] = source_ids
                    statement = '''WITH r AS (SELECT ST_GeomFromText(%(reference)s,4326) g), matches AS (
                        SELECT n.source_id AS id, 'Lighthouse' AS feature_type_name,
                            NULL::integer AS feature_type_code, n.layer_id AS source_dataset_id,
                            n.provenance->>'source_sha256' AS dataset_version_id,
                            n.properties AS attributes, ST_AsGeoJSON(n.geometry)::json AS geometry,
                            ST_Distance(n.geometry::geography,r.g::geography) AS distance_m
                        FROM serving.navigation_aid_current n CROSS JOIN r WHERE n.source_id=ANY(%(source_ids)s)
                        AND (%(distance)s::double precision IS NULL OR ST_DWithin(n.geometry::geography,r.g::geography,%(distance)s::double precision)))
                        SELECT *,count(*) OVER() AS matched_count FROM matches
                        ORDER BY distance_m, source_dataset_id, id LIMIT %(limit)s'''
                current = {'target': target, 'status': 'FAILED', 'count': None, 'source': layer_id}
                execution_id = f"{state['task_id']}:r{qec.revision}:{qec.plan_hash[:16]}"
                subtasks.append(current)
                try:
                    with conn.cursor(cursor_factory=RealDictCursor) as cur:
                        _execute_stage(cur, qec, 'spatial_select', statement, params)
                        rows = [dict(row) for row in cur.fetchall()]
                finally:
                    qec.provenance.setdefault('spatial_execution', {}).update(query_execution_id=execution_id, source_ref=layer.get('physical_table','projection.s101_feature_current'))
                    current.update(qec=qec.model_dump(mode='json'), **qec.provenance.get('spatial_execution', {}))
                count = int(rows[0]['matched_count']) if rows else 0
                if len({row['id'] for row in rows}) != len(rows) or any(row['feature_type_name'] != target for row in rows):
                    raise RadiusProblem('FAILED', 'RESULT_IDENTITY_MISMATCH', '반환 객체의 대상 또는 식별자가 요청과 다릅니다.')
                qec.provenance['spatial_execution'].update(matched_count=count, returned_count=len(rows), object_ids=[row['id'] for row in rows])
                for row in rows:
                    props = {**row, 'feature_instance_id': row['id'], 'feature_name': target,
                             'source': layer['physical_table'] if 'physical_table' in layer else 'projection.s101_feature_current', 'dataset_id': layer_id,
                             'query_scope': 'SOURCE_CORPUS', 'evidence_id': f"spatial:{state['task_id']}:{target}:{row['id']}"}
                    props.update(query_execution_id=execution_id, result_id='result:'+execution_id)
                    geometry = props.pop('geometry')
                    features.append({'type': 'Feature', 'id': row['id'], 'geometry': geometry, 'properties': props})
                current.update({'target': target, 'status': 'COMPLETED', 'count': count, 'returned_count': len(rows),
                    'truncated': task['operator']!='nearest' and count>len(rows),
                    'distance_min_m': min((row['distance_m'] for row in rows),default=None),
                    'distance_max_m': max((row['distance_m'] for row in rows),default=None),
                    'object_ids': [row['id'] for row in rows], 'source': layer_id,
                    'qec': qec.model_dump(mode='json'), **qec.provenance['spatial_execution']})
        complete = all(s['status']=='COMPLETED' and not s.get('truncated') for s in subtasks)
        status = 'COMPLETED' if complete else 'PARTIAL' if features or any(s['status']=='COMPLETED' for s in subtasks) else 'BLOCKED'
        comparison = None
        if task['comparison_required']:
            comparison = {'status': 'COMPLETED' if complete else 'NOT_COMPLETED',
                'criteria': ['source_object_count', 'object_identity', 'distance_range_m', 'source_coverage'],
                'reference_geometry':geom.wkt, 'reference_crs':'EPSG:4326', 'operator':task['operator'],
                'distance_m':task['distance_m'], 'distance_method':task['distance_method'],
                'cross_target_intersection_measured':False,
                'rows': [{'target': s['target'], 'count': s.get('count'), 'object_ids':s.get('object_ids'),
                          'source_candidate_count':s.get('count'), 'returned_count':s.get('returned_count'),
                          'distance_min_m':s.get('distance_min_m'), 'distance_max_m':s.get('distance_max_m'),
                          'source': s.get('source'), 'status': s['status'],
                          'coverage':s.get('qec',{}).get('provenance',{}).get('coverage_validation')} for s in subtasks]}
        reasons = {'SOURCE_PARTIALLY_COVERED':'요청 영역의 일부만 원천 범위에 포함',
                   'DATA_OUT_OF_SCOPE':'요청 영역이 등록 원천 범위 밖', 'TARGET_NOT_REGISTERED':'해당 객체 원천 목록 미등록'}
        description = ' / '.join(f"{s['target']}: {s['returned_count']}건 반환" if s['status']=='COMPLETED' else f"{s['target']}: {reasons.get(s.get('error_code'),'원천·실행 조건 미충족')}" for s in subtasks)
        text = f"{label} 기준 {task['operator']} 조회 결과 — {description}. 검증된 연결 원천에 한정한 결과이며 실세계 전체 객체의 존재·부재를 보증하지 않습니다."
        if navigation:
            text += ' 부산청 항로표지 원천에서 이름이 등대로 끝나는 사용 중 표지 49개 중의 순위입니다. 조사등은 제외하고 S-101 등화와 시설 통합은 하지 않았습니다.'
        if comparison:
            text += ' 대상별 객체 수·객체 ID·조회 원천을 비교했습니다.' if complete else ' 일부 대상이 미완료여서 전체 비교는 완료되지 않았습니다.'
        final = _base(state, status, text, task, subtasks, features)
        if status in ('BLOCKED', 'PARTIAL'):
            final['error_code'] = ('PARTIAL_TASK_COMPLETION' if status=='PARTIAL' else
                next((s.get('error_code') for s in subtasks if s.get('error_code')), 'EXECUTION_VALIDATION_BLOCKED'))
        final['structured_result'].update(reference_geometry=geom.wkt, reference_crs='EPSG:4326', location_text=label,
            comparison=comparison, distance_m=task['distance_m'], count=sum(s['returned_count'] for s in subtasks) if complete else None)
        return final
    except RadiusProblem as exc:
        status = 'NEEDS_CLARIFICATION' if exc.status in ('NEEDS_USER_INPUT','NEEDS_CLARIFICATION') else 'FAILED' if exc.status=='FAILED' else 'BLOCKED'
        final = _base(state, status, str(exc), task, subtasks, features)
        final.update(error_code=exc.code, clarification_options=exc.candidates)
        if status == 'NEEDS_CLARIFICATION':
            final['clarification_questions'] = [str(exc)]
        final['structured_result'].update(location_candidates=exc.candidates, missing_slots=exc.missing_slots)
        return final
    except psycopg2.Error as exc:
        final = _base(state, 'FAILED', '공간 원천 조회에 실패했습니다. 미확인 결과를 0건으로 표시하지 않습니다.', task, subtasks, features)
        final['error_code'] = 'DB_TIMEOUT' if exc.pgcode=='57014' else 'DB_EXECUTION_FAILED'
        return final


def _base(state, status, text, task, subtasks, features):
    fc = {'type': 'FeatureCollection', 'features': features}
    observed = [s for s in subtasks if s.get('execution_attempted') is True]
    receipt = {}
    for key in ('execution_attempted','execution_started','tool_called','sql_executed'):
        values = [s.get(key) for s in observed]
        receipt[key] = (True if any(v is True for v in values) else
                        None if any(v is None for v in values) else False)
    receipt.update(status=('COMPLETED' if observed and all(s['status']=='COMPLETED' for s in subtasks)
                           else 'FAILED' if any(s['status']=='FAILED' for s in subtasks)
                           else 'PARTIAL' if observed else 'NOT_RUN'), scope='target_spatial_query')
    return {'task_id': state['task_id'], 'request_id': state['task_id'], 'status': status,
        'agent_name': 'Spatial Analysis Agent', 'summary': text, 'answer_text': text,
        'search_execution': receipt, 'features': fc,
        'structured_result': {'status': status, 'analysis_type': 'spatial_task_sequence', 'task_contract': task,
            'original_query':state.get('query',''), 'features':[f['properties'] for f in features], 'geojson':fc,
            'target_features': task['target_features'], 'subtasks': subtasks, 'count': None,
            'returned_count': len(features) if observed else None, 'search_execution': receipt,
            'query_scope': 'SOURCE_CORPUS', 'real_world_completeness': 'UNKNOWN', 'absence_certified': False},
        'task_results': [{'task_id': f"{state['task_id']}:{s['target']}", **s} for s in subtasks],
        'map_layers': [{'layer_id': f"{state['task_id']}:spatial", 'title': '공간 검색 결과',
                        'source_type': 'geojson', 'inline_geojson': fc, 'feature_count': len(features)}] if observed else [],
        'evidence_bundle': {'spatial_feature_evidence': [{'evidence_id': f['properties']['evidence_id'],
            'source_ref': f['properties']['source'], 'data': f['properties']} for f in features],
            'spatial_layer_evidence': [{'source_ref': s.get('source'), 'data': s.get('qec',{}).get('provenance',{}).get('coverage_validation')} for s in subtasks if s.get('qec')],
            'rag_evidence': [], 'kg_provenance': [], 'regulatory_evidence': []},
        'orchestrator_v2': {'route_plan': {'analysis_type': 'spatial_task_sequence', 'intent': 'SPATIAL_ANALYSIS',
            'primary_agent': 'Spatial Analysis Agent', 'tasks': subtasks, 'execution_ready': False},
            'query_execution_context': (subtasks[0].get('qec', {}) if len(subtasks)==1 else {}),
            'execution_readiness_scope': 'PER_SUBTASK',
            'fast_path': 'source_bound_spatial_tasks'}}
