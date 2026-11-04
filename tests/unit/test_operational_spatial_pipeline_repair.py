"""Operational regression: no model or real database calls are required."""
import asyncio
import copy
from unittest.mock import Mock

import pytest

from services.orchestrator import graph
from services.orchestrator.execution_validator import execution_gate_failure
from shared.schemas.agent import PlanStatus, QueryExecutionContext

FLAGS = ('execution_attempted', 'execution_started', 'tool_called', 'sql_executed')


@pytest.fixture(autouse=True)
def quiet(monkeypatch):
    monkeypatch.setattr(graph, '_record_query_quality_issues', lambda *a: None)


def test_pending_spatial_query_displays_only_supplied_candidates_not_results():
    candidates = [{'place_id': f'candidate:{i}', 'place_version': str(i), 'label': f'후보{i}',
                   'geometry': f'POINT({126+i/100} 36)', 'crs': 'EPSG:4326',
                   'source_ref': 'fixture', 'selection_scope': 'PARENT_PLACE_ONLY'} for i in range(6)]
    payload = {'status': 'NEEDS_CLARIFICATION', 'error_code': 'LOCATION_UNCONFIRMED',
               'summary': '지도에 후보를 함께 표시했습니다.', 'location_text': '시험항',
               'location_candidates': candidates,
               'query_interpretation': {'target_layers': ['traffic_separation_boundary'], 'distance_m': 3000}}
    original = copy.deepcopy(payload)
    f = graph._place_lookup_update({'query': '시험항 주변 통항분리구역', 'task_id': 'fixture'}, payload, 'feature_search_by_radius')['final_dict']
    assert payload == original
    assert len(f['map_layers'][0]['inline_geojson']['features']) == 6
    assert {x['id'] for x in f['features']['features']} == {x['place_id'] for x in candidates}
    assert all(x['properties']['execution_authorized'] is False for x in f['features']['features'])
    assert f['structured_result']['count'] is None
    assert f['structured_result']['returned_count'] is None
    assert f['structured_result']['candidate_count'] == 6
    assert f['structured_result']['displayed_candidate_count'] == 6
    assert all(f['structured_result']['search_execution'][k] is False for k in FLAGS)
    assert f['orchestrator_v2']['route_plan']['pending_query_interpretation']['distance_m'] == 3000
    assert f['orchestrator_v2']['query_execution_context']['readiness'] == 'NEEDS_USER_INPUT'


def test_resolved_reference_has_one_returned_reference_not_candidate_count():
    payload = {'status': 'RESOLVED', 'geometry': 'POINT(127 35)', 'crs': 'EPSG:4326',
               'location_text': '확인된 기준점', 'summary': 'resolved',
               'location_resolution': {'source_ref': 'fixture.reference'}}
    f = graph._place_lookup_update({'query': '확인된 기준점으로 이동', 'task_id': 'reference'}, payload)['final_dict']
    assert f['structured_result']['count'] == 1
    assert f['structured_result']['returned_count'] == 1
    assert len(f['features']['features']) == 1
    assert f['map_layers'][0]['metadata']['layer_role'] == 'place_reference'
    assert f['map_layers'][0]['metadata']['target_query_executed'] is False


def test_candidate_geometry_missing_invalid_or_wrong_crs_is_not_invented():
    candidates = [{'place_id': 'none', 'geometry': None}, {'place_id': 'bad', 'geometry': 'POINT(181 35)'},
                  {'place_id': 'other-crs', 'geometry': 'POINT(127 35)', 'crs': 'EPSG:3857'},
                  {'place_id': 'origin', 'geometry': 'POINT(0 0)', 'crs': 'EPSG:4326'}]
    result = graph._candidate_display_collection(candidates)
    assert [x['id'] for x in result['features']] == ['origin']
    assert list(result['features'][0]['geometry']['coordinates']) == [0, 0]


def test_navigation_aid_normalization_does_not_expand_to_fairway():
    query = '부산항 입구 주변 정박지와 항로표지를 같이 조회해줘 부산항 입구 주변 정박지와 Fairway표지 를 같이 조회해줘'
    ids = {t['layer_id'] for t in graph._requested_spatial_layer_targets(query)}
    assert 'navigation_aid_busan' in ids
    assert 'anchorage_area' in ids
    assert 'fairway_area' not in ids
    assert 'fairway_area' in {t['layer_id'] for t in graph._requested_spatial_layer_targets('항로표지와 일반항로')}
    assert 'fairway_area' in {t['layer_id'] for t in graph._requested_spatial_layer_targets('항로표지와 fairway')}


