"""Exercise the applied router and SSE route with offline dependencies."""
from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import requests


@pytest.fixture
def router(monkeypatch, tmp_path):
    monkeypatch.setenv('APP_STATE_DB_PATH', str(tmp_path / 'import_state.sqlite3'))
    monkeypatch.setenv('DISABLE_LLM_API', 'true')
    monkeypatch.setattr(requests.sessions.Session, 'request', Mock(side_effect=AssertionError('No live HTTP in trace test')))
    import httpx
    monkeypatch.setattr(httpx.Client, 'send', Mock(side_effect=AssertionError('No live HTTPX in trace test')))
    monkeypatch.setattr(httpx.AsyncClient, 'send', Mock(side_effect=AssertionError('No live async HTTPX in trace test')))
    import psycopg2
    monkeypatch.setattr(psycopg2, 'connect', Mock(side_effect=AssertionError('No live DB in trace test')))
    from services.orchestrator import router as module
    from services.orchestrator.task_store import PersistentTaskStore
    monkeypatch.setattr(module, 'TASK_STORE', PersistentTaskStore(str(tmp_path / 'tasks.sqlite3')))
    monkeypatch.setattr(module, 'comparison_store', lambda: SimpleNamespace(submit=lambda *_: 'test-comparison'))
    monkeypatch.setattr(module, 'observe_comparison', lambda *_: None)

    async def no_documents(_):
        return {'status': 'NOT_REQUESTED', 'documents': []}
    monkeypatch.setattr(module, '_coastal_evidence_for_query', no_documents)
    return module


def pending_state():
    return {'task_id': 'test-task', 'query': 'Port entrance Wreck 3km',
            'task_plan': {'analysis_type': 'feature_search_by_radius', 'primary_agent': 'Spatial Analysis Agent'},
            'query_execution_context': {'readiness': 'NEEDS_USER_INPUT', 'execution_permission': False,
                'blockers': ['LOCATION_UNCONFIRMED'], 'slots': {'location_text': 'Port entrance',
                'distance_m': 3000, 'reference_geometry': None, 'resolution_status': 'UNRESOLVED',
                'analysis_type': 'feature_search_by_radius', 'unresolved_slots': ['reference_geometry']}}}


def test_applied_projection_preserves_pending_contract_and_input(router):
    state = pending_state()
    original = deepcopy(state)
    trace = router.build_debug_trace(state)
    intent = trace['orchestrator_intent']
    assert intent['Intent Status'] == intent['Context Status'] == 'UNCONFIRMED'
    assert 'feature_search_by_radius' in intent['Intent']
    assert intent['Slot Check']['unresolved_slots'] == ['reference_geometry']
    assert intent['Execution Ready'] is False
    assert intent['Required Tools'] == intent['Required Data'] == []
    assert intent['Required Tools State']['status'] == 'PENDING_BINDING'
    assert trace['spatial_execution']['reference_point']['lon'] is None
    assert trace['spatial_execution']['reference_point']['lat'] is None
    assert state == original


@pytest.mark.parametrize('geometry,crs,resolution,expected', [
    ('POINT(0 0)', 'EPSG:4326', 'RESOLVED', (0, 0)),
    ({'type': 'Point', 'coordinates': [129.2, 35.1]}, 'EPSG:4326', 'CONFIRMED_INPUT', (129.2, 35.1)),
    ('POINT(129.2 35.1)', 'EPSG:4326', 'UNRESOLVED', (None, None)),
    ('POINT(129.2 35.1)', 'EPSG:5179', 'RESOLVED', (None, None)),
    ('POLYGON((0 0,1 0,1 1,0 0))', 'EPSG:4326', 'RESOLVED', (None, None)),
    ('POINT(999 999)', 'EPSG:4326', 'RESOLVED', (None, None)),
    ({'type': 'Point', 'coordinates': [True, False]}, 'EPSG:4326', 'RESOLVED', (None, None)),
])
def test_applied_reference_projection_does_not_invent_or_transform_coordinates(router, geometry, crs, resolution, expected):
    value = router._debug_reference_point({'slots': {'reference_geometry': geometry, 'crs': crs,
                                           'resolution_status': resolution}}, 'fixture')
    assert (value['lon'], value['lat']) == expected


