from copy import deepcopy
import json
from pathlib import Path
import socket
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from services.orchestrator.execution_observation import observed_search_execution, attach_observed_search_execution
from services.orchestrator.processing_explanation import build_processing_steps

FIXTURE=Path(__file__).parents[1]/'fixtures/execution_receipt_bridge_20261104.json'
@pytest.fixture
def captured():return json.loads(FIXTURE.read_text(encoding='utf8'))
@pytest.fixture(autouse=True)
def offline(monkeypatch):
 monkeypatch.setattr(socket.socket,'connect',lambda *a,**k:pytest.fail('No live network'))
 import psycopg2
 monkeypatch.setattr(psycopg2,'connect',lambda *a,**k:pytest.fail('No live DB'))

def native(final):return final['orchestrator_v2']['query_execution_context']['provenance']['spatial_execution']

def test_real_browser_failure_replays_as_recorded_sql_three_objects(captured):
 final=captured['final_result'];before=deepcopy(final)
 assert final['structured_result'].get('search_execution') is None
 receipt=observed_search_execution(final)
 assert receipt['status']=='COMPLETED' and receipt['total_count']==receipt['returned_count']==3
 assert receipt['identity_verified'] and receipt['query_execution_id']==final['structured_result']['query_execution_id']
 assert receipt['execution_time_ms']==169.178 and receipt['execution_time_scope']=='spatial_select_only'
 assert build_processing_steps(final)[3]['status']=='RECORDED'
 assert build_processing_steps(final)[2]['status']=='APPROVED'
 assert '공간 SQL 실행 완료' in build_processing_steps(final)[3]['detail']
 assert final==before
 attached=attach_observed_search_execution(deepcopy(final))
 assert attached['structured_result']['search_execution']==receipt

@pytest.mark.parametrize('mutation', ['task','query','execution_id','result_id','scope','revision','plan_hash','slots'])
def test_identity_scope_and_native_hash_mismatch_never_become_execution(captured,mutation):
 f=captured['final_result'];q=f['orchestrator_v2']['query_execution_context'];s=f['structured_result']
 if mutation=='task':f['task_id']='different'
 elif mutation=='query':s['original_query']='different query'
 elif mutation=='execution_id':s['query_execution_id']='fake'
 elif mutation=='result_id':s['result_id']='fake'
 elif mutation=='scope':native(f)['scope']='selected_feature_lookup'
 elif mutation=='slots':q['slots']['distance_m']=999
 else:q[mutation]=99 if mutation=='revision' else '0'*64
 r=observed_search_execution(f)
 assert r['status']=='OBSERVATION_MISMATCH'
 assert r['total_count'] is None
 assert build_processing_steps(f)[3]['status']=='OBSERVATION_MISMATCH'
 if mutation=='slots':assert build_processing_steps(f)[2]['status']=='NOT_APPROVED'

@pytest.mark.parametrize('flag',['execution_attempted','execution_started','tool_called','sql_executed','observation_complete'])
def test_missing_native_observation_not_inferred_from_count_or_completed(captured,flag):
 f=captured['final_result'];native(f)[flag]=None
 assert observed_search_execution(f)['status']=='INCOMPLETE'
 assert build_processing_steps(f)[3]['status']=='UNRECORDED'

def test_ready_and_count_without_actual_receipt_is_unrecorded(captured):
 f=captured['final_result'];f['orchestrator_v2']['query_execution_context']['provenance'].pop('spatial_execution')
 f['structured_result']['search_execution']={'status':'COMPLETED'}
 assert observed_search_execution(f)['status']=='UNRECORDED'

def test_blocked_and_missing_preflight_is_not_run_count_unknown(captured):
 f=captured['final_result'];q=f['orchestrator_v2']['query_execution_context'];q['provenance'].pop('spatial_execution')
 q['provenance']['spatial_preflight']={'scope':'target_spatial_query',**{k:False for k in ('execution_attempted','execution_started','tool_called','sql_executed')}}
 f['status']='BLOCKED';r=observed_search_execution(f)
 assert r['status']=='NOT_RUN' and r['total_count'] is None
 assert build_processing_steps(f)[3]['status']=='NOT_RUN'

def test_failed_sql_retains_attempt_and_unknown_server_flags(captured):
 f=captured['final_result'];native(f).update(observation_complete=False,execution_succeeded=False,execution_started=None,sql_executed=None,error_type='OperationalError')
 r=observed_search_execution(f)
 assert r['status']=='FAILED' and r['execution_attempted'] is True and r['sql_executed'] is None
 assert build_processing_steps(f)[3]['status']=='FAILED'

def test_observed_zero_is_distinct_from_unmeasured_and_count_mismatch(captured):
 f=captured['final_result'];s=f['structured_result'];s.update(total_count=0,count=0,returned_count=0,feature_ids=[],features=[])
 s['geojson']['features']=[];f['features']['features']=[]
 r=observed_search_execution(f);assert r['status']=='COMPLETED' and r['total_count']==0
 s['returned_count']=3
 r=observed_search_execution(f);assert r['status']=='COMPLETED' and r['total_count'] is None
 assert r['result_count_status']=='UNVERIFIED'

