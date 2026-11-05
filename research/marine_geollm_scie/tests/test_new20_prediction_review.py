"""Synthetic protocol checks only; never manufacture actual model annotations."""
import json
from pathlib import Path
import pytest
from research.marine_geollm_scie.evaluation import grounding_prediction_review_v3_new20 as v3
from research.marine_geollm_scie.evaluation import grounding_prediction_review_v2 as v2
from research.marine_geollm_scie.runners import rq1_new20_measurement as measurement
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'research/marine_geollm_scie/benchmark/new20_development_20261104_v1'

def test_every_new_gold_kind_has_explicit_literal_witness_route():
    # Capability fixture, not a response from a model and not a saved prediction.
    checked=0
    for gold in [BASE/'gold_atoms.jsonl',BASE/'appendix_rq1_16/gold_atoms.jsonl']:
        measurement.verify_new_gold(gold)
        for row in map(json.loads,gold.read_text(encoding='utf-8').splitlines()):
            for atom in row['atoms']+row.get('optional_atoms',[]):
                value=atom['accepted_values'][0]
                no_radius=atom['kind']=='maximum_search_radius_m' and value is None
                witness='No maximum search radius applies.' if no_radius else value
                v3.check_atom({'plan':{'synthetic_assertion':witness}},dict(kind=atom['kind'],task_id=atom['task_id'],
                    value=value,rule='explicit_no_radius' if no_radius else 'literal',review_note='Synthetic typed literal capability check only.',
                    task_scope_note='Synthetic task scope',witnesses=[{'pointer':'/plan/synthetic_assertion','literal':witness}]))
                checked+=1
    assert checked==205

def reviewed(raw):
    data=json.dumps(raw,ensure_ascii=False).encode();r=v3.prepare_review_template(data,case_id=raw['case_id'],method=raw['method'],query=raw['query'])
    r.update(status='COMPLETE',reviewer_id='SYNTHETIC_TEST',whole_response_review_note='Entire synthetic output inspected.',
      structured_field_review={k:'Synthetic field reviewed.' for k in raw['plan']},claim_sidecar=[],atoms=[])
    return data,r

def test_new_kind_compiles_but_old_contract_stays_unchanged():
    raw={'case_id':'synthetic','query':'synthetic','method':'B1','plan':{'answer':'3 km','radius_m':3000},'status':'completed'}
    data,r=reviewed(raw)
    r['atoms']=[{'prediction_id':'1','kind':'distance_unit','task_id':'query','value':'m','rule':'explicit_unit',
      'review_note':'Explicit kilometre normalization, no radius inference.','witnesses':[{'pointer':'/plan/answer','literal':'3 km'}]}]
    result=v3.compile_review(data,r)
    assert result['prediction_atoms'][0]['value']=='m' and result['contract_sha256']==v3.CONTRACT_SHA256
    assert 'distance_unit' not in v2.KINDS and result['human_review_complete'] is False
    with pytest.raises(ValueError,match='CONTRACT_MISMATCH'):v2.compile_review(data,r)

def test_prompt_or_query_is_never_prediction_witness():
    raw={'query':'3 km','plan':{}}
    atom={'kind':'distance_unit','task_id':'query','value':'m','rule':'explicit_unit','review_note':'bad',
      'witnesses':[{'pointer':'/query','literal':'3 km'}]}
    with pytest.raises(ValueError,match='MODEL_OUTPUT'):v3.check_atom(raw,atom)

def test_no_output_is_not_inferred_from_question_or_gold():
    raw={'case_id':'s','query':'all answers visible in prompt','method':'B1','status':'timeout','plan':{}}
    data,r=reviewed(raw);assert v3.compile_review(data,r)['prediction_atoms']==[]
    r['whole_response_review_note']=None
    with pytest.raises(ValueError,match='FULL_RESPONSE'):v3.compile_review(data,r)