@pytest.mark.parametrize('plan,qec,expected', [
    ({}, {}, 'NOT_RECORDED'),
    ({'tools': []}, {'readiness': 'NEEDS_USER_INPUT'}, 'PENDING_BINDING'),
    ({}, {'readiness': 'BLOCKED_DATA', 'tool_bindings': None}, 'PENDING_BINDING'),
    ({'tools': ['candidate.tool']}, {}, 'PLANNED_UNBOUND'),
    ({'required_tools_status': 'NOT_APPLICABLE'}, {}, 'NOT_APPLICABLE'),
    ({'required_tools_status': 'NOT_APPLICABLE'}, {'tool_bindings': [{'tool_id': 'verified.tool'}]}, 'BOUND'),
])
def test_empty_requirements_are_not_automatically_not_applicable(router, plan, qec, expected):
    assert router._debug_requirement(plan, qec, 'tools')['status'] == expected


@pytest.mark.asyncio
@pytest.mark.parametrize('full', [False, True])
async def test_catalogue_stream_uses_actual_workflow_identity(router, monkeypatch, full):
    monkeypatch.setenv('GEOLLM_STREAM_FULL_RESULT', str(full).lower())
    monkeypatch.setattr(router, '_is_instant_place_navigation', lambda _: False)
    state = {'task_id': 'fc-stream-fixture', 'query': 'Wreck definition', 'status': 'COMPLETED',
             'final_dict': {'status': 'COMPLETED', 'answer_text': 'Fixture definition',
                            'structured_result': {'analysis_type': 'definition_lookup'}}}
    async def stream(initial, **kwargs):
        state['task_id'] = initial['task_id']
        yield {'fixture_catalogue': {'status': 'COMPLETED'}}
    monkeypatch.setattr(router, 'orchestrator_graph', SimpleNamespace(astream=stream, get_state=lambda _: SimpleNamespace(values=state)))
    response = await router.stream_task(router.TaskCreateRequest(query=state['query']))
    events = [json.loads(part[5:].strip()) async for part in response.body_iterator]
    assert events[-1]['event'] == 'completed'
    assert events[-1]['final_result']['task_id'] == events[0]['task_id']
    assert events[-1]['comparison_id'] == 'test-comparison'
    assert events[-1]['final_result']['structured_result']['analysis_type'] == 'definition_lookup'
    assert 'task_id' not in state['final_dict']  # Projection doesn't mutate stored execution state.


@pytest.mark.asyncio
async def test_instant_stream_reuses_existing_trace(router, monkeypatch):
    monkeypatch.setattr(router, '_is_instant_place_navigation', lambda _: True)
    monkeypatch.setattr(router, 'resolve_payload', lambda *_: {})
    from services.orchestrator import korean_query_analysis
    monkeypatch.setattr(korean_query_analysis, 'analyze_query', lambda _: {'fixture': True})
    marker = {'projection': 'already-recorded'}
    def final(task_id, query, payload):
        return {'task_id': task_id, 'status': 'NEEDS_CLARIFICATION', 'debug_trace': marker,
                'structured_result': {'analysis_type': 'place_lookup'},
                'orchestrator_v2': {'route_plan': {'analysis_type': 'place_lookup'}}}
    monkeypatch.setattr(router, '_instant_place_final', final)
    monkeypatch.setattr(router, 'build_debug_trace', lambda _: pytest.fail('Must reuse existing projection'))
    response = await router.stream_task(router.TaskCreateRequest(query='Choose a port'))
    events = [json.loads(part[5:].strip()) async for part in response.body_iterator]
    assert events[-1]['event'] == 'completed'
    assert events[-1]['debug_trace'] == marker
    assert events[-1]['final_result']['debug_trace'] == marker


def test_existing_conflicting_identity_is_not_silently_replaced(router):
    state = {'task_id': 'actual', 'final_dict': {'task_id': 'different', 'status': 'COMPLETED'}}
    payload = router._terminal_result_for_stream(state)
    assert payload['final_result']['task_id'] == 'different'


def test_ui_uses_requirement_state_without_replacing_arrays():
    html = (Path(__file__).resolve().parents[2] / 'services/orchestrator/static/index.html').read_text(encoding='utf8')
    assert '(intent["Required Tools State"] || {}).display' in html
    assert '(intent["Required Data State"] || {}).display' in html
