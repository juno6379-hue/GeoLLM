"""Initial-plan reference contract; model responses are mocked, never executed."""
import copy
import io
import json

import pytest

from research.marine_geollm_scie.runners import structured_review as sr

def initial():
    return {'action':'search','intent':'spatial_search','target_features':['Wreck'],
        'attributes':[],'spatial_relation':'dwithin','location_text':'supplied reference',
        'radius_m':1000,'crs':'EPSG:4326','tool_calls':[{'tool_id':'spatial.query','arguments':{
            'source':'s101','feature_types':['Wreck'],'crs':'EPSG:4326',
            'reference_geometry':'POINT(129.0 35.0)','relation':'dwithin',
            'radius_m':1000,'analysis_type':'feature_search_by_radius'}}],
        'evidence_refs':[],'missing_inputs':[],'answer':''}

def decision(invalid=False,plan=None,checks=None):
    return {'initial_checks':checks or dict.fromkeys(sr.CHECK_FIELDS,'pass'),
            'invalid':invalid,'reason':'bounded observation','plan':plan}

def mock_call(monkeypatch,value,done=True,reason='stop'):
    requests=[]
    raw=json.dumps(value)
    def respond(req,timeout):
        requests.append(json.loads(req.data))
        assert timeout==180
        return io.BytesIO(json.dumps({'response':raw,'done':done,'done_reason':reason,
            'prompt_eval_count':31,'eval_count':55}).encode())
    monkeypatch.setattr(sr.urllib.request,'urlopen',respond)
    return raw,requests

@pytest.mark.parametrize('change',[{}, {'radius_m':5000},{'crs':'EPSG:3857'},
    {'source':'unregistered'}, {'feature_types':['Obstruction']},
    {'reference_geometry':None}, {'extra_argument':None}])
def test_reference_is_exact_even_when_initial_plan_is_wrong(monkeypatch,change):
    plan=initial();plan['tool_calls'][0]['arguments'].update(change)
    before=copy.deepcopy(plan)
    raw,requests=mock_call(monkeypatch,decision())
    call,review,errors=sr.call_review('request',{},plan,model='fake',seed=42)
    assert not errors and review['plan']==before and plan==before
    assert call['raw_response']==raw and call['review_response_envelope']['plan'] is None
    receipt=call['review_plan_resolution']
    assert receipt['initial_plan_sha256']==receipt['effective_plan_sha256']
    assert receipt['mode']=='REUSE_INITIAL_NO_REPAIR'
    assert receipt['execution_approved'] is False and receipt['verdict_corrected'] is False
    review['plan']['tool_calls'][0]['arguments']['radius_m']=23
    assert plan==before and len(requests)==1

@pytest.mark.parametrize('changed',[False,True])
def test_full_false_plan_remains_rejected(monkeypatch,changed):
    plan=initial();proposed=copy.deepcopy(plan)
    if changed:proposed['action']='explain'
    raw,requests=mock_call(monkeypatch,decision(plan=proposed))
    call,review,errors=sr.call_review('request',{},plan,model='fake',seed=42)
    assert review is None and 'REVIEW_ACCEPTANCE_MUST_REFERENCE_INITIAL' in errors
    assert ('REVIEW_UNDECLARED_PLAN_CHANGE' in errors)==changed
    assert call['raw_response']==raw and 'review_plan_resolution' not in call

@pytest.mark.parametrize('invalid,checks,plan',[
    (False,dict.fromkeys(sr.CHECK_FIELDS,'fail'),None),
    (True,dict.fromkeys(sr.CHECK_FIELDS,'pass'),initial()),
    (True,dict.fromkeys(sr.CHECK_FIELDS,'not_applicable'),initial())])
def test_contradictions_do_not_get_rewritten(monkeypatch,invalid,checks,plan):
    raw,_=mock_call(monkeypatch,decision(invalid,plan,checks))
    call,review,errors=sr.call_review('request',{},initial(),model='fake',seed=42)
    assert review is None and errors==['REVIEW_VERDICT_CONTRADICTION']
    assert call['raw_response']==raw and call['review_consistency']['raw_initial_invalid']==invalid

@pytest.mark.parametrize('invalid',[False,True])
def test_unknown_is_preserved_not_promoted(monkeypatch,invalid):
    checks=dict.fromkeys(sr.CHECK_FIELDS,'unknown')
    value=decision(invalid,initial() if invalid else None,checks)
    mock_call(monkeypatch,value)
    call,review,errors=sr.call_review('request',{},initial(),model='fake',seed=42)
    assert not errors and review['invalid']==invalid and review['initial_checks']==checks
    assert call['review_plan_resolution']['semantic_correctness_assessed'] is False