def test_offshore_accident_does_not_become_lexical_zero(monkeypatch):
    monkeypatch.setattr(graph, '_query_accident_events', Mock(side_effect=AssertionError('No lexical SQL')))
    f = asyncio.run(graph.fast_accident_event_lookup_node({'task_id': 'offshore', 'query': '부산 앞바다 충돌 사고 이력을 찾아줘'}))['final_dict']
    assert f['status'] == 'NEEDS_CLARIFICATION'
    assert f['error_code'] == 'ACCIDENT_REFERENCE_GEOMETRY_REQUIRED'
    assert f['structured_result']['count'] is None
    assert f['structured_result']['returned_count'] is None
    assert f['structured_result']['query_interpretation']['location_text'] == '부산'
    assert f['structured_result']['query_interpretation']['accident_filter_terms'] == ['충돌']
    assert all(f['structured_result']['search_execution'][k] is False for k in FLAGS)
    assert f['orchestrator_v2']['query_execution_context']['readiness'] == 'NEEDS_USER_INPUT'


def test_gate_failure_preserves_prior_execution_evidence():
    qec = QueryExecutionContext(request_id='x', original_query='query', readiness=PlanStatus.BLOCKED_DATA,
         route_plan={'analysis_type': 'feature_search_by_radius'}, blockers=['BLOCKED_DATA: source changed'])
    f = execution_gate_failure({'task_id': 'x'}, qec)['final_dict']
    assert all(f['structured_result']['search_execution'][k] is False for k in FLAGS)
    qec.provenance['spatial_execution'] = {'scope': 'target_spatial_query', **{k: True for k in FLAGS}}
    f = execution_gate_failure({'task_id': 'x'}, qec)['final_dict']
    assert all(f['structured_result']['search_execution'][k] is True for k in FLAGS)
    assert f['structured_result']['search_execution']['status'] == 'BLOCKED_AFTER_RECORDED_EXECUTION'
    assert '전체 미실행' in f['answer_text']
    assert f['structured_result']['count'] is None


class FakeCursor:
    def __init__(self, calls, fail_on): self.calls = calls; self.fail_on = fail_on
    def __enter__(self): return self
    def __exit__(self, *args): pass
    def execute(self, statement, params=None):
        self.calls.append(statement)
        selects = sum('SELECT' in s for s in self.calls)
        if self.fail_on == selects and 'SELECT' in statement: raise RuntimeError('fixture target SQL failure')
    def fetchone(self): return {'total': 0}
    def fetchall(self): return []


@pytest.mark.parametrize('spatial', [False, True])
@pytest.mark.parametrize('fail_on', [None, 1, 2])
def test_receipts_measure_sql_boundary_not_final_status(monkeypatch, spatial, fail_on):
    import psycopg2
    calls = []
    class Connection:
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def cursor(self, **kwargs): return FakeCursor(calls, fail_on)
    monkeypatch.setattr(psycopg2, 'connect', lambda *a, **kw: Connection())
    monkeypatch.setattr(graph, '_dataset_evidence_db_url', lambda: 'fixture')
    result = graph._query_accident_events_near_geometry('POINT(127 35)', radius_m=1000) if spatial else graph._query_accident_events('창원 정비불량 사고')
    receipt = result['execution']
    assert calls[0].startswith('SET LOCAL')
    assert receipt['execution_attempted'] is True and receipt['execution_started'] is True
    assert receipt['tool_called'] is True
    assert receipt['sql_executed'] is (fail_on != 1)
    assert receipt['target_sql_calls'] == (1 if fail_on == 1 else 2)
    assert receipt['status'] == ('COMPLETED' if fail_on is None else 'FAILED')
    assert result['total'] == (0 if fail_on is None else None)