@pytest.mark.parametrize('operation,scope',[('public_catalogue_document_lookup','document_lookup')])
def test_other_lookup_scopes_are_not_projected_as_spatial(captured,operation,scope):
 f=captured['final_result'];f['orchestrator_v2']['query_execution_context']['route_plan']['analysis_type']=operation
 f['structured_result']['analysis_type']=operation;f['structured_result']['search_execution']={'status':'COMPLETED','scope':scope}
 assert observed_search_execution(f)=={'status':'COMPLETED','scope':scope}
 assert '공간 SQL' not in build_processing_steps(f)[3]['detail']

@pytest.mark.parametrize('mutation',['relation','source_dataset_id','dataset_id','verified_source_hash','geojson_source'])
def test_source_surface_mismatch_does_not_fake_count_or_hide_sql(captured,mutation):
 f=captured['final_result'];s=f['structured_result']
 if mutation=='relation':s['source_layer']['physical_table']='projection.other'
 elif mutation in ('source_dataset_id','dataset_id'):s['features'][0][mutation]='999'
 elif mutation=='verified_source_hash':s['verified_sources'][0]['source_sha256']='0'*64
 else:s['geojson']['features'][0]['properties']['source']='other.table'
 r=observed_search_execution(f)
 assert r['status']=='COMPLETED' # Actual SQL succeeded; a bad surface is a different failure.
 assert r['source_binding_status']=='MISMATCH'
 assert r['total_count'] is None and r['result_count_status']=='SOURCE_BINDING_MISMATCH'

def test_actual_selected_lookup_reports_one_row_without_spatial_predicate_success():
 f=json.loads((FIXTURE.parent/'selected_lookup_receipt_bridge_20261104.json').read_text(encoding='utf8'))['final_result']
 r=observed_search_execution(f)
 assert r['scope']=='selected_instance_lookup' and r['spatial_predicate_execution'] is False
 assert r['status']=='COMPLETED' and r['total_count']==r['returned_count']==1
 assert r['result_count_status']=='VERIFIED_LOOKUP_ROWS'
 assert '객체 ID 속성 조회' in build_processing_steps(f)[3]['detail']
 f['structured_result']['selected_feature_evidence']['source_ref']='other.table'
 assert observed_search_execution(f)['status']=='OBSERVATION_MISMATCH'

@pytest.mark.parametrize('which',['surface','native','both'])
def test_selected_lookup_never_promotes_false_success_flags(which):
 f=json.loads((FIXTURE.parent/'selected_lookup_receipt_bridge_20261104.json').read_text(encoding='utf8'))['final_result']
 if which in ('surface','both'):f['structured_result']['search_execution']['execution_succeeded']=False
 if which in ('native','both'):f['orchestrator_v2']['query_execution_context']['provenance']['execution']['execution_succeeded']=False
 r=observed_search_execution(f)
 assert r['status']=='OBSERVATION_MISMATCH' and r['total_count'] is None

def test_selected_lookup_observation_stays_separate_from_missing_type_and_null_result():
 root=Path('outputs/operational_four_repairs_20261104_v1/smoke_v1/raw')
 for case,expected,rows in [('missing','NOT_RUN',None),('wrong_feature','COMPLETED',1),('selected_518585','COMPLETED',1),('not_found','COMPLETED',0)]:
  path=root/case/'final.json'
  if not path.exists():continue
  f=json.loads(path.read_text(encoding='utf8'));before=f['status'];r=observed_search_execution(f)
  assert r['status']==expected and r['returned_count']==rows
  assert f['status']==before and r['scope']=='selected_instance_lookup'

@pytest.fixture
def router(monkeypatch,tmp_path):
 monkeypatch.setenv('APP_STATE_DB_PATH',str(tmp_path/'state.sqlite3'));monkeypatch.setenv('DISABLE_LLM_API','true')
 import requests,httpx
 monkeypatch.setattr(requests.sessions.Session,'request',Mock(side_effect=AssertionError('No HTTP')))
 monkeypatch.setattr(httpx.Client,'send',Mock(side_effect=AssertionError('No HTTPX')))
 monkeypatch.setattr(httpx.AsyncClient,'send',Mock(side_effect=AssertionError('No HTTPX')))
 from services.orchestrator import router as module
 return module

def test_fast_path_debug_and_stream_projection_share_native_receipt(captured,router):
 f=captured['final_result'];q=f['orchestrator_v2']['query_execution_context']
 state={'task_id':captured['task_id'],'query':captured['query'],'final_dict':f,'query_execution_context':q,'task_plan':f['orchestrator_v2']['route_plan'],'agent_result':None}
 trace=router.build_debug_trace(state)['5. 공간쿼리 실행']
 assert trace['execution_observation']['status']=='COMPLETED'
 assert trace['쿼리 결과값']=={'count':3,'returned_count':3}
 assert trace['도구 호출']==[] # no synthetic ToolCall invented from a plan
 assert trace['Agent']['agent_name']=='Spatial Analysis Agent'
 stream=router._compact_final_result_for_stream(f)
 assert stream['structured_result']['search_execution']['status']=='COMPLETED'
 assert stream['processing_steps'][3]['status']=='RECORDED'
 assert stream['structured_result']['returned_count']==3
 state['query']='stale request'
 assert router.build_debug_trace(state)['5. 공간쿼리 실행']['execution_observation']['status']=='OBSERVATION_MISMATCH'
