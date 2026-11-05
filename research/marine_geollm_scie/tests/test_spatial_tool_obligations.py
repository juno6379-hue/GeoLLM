"""No model/DB: task-versus-tool disclosure must not repair baseline plans."""
import copy
import hashlib
import json

import pytest

from research.marine_geollm_scie.baselines.execution_dsl import Executor
from research.marine_geollm_scie.baselines.tool_contract import TOOL_INSTRUCTIONS
from research.marine_geollm_scie.baselines.tool_obligations import spatial_tool_obligation
from research.marine_geollm_scie.baselines.v2_answer_projection import render
from research.marine_geollm_scie.runners.eight_method_runner import make_prompt, project_branch_answer


def document_plan(**changes):
    return dict({'action': 'search', 'spatial_relation': 'none', 'answer': 'unverified generated prose',
                 'tool_calls': [{'tool_id': 'catalogue.search', 'arguments': {'term': 'Wreck'}}]}, **changes)


def document_execution():
    return {'receipts': [{'tool_id': 'catalogue.search', 'status': 'TOOL_RETURNED',
                         'result': {'document_answer': {'features': [{'code': 'Wreck'}]}}}]}


@pytest.mark.parametrize('query', [
    'Find Wrecks within 2 km of a selected point.',
    'Find the nearest three Wrecks and explain their attributes.',
    'Find wrecks intersecting the selected area.',
    '선택한 항계 안의 정박지를 찾아줘.',
    '목포항 주변 2km 침선을 찾아줘.',
    '선택 영역과 맞닿는 침선만 검색해줘.',
    '3km 이내 Obstruction을 찾아주고 출처도 보여줘.',
])
def test_spatial_request_cannot_complete_from_catalogue_only(query):
    plan = document_plan(); execution = document_execution()
    original = copy.deepcopy((plan, execution))
    result = render(plan, execution, coverage={}, query=query)
    assert result['status'] == 'PARTIAL'
    assert result['task_obligation_errors'] == ['REQUESTED_SPATIAL_TASK_NOT_EXECUTED']
    assert result['spatial_tasks'] == {}
    assert result['answer_text'] == plan['answer']
    assert result['candidate_prose_is_unverified'] is True
    assert (plan, execution) == original


@pytest.mark.parametrize('query', [
    'Explain the S-101 definition of Wreck.',
    'What does nearest mean in a spatial query?',
    '침선의 정의와 속성을 설명해줘.',
    'Find the catalogue definition of Wreck.',
    'Find the definition of nearest.',
    'Search for the meaning of intersects.',
    'within의 정의를 찾아줘.',
])
def test_definition_only_is_not_forced_to_spatial_query(query):
    result = render(document_plan(action='explain'), document_execution(), coverage={}, query=query)
    assert result['status'] == 'COMPLETED'
    assert result['spatial_tool_obligation']['required'] is False
    assert 'task_obligation_errors' not in result


def test_definition_subtask_does_not_erase_separate_object_search():
    query = 'Find the definition of Wreck and show Wrecks within 2 km.'
    result = render(document_plan(), document_execution(), coverage={}, query=query)
    assert result['status'] == 'PARTIAL'
    assert result['task_obligation_errors'] == ['REQUESTED_SPATIAL_TASK_NOT_EXECUTED']


def test_plan_declared_spatial_relation_is_checked_without_reinterpreting_query():
    result = spatial_tool_obligation('', document_plan(spatial_relation='nearest'))
    assert result['required'] and result['status'] == 'REQUESTED_SPATIAL_TOOL_MISSING'
    assert result['source'] == 'declared_plan'
    assert result['semantic_correct'] is None and not result['plan_repaired']