def test_connection_failure_does_not_claim_sql_started(monkeypatch):
    import psycopg2
    monkeypatch.setattr(graph, '_dataset_evidence_db_url', lambda: 'fixture')
    monkeypatch.setattr(psycopg2, 'connect', Mock(side_effect=RuntimeError('fixture connect failure')))
    result = graph._query_accident_events('기관손상 사고')
    assert result['execution']['execution_attempted'] is True
    assert result['execution']['execution_started'] is False
    assert result['execution']['sql_executed'] is False
    assert result['total'] is None


def test_no_receipt_is_unknown_not_inferred_from_success():
    assert all(graph._accident_execution_receipt({'error': None})[k] is None for k in FLAGS)


def test_failed_event_query_never_claims_zero_or_success_citation(monkeypatch):
    monkeypatch.setattr(graph, '_query_accident_events', lambda *a: {'error': 'fixture', 'total': None, 'rows': [], 'terms': ['기관손상'],
        'execution': {'status': 'FAILED', **{k: False for k in FLAGS}}})
    f = asyncio.run(graph.fast_accident_event_lookup_node.__wrapped__({'query': '기관손상 사고', 'task_id': 'failed'}))['final_dict']
    assert f['status'] == 'BLOCKED'
    assert f['structured_result']['total_count'] is None and f['structured_result']['returned_count'] is None
    assert not f['evidence_bundle']['accident_relation_evidence']
    assert '사고 유무는 확인되지' in f['answer_text']


def test_failed_spatial_accident_never_claims_zero_or_success_citation(monkeypatch):
    from services.orchestrator import place_router
    monkeypatch.setattr(place_router, 'resolve_payload', lambda *a: {'status': 'RESOLVED', 'geometry': 'POINT(127 35)',
        'crs': 'EPSG:4326', 'location_text': '시험 기준점', 'location_resolution': {'source_ref': 'fixture'}})
    monkeypatch.setattr(graph, 'validate_execution_context', lambda qec: qec)
    monkeypatch.setattr(graph, 'is_execution_authorized', lambda qec: True)
    monkeypatch.setattr(graph, 'project_execution_decision', lambda *a: None)
    monkeypatch.setattr(graph, '_query_accident_events_near_geometry', lambda *a, **kw: {'error': 'fixture', 'rows': [], 'total': None,
        'execution': {'status': 'FAILED', **{k: False for k in FLAGS}}})
    f = asyncio.run(graph.fast_accident_spatial_history_lookup_node({'query': '시험 기준점 1km 사고 이력', 'task_id': 'failed'}))['final_dict']
    assert f['status'] == 'BLOCKED'
    assert f['structured_result']['total_count'] is None and f['structured_result']['returned_count'] is None
    assert not f['evidence_bundle']['accident_relation_evidence']
    assert '사고 유무는 확인되지' in f['answer_text']


def test_executed_empty_spatial_query_retains_zero_returned_objects(monkeypatch):
    # Projection-only regression: the fixture supplies an observed successful
    # empty SQL receipt, unlike unresolved location candidates. No live SQL.
    from services.orchestrator import place_router
    monkeypatch.setattr(place_router, 'resolve_payload', lambda *a: {'status': 'RESOLVED', 'geometry': 'POINT(127 35)',
        'crs': 'EPSG:4326', 'location_text': '시험 기준점', 'location_resolution': {'source_ref': 'fixture'}})
    monkeypatch.setattr(graph, 'validate_execution_context', lambda qec: qec)
    monkeypatch.setattr(graph, 'is_execution_authorized', lambda qec: True)
    monkeypatch.setattr(graph, 'project_execution_decision', lambda *a: None)
    monkeypatch.setattr(graph, '_query_accident_events_near_geometry', lambda *a, **kw: {'error': None, 'rows': [], 'total': 0,
        'execution': {'status': 'COMPLETED', 'scope': 'target_spatial_query', **{k: True for k in FLAGS}}})
    f = asyncio.run(graph.fast_accident_spatial_history_lookup_node({'query': '시험 기준점 1km 사고 이력', 'task_id': 'empty'}))['final_dict']
    assert f['status'] == 'COMPLETED'
    assert f['structured_result']['total_count'] == 0
    assert f['structured_result']['returned_count'] == 0
    assert all(f['structured_result']['search_execution'][k] is True for k in FLAGS)
