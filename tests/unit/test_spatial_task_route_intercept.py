"""Test actual parse-intent interception while forbidding DB/model/HTTP calls."""
import asyncio
import copy
from unittest.mock import Mock

import psycopg2
import pytest
import requests


@pytest.fixture
def routing(monkeypatch):
    monkeypatch.setenv('DISABLE_LLM_API', 'true')
    monkeypatch.setenv('GEOLLM_CAPABILITY_PGVECTOR', 'false')
    monkeypatch.setenv('GEOLLM_SEMANTIC_PRIOR_OLLAMA', 'false')
    monkeypatch.setattr(psycopg2, 'connect', Mock(side_effect=AssertionError('No DB in route fixture')))
    monkeypatch.setattr(requests.sessions.Session, 'request', Mock(side_effect=AssertionError('No HTTP in route fixture')))
    from services.orchestrator import graph, korean_query_analysis, semantic_slot_binding
    monkeypatch.setattr(korean_query_analysis, 'analyze_query', lambda query: {})
    # Simulate the legacy guard which cannot execute intersection. Supported
    # tasks must reach their own executor/validator instead of this rejection.
    monkeypatch.setattr(korean_query_analysis, 'contract_problem', lambda *args: (_ for _ in ()).throw(AssertionError('legacy guard intercepted a supported task')))
    monkeypatch.setattr(semantic_slot_binding, 'bind_semantic_slots', lambda *args: {})
    monkeypatch.setattr(graph.normalizer, 'normalize_with_debug', lambda query: {
        'normalized_query': query, 'matched_rules': [], 'canonical_terms': [], 'candidate_contexts': []})
    monkeypatch.setattr(graph.query_candidate_broker, 'build_trace', lambda *args, **kwargs: {})
    return graph


@pytest.mark.parametrize('query', [
    'Find nearest Obstruction.',
    'Find Wrecks and Obstruction within 2 km.',
    'Find Wrecks and Obstruction within 2 km and compare them.',
    'Find Wrecks within 2 km except Obstruction.',
    'Find Obstruction within the selected polygon.',
    'Find nearest Wrecks and show their photos.',
])
def test_spatial_task_and_rejected_composition_reach_task_executor(routing, monkeypatch, query):
    from services.orchestrator import spatial_task_execution
    expected = {'place_id': 's101-boundary:123', 'place_version': 'frozen-version',
                'geometry': 'POLYGON((128 34,130 34,130 36,128 36,128 34))', 'crs': 'EPSG:4326'}
    captured = []
    def execute(state):
        captured.append(copy.deepcopy(state))
        return {'status': 'BLOCKED', 'orchestrator_v2': {'route_plan': {'execution_ready': False},
                                                       'query_execution_context': {}}}
    monkeypatch.setattr(spatial_task_execution, 'execute_spatial_task', execute)
    state = {'task_id': 'route-fixture', 'query': query, 'spatial_context': copy.deepcopy(expected),
             'execution_revision': 3}
    outcome = asyncio.run(routing.parse_intent_node(state))
    assert len(captured) == 1 and captured[0]['query'] == query
    assert captured[0]['spatial_context'] == expected and captured[0]['execution_revision'] == 3
    assert outcome['query_contract_blocked'] is True
    assert routing.check_intent_parsed(outcome) == 'query_contract_stop'


def test_spatial_source_request_retains_target_while_document_only_does_not(routing):
    assert routing._requested_spatial_layer_targets('부산항 2km 해양지명을 찾아 출처도 보여줘')
    assert not routing._requested_spatial_layer_targets('해양지명 자료의 출처와 embedding 처리 과정을 설명해줘')
