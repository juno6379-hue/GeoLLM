"""Provider schema wiring and unmodified failure observations; no model or DB calls."""
import copy
import io
import json

from research.marine_geollm_scie.baselines import plan_comparison as provider
from research.marine_geollm_scie.runners import eight_method_runner as runner


def plan():
    return {'action':'clarify','intent':'spatial_search','target_features':['Wreck'],
        'attributes':[],'spatial_relation':'intersects','location_text':None,'radius_m':None,
        'crs':None,'tool_calls':[],'evidence_refs':[],
        'missing_inputs':['reference_geometry'],'answer':'Select an area.'}


def test_provider_receives_schema_without_budget_change_or_response_repair(monkeypatch):
    payloads=[]
    original='{"answer":"Provider omitted the contract fields."}'
    def request(req, *, timeout):
        payloads.append((json.loads(req.data),timeout))
        return io.StringIO(json.dumps({'response':original,'done_reason':'stop','done':True,
            'prompt_eval_count':12,'eval_count':7}))
    monkeypatch.setattr(provider.urllib.request,'urlopen',request)
    schema=copy.deepcopy(runner.V2_PLAN_SCHEMA)
    response=provider.call_model('same public prompt',model='fixture',seed=42,
        max_tokens=768,timeout=180,response_schema=schema)
    assert len(payloads)==1
    payload,timeout=payloads[0]
    assert payload['format']==schema==runner.V2_PLAN_SCHEMA
    assert payload['options']=={'temperature':0.2,'seed':42,'num_predict':768,'num_ctx':8192}
    assert timeout==180 and response['raw_response']==original
    assert response['status']=='completed' and response['done_reason']=='stop'
    assert response['done'] is True and provider.generation_status(response)=='completed'
    candidate,valid,errors=runner.parse_candidate(response['raw_response'],schema=schema)
    assert candidate=={'answer':'Provider omitted the contract fields.'}
    assert not valid and errors


