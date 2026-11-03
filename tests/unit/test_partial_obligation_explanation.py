from copy import deepcopy

import pytest

from services.orchestrator.request_obligations import audit_outputs


def partial():
    return {
        'status': 'PARTIAL', 'error_code': 'DOCUMENT_SOURCE_PARTIAL',
        'answer_text': '검증한 항만 원문 일부입니다.', 'summary': '원문 일부 제공',
        'structured_result': {'source_passages': [{'source_id': 'fixture:harbour', 'quote': '원문'}]},
        'evidence_bundle': {'rag': [{'source_id': 'fixture:harbour'}]},
        'orchestrator_v2': {'route_plan': {'status': 'PARTIAL'}},
    }


def test_existing_partial_discloses_missing_dceg_without_losing_passages():
    value = partial()
    original = deepcopy(value)
    result = audit_outputs('DCEG 근거를 보여줘', value)
    assert result['status'] == 'PARTIAL'
    assert result['error_code'] == original['error_code']
    assert result['structured_result']['unmet_outputs'] == ['dceg_source_evidence']
    assert 'DCEG 원문 근거' in result['answer_text']
    assert 'Feature Catalogue 정의로 대체하지 않음' in result['answer_text']
    assert original['answer_text'] in result['answer_text']
    assert original['summary'] in result['summary']
    assert result['structured_result']['source_passages'] == original['structured_result']['source_passages']
    assert result['evidence_bundle'] == original['evidence_bundle']


def test_partial_audit_is_idempotent():
    value = audit_outputs('DCEG 근거를 보여줘', partial())
    once = deepcopy(value)
    assert audit_outputs('DCEG 근거를 보여줘', value) == once


def test_partial_empty_execution_preserves_sql_success_and_explains_missing_attributes():
    value = partial()
    value['structured_result'].update(status='SUCCESS_EMPTY', total_count=0)
    result = audit_outputs('Find wrecks and explain their attributes.', value)
    assert result['structured_result']['execution_result_status'] == 'SUCCESS_EMPTY'
    assert result['structured_result']['total_count'] == 0
    assert '검색 결과가 없어 실제 객체의 속성값' in result['answer_text']
    assert '원문 일부입니다' in result['answer_text']


@pytest.mark.parametrize('status', ['BLOCKED', 'NEEDS_CLARIFICATION', 'RUNNING', 'FAILED'])
def test_nonterminal_or_blocked_states_are_not_promoted(status):
    value = partial()
    value['status'] = status
    original = deepcopy(value)
    result = audit_outputs('DCEG 근거를 보여줘', value)
    assert result['status'] == status
    assert result['answer_text'] == original['answer_text']
    assert result['summary'] == original['summary']


def test_partial_with_no_obligations_remains_identical():
    value = partial()
    before = deepcopy(value)
    assert audit_outputs('다대포항 안내 자료를 찾아줘', value) == before