def test_definition_owner_edition_and_relation_all_required():
    raw={'plan':{'target':'Wreck','answer':'S-101 FC 2.0.0 Wreck definition source'}}
    atom={'kind':'evidence_binding','task_id':'query','value':{'owner':'Wreck','standard':'S-101_FC_2.0.0','scope':'feature_definition_source'},
      'rule':'explicit_evidence_binding','review_note':'Synthetic owner binding.','scope_and_negation_review':'Asserted FC definition of same Wreck.',
      'ownership_review':'Explicit owner and source relation.',
      'witnesses':[{'pointer':'/plan/target','literal':'Wreck'},{'pointer':'/plan/answer','literal':raw['plan']['answer']}]}
    v3.check_atom(raw,atom)
    atom['value']['owner']='Obstruction'
    with pytest.raises(ValueError,match='OWNER'):v3.check_atom(raw,atom)
    atom['value']['owner']='Wreck';raw['plan']['answer']='S-101 FC Wreck definition source';atom['witnesses'][1]['literal']=raw['plan']['answer']
    with pytest.raises(ValueError,match='EDITION'):v3.check_atom(raw,atom)

def test_new_task_requires_actual_clause_not_feature_token():
    atom={'kind':'task_obligation','task_id':'query','value':'BOTH_SEARCHES_COMPARISON_EACH_EVIDENCE','rule':'new20_semantics',
       'review_note':'Synthetic.','scope_and_negation_review':'Asserted task scope.','witnesses':[{'pointer':'/plan/answer','literal':'비교'}]}
    with pytest.raises(ValueError,match='COMPOSITE_TASK'):v3.check_atom({'plan':{'answer':'비교'}},atom)

def test_semantic_mapping_requires_scope_review_even_when_tokens_exist():
    atom={'kind':'operator','task_id':'query','value':'nearest','rule':'new20_semantics','review_note':'Synthetic.',
       'witnesses':[{'pointer':'/plan/answer','literal':'nearest'}]}
    with pytest.raises(ValueError,match='SCOPE_NEGATION'):v3.check_atom({'plan':{'answer':'nearest'}},atom)

def test_new_measurement_does_not_accept_other_gold(tmp_path):
    with pytest.raises(ValueError,match='EXPLICIT_NEW_DEVELOPMENT'):measurement.verify_new_gold(tmp_path/'gold.jsonl')

def test_null_radius_is_not_explicit_unbounded_search():
    atom={'kind':'maximum_search_radius_m','task_id':'query','value':None,'rule':'literal','review_note':'synthetic',
      'witnesses':[{'pointer':'/plan/radius_m','literal':None}]}
    with pytest.raises(ValueError,match='NOT_EXPLICIT_NO_RADIUS'):v3.check_atom({'plan':{'radius_m':None}},atom)

def test_complete32_measurement_retains_empty_predictions_conditions_and_four_clusters(tmp_path):
    # No synthetic predictions contain GOLD. An observed empty model answer is
    # explicitly reviewed and receives FN, rather than being silently dropped.
    inputs=[json.loads(x) for x in (BASE/'appendix_rq1_16/inputs/queries.jsonl').read_text(encoding='utf-8').splitlines()]
    source=tmp_path/'source';source.mkdir();rows=[];reviews=[]
    for case in inputs:
        for method in ['B1','B2']:
            raw={'case_id':case['case_id'],'query':case['query'],'method':method,'plan':{'answer':''},'status':'completed'}
            data,review=reviewed(raw);name=case['case_id']+'_'+method+'.json'
            (source/name).write_bytes(data);reviews.append(review)
            rows.append({**raw,'raw_artifact_path':name,'raw_artifact_sha256':v3.sha(data)})
    observations=source/'observations.jsonl'
    observations.write_text('\n'.join(json.dumps(r,ensure_ascii=False) for r in rows),encoding='utf-8')
    reviewpath=tmp_path/'reviews.jsonl';reviewpath.write_text('\n'.join(json.dumps(r,ensure_ascii=False) for r in reviews),encoding='utf-8')
    out=tmp_path/'result'
    measurement.run(observations,out,reviews=reviewpath,gold=BASE/'appendix_rq1_16/gold_atoms.jsonl')
    table=json.loads((out/'condition_comparison.json').read_text(encoding='utf-8'))
    assert set(table)=={'OVERALL','OFFICIAL_TERM','DOMAIN_KOREAN','COLLOQUIAL','UNREGISTERED_SYNONYM_MIXED'}
    assert table['OVERALL']['clusters']==4 and table['OVERALL']['cases']==16
    assert all(x['a_micro_f1']==x['b_micro_f1']==0 and x['clusters']==4 for x in table.values())
    status=json.loads((out/'status.json').read_text(encoding='utf-8'))
    assert status['observations']==32 and status['human_prediction_review_complete'] is False
    assert all(v3.sha((source/r['raw_artifact_path']).read_bytes())==r['raw_artifact_sha256'] for r in rows)