def test_real_collector_uses_contract_for_every_generation_and_preserves_failures(tmp_path,monkeypatch):
    benchmark=tmp_path/'benchmark';benchmark.mkdir()
    cases=[{'case_id':f'FORMAT_{i:02d}','query':'Find wrecks in the selected area.',
            'spatial_context':{}} for i in range(18)]
    inputs=benchmark/'queries.jsonl'
    inputs.write_text(''.join(json.dumps(c)+'\n' for c in cases),encoding='utf8')
    profile=tmp_path/'profile.json'
    profile.write_text(json.dumps({'model':'fixture','benchmark_sha256':'fixture',
        'execution_identity':{'benchmark_inputs_sha256':runner.digest(inputs)},
        'catalogue':{'path':'unused','sha256':'unused'}}),encoding='utf8')
    monkeypatch.setattr(runner,'ensure_identity',lambda *a:None)
    monkeypatch.setattr(runner,'model_digest',lambda *a:None)
    monkeypatch.setattr(runner,'public_context',lambda *a:{})
    monkeypatch.setattr(runner,'build_packet',lambda *a,**k:{'evidence_text':'fixture source'})
    requests=[]
    def generate(prompt,**kwargs):
        index=len(requests);requests.append(copy.deepcopy(kwargs))
        result={'status':'completed','raw_response':json.dumps(plan()),'latency_ms':1,
                'input_tokens':11,'output_tokens':9,'done_reason':'stop'}
        if index==0:result['raw_response']='{"answer":"incomplete contract"}'
        if index==1:result.update(status='timeout',raw_response=None,done_reason=None,
                                 input_tokens=None,output_tokens=None)
        if index==2:result.update(raw_response='{"action":',done_reason='length')
        if index==4:result.update(status='error',raw_response=None,done_reason=None,
                                 input_tokens=None,output_tokens=None)
        if index==5:result['done_reason']='length'
        if index==7:result['done_reason']='length'
        if index==11:result['done']=False
        return result
    monkeypatch.setattr(runner,'call_model',generate)
    class NoDomainExecutor:
        def __init__(self,*a,**k):pass
        def execute(self,candidate):
            return {'status':'NOT_EXECUTED','receipts':[],
                    'execution_observation':dict(runner.NO_SPATIAL)}
    monkeypatch.setattr(runner,'V2Executor',NoDomainExecutor)
    monkeypatch.setattr(runner,'ObservedDatabase',lambda **k:None)
    monkeypatch.setattr(runner,'validator_for',lambda *a,**k:lambda q:q)
    monkeypatch.setattr(runner,'call_review',lambda query,context,candidate,**k:
        ({'status':'completed','latency_ms':1,'input_tokens':1,'output_tokens':1},
         {'plan':candidate},[]))
    output=tmp_path/'run'
    manifest=runner.run(output,profile,benchmark,execute=True)
    assert manifest['rows']==126 and len(requests)==72
    for index,request in enumerate(requests):
        expected=runner.TOOL_PLAN_SCHEMA if index%4==3 else runner.V2_PLAN_SCHEMA
        assert request['response_schema']==expected
        assert request['max_tokens']==768 and request['timeout']==180 and request['seed']==42
    rows=[json.loads(line) for line in (output/'observations.jsonl').read_text(encoding='utf8').splitlines()]
    keyed={(r['case_id'],r['method']):r for r in rows}
    missing=keyed[('FORMAT_00','B0')]
    assert missing['status']=='INVALID_RESPONSE' and missing['schema_valid'] is False
    assert missing['plan']=={'answer':'incomplete contract'}
    assert missing['calls'][0]['raw_response']=='{"answer":"incomplete contract"}'
    timeout=keyed[('FORMAT_00','B1')]
    assert timeout['status']=='timeout' and timeout['schema_valid'] is None and timeout['schema_errors']==[]
    assert timeout['plan'] is None and timeout['generation_output_limit_reached'] is None
    truncated=keyed[('FORMAT_00','B2')]
    assert truncated['status']=='GENERATION_NOT_COMPLETED' and truncated['generation_output_limit_reached'] is True
    assert truncated['schema_valid'] is False
    assert truncated['calls'][0]['raw_response']=='{"action":'
    failed=keyed[('FORMAT_01','B0')]
    assert failed['status']=='error' and failed['schema_valid'] is None
    limited=keyed[('FORMAT_01','B1')]
    assert limited['schema_valid'] is True and limited['generation_finish_reason']=='length'
    assert limited['generation_output_limit_reached'] is True
    assert limited['status']=='GENERATION_NOT_COMPLETED'
    for case_id in ('FORMAT_01','FORMAT_02'):
        for method in ('B3','B4','P0','H'):
            incomplete=keyed[(case_id,method)]
            assert incomplete['status']=='GENERATION_NOT_COMPLETED'
            assert incomplete['schema_valid'] is True
            assert incomplete['plan']==plan()
            assert incomplete['execution_callback_invoked'] is False
            assert incomplete['execution_observation']['execution_attempted'] is False
            assert incomplete['compilation_failure_reason']=='GENERATION_NOT_COMPLETED'
        assert not (output/case_id/'initial_plan.json').exists()
        assert not (output/case_id/'review_call_raw.json').exists()
        assert keyed[(case_id,'B4')]['review_artifact_sha256']==keyed[(case_id,'H')]['review_artifact_sha256']
    for row in rows:
        assert runner.digest(output/row['raw_artifact_path'])==row['raw_artifact_sha256']
        if row['method'] in ('B0','B1','B2'):
            assert row['costs']['model_calls']==1 and row['costs']['retries']==0
            assert row['execution_observation']['execution_attempted'] is False
            assert row['execution_observation']['sql_executed'] is False


def test_generation_completion_is_independent_of_schema():
    base={'status':'completed','done_reason':'stop','done':True}
    assert provider.generation_status(base)=='completed'
    for patch in ({'done_reason':'length'},{'done_reason':None},{'done':False},{'done':None}):
        assert provider.generation_status(dict(base,**patch))=='GENERATION_NOT_COMPLETED'
    assert provider.generation_status({'status':'completed','done_reason':'stop'})=='completed'
    assert provider.generation_status(dict(base,status='timeout'))=='timeout'
