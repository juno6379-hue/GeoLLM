"""Real 32-row appendix collector with fake retrieval/model boundaries only."""
import json
from pathlib import Path
import pytest
from research.marine_geollm_scie.runners import run_rq1_appendix as runner

BENCH=runner.ROOT/'research/marine_geollm_scie/benchmark/new20_development_20261104_v1/appendix_rq1_16/inputs'

def profile(tmp_path):
    value={'study_contract':{'path':(BENCH/'manifest.json').relative_to(runner.ROOT).as_posix(),'sha256':runner.sha(BENCH/'manifest.json')},
       'benchmark_sha256':runner.sha(BENCH/'manifest.json'),
       'execution_identity':{'benchmark_inputs_sha256':runner.sha(BENCH/'queries.jsonl')},
       'contains_gold_answers':False,'temperature':0.2,'context_tokens':8192,'model':'fixture','seed':42}
    path=tmp_path/'profile.json';path.write_text(json.dumps(value),encoding='utf-8');return path

def valid_plan():
    return {'action':'explain','intent':'definition','target_features':['Wreck'],'attributes':[],
      'spatial_relation':'none','location_text':None,'radius_m':None,'crs':None,'tool_calls':[],
      'evidence_refs':[],'missing_inputs':[],'answer':'fixture model answer'}

@pytest.fixture
def boundaries(monkeypatch):
    seen={'identity':0,'models':0,'digests':0,'generation_requests':[]}
    def identity(*args):seen['identity']+=1
    def digest(*args):seen['digests']+=1
    def model(*args,**kwargs):
        seen['models']+=1
        seen['generation_requests'].append(kwargs)
        return {'status':'completed','raw_response':json.dumps(valid_plan()),'latency_ms':1,'input_tokens':10,'output_tokens':5,'done_reason':'stop'}
    monkeypatch.setattr(runner,'ensure_identity',identity);monkeypatch.setattr(runner,'model_digest',digest)
    monkeypatch.setattr(runner,'call_model',model)
    monkeypatch.setattr(runner,'build_packet',lambda *a,**k:{'evidence_text':'fixture source','packet_sha256':'a'*64,'sources':[]})
    return seen

def test_prepare_never_calls_model(tmp_path,boundaries):
    out=runner.run(profile(tmp_path),BENCH,tmp_path/'out')
    assert out['status']=='PREPARED' and boundaries['models']==boundaries['digests']==0

def test_actual_collector32_hashes_no_gold_no_domain_calls(tmp_path,boundaries):
    out=tmp_path/'out';manifest=runner.run(profile(tmp_path),BENCH,out,execute=True)
    assert manifest['status']=='COLLECTED_PENDING_RQ1_ANNOTATION' and manifest['observed_rows']==32
    rows=[json.loads(s) for s in (out/'observations.jsonl').read_text(encoding='utf-8').splitlines()]
    assert len(rows)==32 and boundaries['models']==32
    assert all(c['response_schema']==runner.V2_PLAN_SCHEMA and c['max_tokens']==768
               and c['timeout']==180 for c in boundaries['generation_requests'])
    assert all(runner.sha(out/r['raw_artifact_path'])==r['raw_artifact_sha256'] for r in rows)
    assert all(r['prediction_atoms'] is None and r['semantic_score'] is None and not r['domain_tools_executed'] for r in rows)
    assert all(r['costs']['model_calls']==1 and r['costs']['sql_calls']==0 and r['costs']['tool_calls']==0 for r in rows)

def test_invalid_and_timeout_not_dropped_or_repaired(tmp_path,boundaries,monkeypatch):
    n=0
    def model(*a,**k):
        nonlocal n;n+=1
        if n==1:return {'status':'completed','raw_response':'truncated {','input_tokens':3,'output_tokens':2,'done_reason':'length'}
        if n==2:return {'status':'timeout','raw_response':None,'input_tokens':None,'output_tokens':None}
        if n==3:return {'status':'error','raw_response':None,'input_tokens':None,'output_tokens':None}
        if n==4:return {'status':'completed','raw_response':json.dumps(valid_plan()),'input_tokens':10,'output_tokens':5,'done_reason':'length'}
        if n==5:return {'status':'completed','raw_response':json.dumps(valid_plan()),'input_tokens':10,'output_tokens':5,'done_reason':'stop','done':False}
        return {'status':'completed','raw_response':json.dumps(valid_plan()),'input_tokens':10,'output_tokens':5,'done_reason':'stop'}
    monkeypatch.setattr(runner,'call_model',model)
    out=tmp_path/'out';manifest=runner.run(profile(tmp_path),BENCH,out,execute=True)
    rows=[json.loads(s) for s in (out/'observations.jsonl').read_text(encoding='utf-8').splitlines()]
    assert len(rows)==32 and rows[0]['status']=='GENERATION_NOT_COMPLETED' and rows[1]['status']=='timeout'
    assert rows[0]['calls'][0]['raw_response']=='truncated {' and rows[1]['plan'] is None
    assert rows[0]['generation_output_limit_reached'] is True
    assert rows[1]['schema_valid'] is None and rows[1]['schema_errors']==[]
    assert rows[2]['status']=='error' and rows[2]['schema_valid'] is None
    assert rows[3]['schema_valid'] is True and rows[3]['generation_output_limit_reached'] is True
    assert rows[3]['status']=='GENERATION_NOT_COMPLETED'
    assert rows[4]['status']=='GENERATION_NOT_COMPLETED' and rows[4]['schema_valid'] is True

def test_source_failure_stops_with_raw_preserved(tmp_path,boundaries,monkeypatch):
    n=0
    def check(*a):
        nonlocal n;n+=1
        if n==4:raise ValueError('fixture source changed')
    monkeypatch.setattr(runner,'ensure_identity',check)
    out=tmp_path/'out'
    with pytest.raises(ValueError,match='source changed'):runner.run(profile(tmp_path),BENCH,out,execute=True)
    manifest=json.loads((out/'manifest.json').read_text(encoding='utf-8'))
    assert manifest['status']=='STOPPED' and manifest['observed_rows']==1
    assert len(list(out.glob('*/B1_raw.json')))==1

def test_retrieval_exception_preserves_condition_no_model(tmp_path,boundaries,monkeypatch):
    def fail(*a,**k):raise OSError('fixture source unavailable')
    monkeypatch.setattr(runner,'build_packet',fail)
    out=tmp_path/'out';runner.run(profile(tmp_path),BENCH,out,execute=True)
    rows=[json.loads(s) for s in (out/'observations.jsonl').read_text(encoding='utf-8').splitlines()]
    assert len(rows)==32 and all(r['status']=='RETRIEVAL_ERROR' for r in rows)
    assert boundaries['models']==0 and all(r['costs']['model_calls']==0 for r in rows)

def test_profile_input_hash_tamper_refused_before_model(tmp_path,boundaries):
    p=profile(tmp_path);v=json.loads(p.read_text(encoding='utf-8'));v['execution_identity']['benchmark_inputs_sha256']='0'*64;p.write_text(json.dumps(v))
    with pytest.raises(ValueError,match='query profile hash'):runner.run(p,BENCH,tmp_path/'out',execute=True)
    assert boundaries['models']==0 and not (tmp_path/'out').exists()
