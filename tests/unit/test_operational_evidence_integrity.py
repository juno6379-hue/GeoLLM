"""Operational evidence regressions; no network, database, or paper fixtures."""
import copy
import hashlib
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from services.orchestrator import coastal_knowledge as coastal
from services.orchestrator import dataset_answer as answer
from services.orchestrator import dataset_verification as audit
from services.orchestrator.execution_validator import validate_lookup_request
from services.orchestrator.request_obligations import audit_outputs, _has_accident_result_evidence
from tests.unit.test_dataset_answer import evidence, qec


def accident_result():
    adapter = SimpleNamespace(_inspect_relation=lambda _: {
        'exists': True, 'has_select': True,
        'columns': [{'name': name} for name in ['event_id', 'geom', 'authority', 'cause', 'accident_type']]})
    context = validate_lookup_request({'query': '시험 사고 이력', 'task_id': 'fixture'}, 'accident_event_lookup',
                                     slots={'filters': {'terms': ['시험']}}, binding_adapter=adapter)
    return {'status': 'COMPLETED', 'structured_result': {
        'analysis_type': 'accident_event_lookup', 'total_count': 1,
        'search_execution': {'status': 'COMPLETED', 'source': 'serving.accident_events'},
        'events': [{'event_id': 'accident:fixture:1'}]},
        'orchestrator_v2': {'query_execution_context': context.model_dump(mode='json')},
        'evidence_bundle': {'accident_relation_evidence': [{'source_id': 'serving.accident_events',
            'source_file': 'Dataset/test.csv', 'provenance': {'method': 'structured_accident_event_lookup'}}]}}


def test_real_accident_execution_and_bound_event_evidence_satisfy_obligation():
    final = accident_result()
    assert _has_accident_result_evidence(final)
    assert audit_outputs('시험 사고 이력', final)['orchestrator_v2']['output_obligations'] == [
        {'output': 'accident_evidence', 'status': 'EVIDENCE_PRESENT_REVIEW_REQUIRED'}]


@pytest.mark.parametrize('mutation', [None, 'metadata_scope', 'no_sql', 'no_event', 'wrong_source'])
def test_native_nonempty_spatial_accident_receipt_without_invented_document_path(monkeypatch, mutation):
    from services.orchestrator.execution_validator import validate_execution_context, is_execution_authorized
    from services.orchestrator.schema_binding_adapter import SchemaBindingAdapter
    from shared.schemas.agent import QueryExecutionContext, ExecutionSlots
    from tests.unit.test_execution_validator import _fake_relation_info
    adapter = SchemaBindingAdapter()
    monkeypatch.setattr(adapter, '_inspect_relation', _fake_relation_info)
    context = validate_execution_context(QueryExecutionContext(
        request_id='spatial-fixture', original_query='선택 좌표 사고 이력',
        route_plan={'analysis_type': 'accident_spatial_history_lookup'},
        slots=ExecutionSlots(reference_geometry='POINT(129.1 35.1)', crs='EPSG:4326',
                             distance_m=1000, spatial_relation='nearby', target_term='accident_history',
                             derived_concept='accident_event')), binding_adapter=adapter)
    assert is_execution_authorized(context)
    final = accident_result()
    final['orchestrator_v2']['query_execution_context'] = context.model_dump(mode='json')
    final['structured_result']['analysis_type'] = 'accident_spatial_history_lookup'
    receipt = final['structured_result']['search_execution']
    receipt.update(scope='target_spatial_query', execution_attempted=True, execution_started=True,
                   tool_called=True, sql_executed=True)
    citation = final['evidence_bundle']['accident_relation_evidence'][0]
    citation.pop('source_file')
    citation['provenance']['method'] = 'structured_accident_spatial_history_lookup'
    if mutation == 'metadata_scope': receipt['scope'] = 'metadata_discovery'
    elif mutation == 'no_sql': receipt['sql_executed'] = False
    elif mutation == 'no_event': final['structured_result']['events'] = []
    elif mutation == 'wrong_source': citation['source_id'] = 'unbound.other'
    assert _has_accident_result_evidence(final) is (mutation is None)