def test_missing_geometry_clarification_is_not_replaced_or_failed():
    plan = {'action': 'clarify', 'spatial_relation': 'intersects', 'tool_calls': [],
            'missing_inputs': ['MISSING_REFERENCE_GEOMETRY'], 'answer': 'Select an area.'}
    result = render(plan, {'receipts': []}, coverage={}, query='Find wrecks intersecting the selected area.')
    assert result['status'] == 'NEEDS_USER_INPUT'
    assert result['blocker'] == 'MISSING_REFERENCE_GEOMETRY'
    assert 'task_obligation_errors' not in result


def test_observed_spatial_query_is_not_repaired_or_marked_semantically_correct():
    plan = document_plan(spatial_relation='dwithin')
    plan['tool_calls'].append({'tool_id': 'spatial.query', 'arguments': {
        'source': 's101', 'feature_types': ['Wreck'], 'radius_m': 2000, 'relation': 'dwithin'}})
    execution = document_execution()
    execution['receipts'].append({'tool_id': 'spatial.query', 'status': 'TOOL_RETURNED',
        'result': {'rows': [{'source_id': 'fixture:1', 'label': 'Wreck', 'distance_m': 123}],
                   'postcondition': 'fixture'}})
    result = render(plan, execution, coverage={}, query='Find Wrecks within 2km.')
    assert result['status'] == 'COMPLETED'
    assert result['spatial_tasks']['Wreck']['object_ids'] == ['fixture:1']
    assert result['spatial_tool_obligation']['semantic_correct'] is None


def test_receipt_cannot_be_reassigned_to_another_tool():
    execution = document_execution(); execution['receipts'][0]['tool_id'] = 'spatial.query'
    result = render(document_plan(), execution, coverage={}, query='Explain Wreck.')
    assert result['status'] == 'PARTIAL'
    assert result['projection_errors'][0]['reason'] == 'CALL_RECEIPT_TOOL_MISMATCH'
    assert 'document_answer' not in result


def test_an_unexecuted_call_cannot_be_hidden_by_successful_receipt():
    plan = document_plan(); plan['tool_calls'].append({'tool_id': 'spatial.query', 'arguments': {}})
    result = render(plan, document_execution(), coverage={}, query='Find Wrecks within 2km.')
    assert result['status'] == 'PARTIAL'
    assert result['projection_errors'][0]['reason'] == 'CALL_RECEIPT_COUNT_MISMATCH'


def test_branch_passes_original_query_even_if_model_dropped_relation():
    branch = {'query': 'Find wrecks within 2 km.', 'candidate_plan': document_plan(),
              'execution': document_execution(), 'status': 'EXECUTED'}
    before = copy.deepcopy(branch)
    project_branch_answer(branch, {})
    assert branch['emitted_answer']['status'] == 'PARTIAL'
    for key in before:
        assert branch[key] == before[key]


def test_prompt_clarifies_tools_without_changing_no_tool_conditions():
    case = {'query': 'Find Wrecks within 2km.'}; packet = {'evidence_text': ''}
    agent = make_prompt(case, packet, {}, tools=True)
    direct = make_prompt(case, packet, {}, tools=False)
    assert TOOL_INSTRUCTIONS in agent
    assert 'Catalogue/document lookup cannot replace it.' in agent
    assert 'An available reference candidate is not a user selection.' in agent
    assert TOOL_INSTRUCTIONS not in direct and 'No domain tools available' in direct


def test_catalogue_receipt_explicitly_excludes_spatial_instances(tmp_path):
    path = tmp_path / 'fc.json'
    path.write_text(json.dumps({'features': [{'code': 'Wreck'}]}))
    class NoDatabase:
        def query(self, *args):
            raise AssertionError('Catalogue lookup must not query spatial DB')
    executor = Executor(NoDatabase(), catalogue=path,
                        catalogue_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), anchors=[], coverage={})
    result = executor.call('catalogue.search', {'term': 'Wreck'})
    assert result['execution_scope'] == 'CATALOGUE_SCHEMA_ONLY'
    assert result['spatial_predicate_execution'] is False
    assert result['instance_values_provided'] is False
