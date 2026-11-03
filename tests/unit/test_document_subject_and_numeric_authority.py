"""Lexical subjects and FC definitions must not become physical numeric authority."""
import ast
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import pytest

from services.orchestrator.catalogue_document import document_targets,resolve_catalogue_document,build_catalogue_document_response
from services.orchestrator.feature_resolver import FeatureResolver


def merge_function():
    tree=ast.parse(Path('services/orchestrator/graph.py').read_text(encoding='utf8'))
    selected=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'_merge_plan_slots','_context_value'}]
    env={'AgentRequest':object,'OrchestratorState':dict}
    exec(compile(ast.Module(body=selected,type_ignores=[]),'<real-graph-functions>','exec'),env)
    return env['_merge_plan_slots']


@pytest.mark.parametrize('query',[
    '등대의 S-101 객체 유형과 정의를 알려줘.',
    'S-101 등대의 색상 속성과 허용 값을 알려줘.',
    'S-101에서 등대 관련 문서를 찾아줘',
])
def test_lighthouse_subject_survives_without_inventing_feature(query):
    targets=document_targets(query,['등대'])
    assert targets['subjects'][0]=='등대'
    assert targets['feature_codes']==[]
    assert targets['products']==['S-101']
    assert targets['alias_bindings'][0]['unresolved_candidates']==['Light']
    assert targets['alias_bindings'][0]['execution_authorized'] is False


def test_exact_code_and_alias_are_not_replaced_by_product():
    targets=document_targets('S-101에서 난파선 Wreck의 정의를 알려줘',['침선'])
    assert targets['subjects'][0]=='Wreck'
    assert targets['feature_codes']==['Wreck']


def test_document_multi_candidate_is_explanation_not_spatial_selection():
    doc=resolve_catalogue_document('선석의 정의를 알려줘')
    assert {f['code'] for f in doc['features']}=={'Berth','HarbourFacility'}
    assert doc['unresolved_subjects'][0]['unresolved_candidates']==['MooringWarpingFacility']
    result=build_catalogue_document_response({'task_id':'test','query':'선석의 정의를 알려줘'})['final_dict']
    assert result['status']=='PARTIAL'
    assert result['structured_result']['search_execution']['status']=='NOT_RUN'
    assert '여러 객체 후보' in result['answer_text']
    assert 'MooringWarpingFacility' in result['answer_text']


def test_unmapped_subject_cannot_be_masked_by_known_secondary():
    result=build_catalogue_document_response({'task_id':'test','query':'등대와 Wreck 정의를 알려줘'})['final_dict']
    assert result['status']=='PARTIAL'
    assert [f['code'] for f in result['structured_result']['document_answer']['features']]==['Wreck']
    assert result['structured_result']['document_answer']['unresolved_subjects']


@pytest.mark.parametrize('query',['선석 주변 3km를 찾아줘','Wreck를 찾고 속성을 설명해줘','비공개 Wreck 정의를 알려줘'])
def test_no_spatial_or_policy_substitution(query):
    assert resolve_catalogue_document(query) is None


def test_missing_catalogue_retains_lexical_subject_without_crash(monkeypatch,tmp_path):
    from services.orchestrator import catalogue_document as module
    monkeypatch.setattr(module,'CATALOGUE',tmp_path/'missing.json')
    result=module.document_targets('S-101 등대의 정의',['등대'])
    assert result['subjects']==['등대']
    assert result['feature_codes']==[] and result['source_available'] is False


def test_legacy_catalogue_numbers_are_diagnostic_only(monkeypatch):
    import psycopg2
    connect=Mock(side_effect=AssertionError('Concept resolution must not query DB'))
    monkeypatch.setattr(psycopg2,'connect',connect)
    resolver=FeatureResolver()
    result=resolver.resolve('침선')
    assert result['selected_feature']=='Wreck'
    assert result['nftc_codes']==[]
    assert result['catalogue_code_candidates'][0]['code']==159
    assert result['catalogue_code_candidates'][0]['execution_authorized'] is False
    assert result['numeric_code_status']=='UNBOUND_SOURCE_NAMESPACE'
    connect.assert_not_called()


def test_partial_legacy_candidate_set_never_auto_selects_execution():
    resolver=FeatureResolver()
    resolver.aliases_map['test']='test'
    resolver.marine_terms['test']={'feature_candidates':['Wreck','UnknownLegacyFeature']}
    result=resolver.resolve('test')
    assert result['selected_feature'] is None and result['needs_clarification'] is True
    assert result['unresolved_feature_candidates']==['UnknownLegacyFeature']
    doc=resolver.resolve('test',purpose='document')
    assert doc['nftc_codes']==[]
    assert doc['unresolved_feature_candidates']==['UnknownLegacyFeature']


def test_document_candidates_do_not_force_spatial_clarification():
    resolver=FeatureResolver()
    resolver.aliases_map['test']='test'
    resolver.marine_terms['test']={'feature_candidates':['Wreck','Obstruction']}
    doc=resolver.resolve('test',purpose='document')
    assert doc['selected_feature'] is None
    assert doc['needs_clarification'] is False and doc['selection_mode']=='document_candidates'


def test_graph_merge_drops_legacy_numeric_but_preserves_feature_and_bound_slot():
    merge=merge_function()
    metadata=FeatureResolver().resolve('침선')
    metadata['nftc_codes']=[159]  # stale state from an older session
    request=SimpleNamespace(previous_agent_outputs={'resolved_nftc_codes':[159],'resolved_metadata':metadata},
        parsed_intent=SimpleNamespace(target_objects=['침선']),spatial_context=None)
    slots=merge(request,{},None)
    assert slots['target_features']==['Wreck'] and not slots.get('nftc_codes')
    # A code supplied by an independently bound runtime path is not rewritten.
    slots=merge(request,{'extracted_slots':{'nftc_codes':[101]}},None)
    assert slots['nftc_codes']==[101]


def test_graph_merge_does_not_collapse_unresolved_target():
    merge=merge_function()
    request=SimpleNamespace(previous_agent_outputs={'resolved_metadata':{'needs_clarification':True,
        'resolved_features':[{'feature_name':'Wreck'}]}},parsed_intent=SimpleNamespace(target_objects=['ambiguous']),spatial_context=None)
    assert not merge(request,{},None).get('target_features')


def test_unknown_light_never_becomes_lightallaround():
    resolver=FeatureResolver()
    assert resolver.resolve('등대')['resolved_features']==[]
    assert resolve_catalogue_document('등대의 S-101 정의를 알려줘') is None


def test_legacy_wrong_code_would_broaden_or_filter_sql_but_new_names_are_preserved():
    from services.spatial_analysis_agent.sql_compiler import SQLTemplateCompiler
    plan={'analysis_type':'feature_dwithin','target':{'feature_names':['Wreck'],'nftc_codes':[]},
        'spatial':{'distance_m':1000},'base_geometry':'POINT(129 35)','output':{'limit':10}}
    result=SQLTemplateCompiler().compile(plan)
    assert result['params']['has_nftc_codes'] is False
    assert result['params']['feature_names']==['Wreck']