@pytest.mark.parametrize('reason', ['DISTANCE_REQUIRED', 'LOCATION_REQUIRED', 'LOCATION_UNCONFIRMED', 'ACCIDENT_FILTERS_REQUIRED'])
def test_not_run_accident_type_is_not_event_evidence(reason):
    final = accident_result()
    final['status'] = 'NEEDS_CLARIFICATION'
    final['structured_result'].update(search_execution={'status': 'NOT_RUN', 'reason': reason}, events=[], total_count=None)
    final['evidence_bundle'] = {'accident_evidence': [{'text': 'generic topical mention'}]}
    observed = audit_outputs('시험 사고 이력', final)
    assert observed['status'] == 'NEEDS_CLARIFICATION'
    assert observed['orchestrator_v2']['output_obligations'][0]['status'] == 'UNMET'


@pytest.mark.parametrize('mutation', ['no_id', 'empty', 'duplicate', 'wrong_source', 'no_citation', 'wrong_citation', 'unauthorized', 'false_flag', 'string_flag'])
def test_event_evidence_cannot_be_inferred_from_route_or_unbound_rows(mutation):
    final = accident_result()
    data = final['structured_result']
    if mutation == 'no_id': data['events'] = [{'text': 'an event'}]
    elif mutation == 'empty': data.update(events=[], total_count=0)
    elif mutation == 'duplicate': data.update(events=data['events'] * 2, total_count=2)
    elif mutation == 'wrong_source': data['search_execution']['source'] = 'unbound.other'
    elif mutation == 'no_citation': final['evidence_bundle'] = {}
    elif mutation == 'wrong_citation': final['evidence_bundle']['accident_relation_evidence'][0]['source_id'] = 'other'
    elif mutation == 'unauthorized': final['orchestrator_v2']['query_execution_context']['readiness'] = 'NEEDS_USER_INPUT'
    elif mutation == 'false_flag': data['search_execution']['sql_executed'] = False
    elif mutation == 'string_flag': data['search_execution']['sql_executed'] = 'true'
    assert not _has_accident_result_evidence(final)


@pytest.mark.parametrize('query,expected_status', [('시험 사고 이력 조회', 'COMPLETED'), ('시험 사고 원인을 분석해줘', 'PARTIAL')])
def test_empty_authorized_source_query_is_distinct_from_accident_content(query, expected_status):
    final = accident_result()
    final['structured_result'].update(total_count=0, events=[])
    final['structured_result']['search_execution'].update(
        scope='target_accident_query', execution_attempted=True, execution_started=True, tool_called=True, sql_executed=True)
    result = audit_outputs(query, final)
    assert result['status'] == expected_status
    assert result['structured_result']['accident_query_result'] == 'SOURCE_QUERY_EMPTY'
    report = result['orchestrator_v2']['output_obligations'][0]
    assert report['status'] == ('SOURCE_QUERY_EMPTY' if expected_status == 'COMPLETED' else 'UNMET')
    assert not _has_accident_result_evidence(result)


def test_unobserved_zero_count_is_not_source_query_empty_success():
    final = accident_result()
    final['structured_result'].update(total_count=0, events=[])
    result = audit_outputs('시험 사고 이력 조회', final)
    assert result['status'] == 'PARTIAL'
    assert result['orchestrator_v2']['output_obligations'][0]['status'] == 'UNMET'


@pytest.mark.parametrize('kind', ['replacement', 'metadata'])
def test_exact_source_match_does_not_launder_damaged_text(kind):
    doc = dict(chunk_id='damaged', source_id='source', source_sha256='a'*64,
               title='항만', content='원문 일부가 손상되어 있음을 표시합니다.' + ('\ufffd' if kind == 'replacement' else ''),
               metadata={'damaged_field': kind == 'metadata'})
    original = copy.deepcopy(doc)
    receipts = ({'damaged': {'status': 'VERIFIED_TEXT', 'source_sha256': 'a'*64,
                            'content_sha256': hashlib.sha256(doc['content'].encode()).hexdigest()}}, {})
    accepted, excluded = audit.filter_answer_documents([doc], receipts)
    assert accepted == [] and doc == original
    assert excluded[0]['source_text_verification']['status'] == 'AUDIT_SNAPSHOT_MATCH'
    assert excluded[0]['source_text_quality']['status'] == 'SOURCE_TEXT_DAMAGED'
    assert 'content' not in excluded[0]