def test_true_null_cannot_become_repair():
    checks=dict.fromkeys(sr.CHECK_FIELDS,'fail')
    assert sr.parse_review_response(json.dumps(decision(True,None,checks)))==(None,['REVIEW_REPAIR_PLAN_REQUIRED'])

@pytest.mark.parametrize('relation,analysis',[('touches','feature_search_by_area'),
    ('covers','feature_within_area'),('nearest','nearest_feature')])
def test_declared_typed_repair_uses_same_operator_contract(monkeypatch,relation,analysis):
    plan=initial();candidate=copy.deepcopy(plan)
    candidate['spatial_relation']=relation
    candidate['tool_calls'][0]['arguments'].update(relation=relation,analysis_type=analysis)
    checks=dict.fromkeys(sr.CHECK_FIELDS,'pass');checks['tool_contract']='fail'
    raw,_=mock_call(monkeypatch,decision(True,candidate,checks))
    call,review,errors=sr.call_review('request',{},plan,model='fake',seed=42)
    assert not errors and review['plan']==candidate
    assert call['review_plan_resolution']['mode']=='DECLARED_REPAIR_CANDIDATE'
    assert call['review_plan_resolution']['execution_approved'] is False
    assert call['raw_response']==raw

def test_invalid_tool_args_not_silently_completed():
    candidate=initial();del candidate['tool_calls'][0]['arguments']['source']
    checks=dict.fromkeys(sr.CHECK_FIELDS,'fail')
    parsed,errors=sr.parse_review_response(json.dumps(decision(True,candidate,checks)))
    assert parsed is None and errors==['ValidationError']

@pytest.mark.parametrize('done,reason',[(True,'length'),(False,'stop')])
def test_unfinished_generation_still_fails(monkeypatch,done,reason):
    mock_call(monkeypatch,decision(),done,reason)
    call,review,errors=sr.call_review('request',{},initial(),model='fake',seed=42)
    assert review is None and 'GENERATION_NOT_COMPLETED' in errors
    assert 'review_plan_resolution' not in call

def test_timeout_never_retries(monkeypatch):
    requests=[]
    def timeout(*args,**kwargs):requests.append(1);raise TimeoutError('offline')
    monkeypatch.setattr(sr.urllib.request,'urlopen',timeout)
    call,review,errors=sr.call_review('request',{},initial(),model='fake',seed=42)
    assert call['status']=='timeout' and review is None and len(requests)==1

def test_expanded_fault_reference_resolution_matches_same_contract(monkeypatch):
    from research.marine_geollm_scie.runners import expanded_fault_runner as expanded
    value=decision();value['detected_fault_codes']=[]
    _,requests=mock_call(monkeypatch,value)
    call,review,errors=expanded.call_review('request',{},initial(),model='fake',seed=42)
    assert not errors and review['plan']==initial() and review['detected_fault_codes']==[]
    assert call['review_response_envelope']['plan'] is None
    assert call['review_plan_resolution']['mode']=='REUSE_INITIAL_NO_REPAIR'
    assert requests[0]['prompt'].count('REVIEW_SCHEMA:')==1
    assert requests[0]['prompt'].count('"detected_fault_codes"')==2  # required key + property, one schema
    assert requests[0]['format']==expanded.SCHEMA


def test_actual_shared_branch_controller_keeps_null_reference_and_original_plan(tmp_path,monkeypatch):
    from services.orchestrator import execution_validator
    from research.marine_geollm_scie.runners import eight_method_runner as runner
    from research.marine_geollm_scie.runners.matched_branches import freeze_initial,run_branches
    # Only controller wiring is tested here; this is not real execution approval.
    monkeypatch.setattr(execution_validator,'is_execution_authorized',lambda q:True)
    plan=initial();before=copy.deepcopy(plan)
    raw,requests=mock_call(monkeypatch,decision())
    frozen=tmp_path/'initial.json';artifact=tmp_path/'review.json';calls=[];executed=[]
    frozen_receipt=freeze_initial(frozen,case_id='synthetic',repeat=0,plan=plan,generation={})
    rows=run_branches(frozen,tmp_path/'branches',
        reviewer=lambda p:runner.review_candidate(p,case={'case_id':'synthetic','query':'Find Wreck within 1000m'},
            packet={'evidence_text':''},profile={},model='fake',seed=42,artifact=artifact,calls=calls),
        validator=lambda q:q,executor=lambda p:executed.append(copy.deepcopy(p)) or {})
    assert len(requests)==1 and len(calls)==1
    assert len(executed)==4 and all(p==before for p in executed)
    assert all(row['candidate_plan']==before for row in rows)
    assert {row['initial_plan_hash'] for row in rows}=={frozen_receipt['plan_hash']}
    shared=json.loads(artifact.read_text())
    assert shared['call']['raw_response']==raw
    assert shared['call']['review_response_envelope']['plan'] is None
    assert shared['review']['plan']==before and plan==before