def test_damage_exclusion_is_reported_and_not_called_no_corpus_data(monkeypatch):
    query = '다대포항 안내정보를 알려줘'
    source = evidence(query, '다대포항 자료의 내용이 잘렸습니다.\ufffd')
    monkeypatch.setattr(answer, 'retrieve', lambda *a, **k: source)
    final = answer.build_dataset_answer({'query': query, 'task_id': 't'})['final_dict']
    assert not final['structured_result']['source_passages']
    assert final['error_code'] == 'DATASET_SOURCE_TEXT_DAMAGED'
    assert final['structured_result']['source_text_audit']['excluded_damaged_chunks'] == 1
    assert '자료가 없다는 뜻은 아닙니다' in final['answer_text']


def test_request_particles_do_not_become_required_document_topics():
    assert coastal.query_terms('다대포항 항해 안내와 보급·수리 정보를 출처와 함께 알려줘') == ['다대포항', '보급', '수리']
    assert coastal.query_terms('부산항 입구 항로서지 설명과 출처를 알려줘') == ['부산항']
    assert coastal.query_terms('부산항 항로서지와 소형선항만 본문을 함께 알려줘') == ['부산항']
    assert coastal.query_terms('천사대교 사과 관련 정보를 알려줘') == ['천사대교', '사과']


def test_document_family_and_entrance_requirement_are_kept_after_normalization():
    query = '부산항 입구 항로서지 설명과 출처를 알려줘'
    base = dict(document_type='coastal_pilot', title='부산항', content='입구 동쪽에 관한 원문 항해 설명입니다.')
    assert coastal.matches_document_constraints(query, base)
    assert not coastal.matches_document_constraints(query, {**base, 'document_type': 'small_harbour_guide'})
    assert not coastal.matches_document_constraints(query, {**base, 'content': '다른 시설에 대한 설명입니다.'})


def test_source_passages_recheck_family_and_requested_relation():
    query = '부산항 입구 항로서지 설명과 출처를 알려줘'
    doc = evidence(query)['documents'][0]
    doc.update(document_type='coastal_pilot', title='부산항', content='부산항 입구의 원문 설명을 그대로 발췌합니다.')
    assert answer._source_passages(query, {'documents': [doc]})
    assert not answer._source_passages(query, {'documents': [{**doc, 'document_type': 'small_harbour_guide'}]})
    assert not answer._source_passages(query, {'documents': [{**doc, 'content': '부산항 항만 시설의 일반 소개입니다.'}]})


def test_retrieval_enforces_named_family_and_relation_in_parameterized_sql(monkeypatch, tmp_path):
    query = '부산항 입구 항로서지 설명과 출처를 알려줘'
    monkeypatch.setattr(coastal, 'validate_lookup_request', lambda *a: qec(query))
    monkeypatch.setattr(coastal, 'ROOT', tmp_path)
    result = lambda value: SimpleNamespace(mappings=lambda: SimpleNamespace(all=lambda: value, one=lambda: value))
    conn = MagicMock(); conn.execute.side_effect = [None, result([]), result({'total': 1, 'embedded': 1})]
    context = MagicMock(); context.__enter__.return_value = conn
    db = MagicMock(); db.begin.return_value = context
    monkeypatch.setattr(coastal, 'engine', lambda: db)
    observed = coastal.retrieve(query, scope='dataset', include_spatial=False)
    statement, params = conn.execute.call_args_list[1].args
    assert 'AND document_type IN (:document_family0)' in str(statement)
    assert 'AND (content ILIKE :document_relative0 OR title ILIKE :document_relative0)' in str(statement)
    assert params['t0'] == '%부산항%' and params['document_relative0'] == '%입구%'
    assert params['document_family0'] == 'coastal_pilot'
    assert observed['document_constraints']['relative_text_terms'] == ['입구']
