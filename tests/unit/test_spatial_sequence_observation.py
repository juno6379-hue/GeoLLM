"""Sequence display bridge replays native signed receipts; no external calls."""
from copy import deepcopy
import json
from pathlib import Path
import socket

import pytest

from services.orchestrator.execution_observation import observed_search_execution, attach_observed_search_execution, FLAGS
from services.orchestrator.spatial_task_execution import _base


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.setattr(socket.socket,'connect',lambda *args,**kwargs: pytest.fail('No network'))
    import psycopg2
    monkeypatch.setattr(psycopg2,'connect',lambda *args,**kwargs: pytest.fail('No DB'))


@pytest.fixture
def sequence():
    old=json.loads((Path(__file__).parents[1]/'fixtures/execution_receipt_bridge_20261104.json').read_text(encoding='utf8'))['final_result']
    qec=old['orchestrator_v2']['query_execution_context']
    execution_id=f"{qec['request_id']}:r{qec['revision']}:{qec['plan_hash'][:16]}"
    features=old['features']['features'];ids=[str(f['id']) for f in features]
    source='projection.s101_feature_current';layer='S101_cell_101KR005G3A44_Obstruction'
    native=qec['provenance']['spatial_execution']
    native.update(query_execution_id=execution_id,source_ref=source,matched_count=3,returned_count=3,object_ids=ids)
    for f in features:
        f['properties'].update(query_execution_id=execution_id,result_id='result:'+execution_id)
    child={'target':'Obstruction','status':'COMPLETED','count':3,'source':layer,'qec':qec,**native}
    task={'target_features':['Obstruction'],'operator':'dwithin'}
    result=_base({'task_id':qec['request_id'],'query':qec['original_query']},'COMPLETED','fixture',task,[child],features)
    result['structured_result']['count']=3
    return result


def test_single_sequence_preserves_native_success_without_outer_operation_mismatch(sequence):
    before=deepcopy(sequence);receipt=observed_search_execution(sequence)
    assert receipt['status']=='COMPLETED' and receipt['total_count']==receipt['returned_count']==3
    assert receipt['execution_readiness_scope']=='PER_SUBTASK' and receipt['identity_verified']
    assert all(receipt[k] is True for k in FLAGS)
    assert sequence==before
    attached=attach_observed_search_execution(sequence)
    assert attached['search_execution']==attached['structured_result']['search_execution']==receipt
    assert observed_search_execution(attached)==receipt


@pytest.mark.parametrize('mutation', ['request','query','native_id','child_id','revision','plan','slot',
    'flag','native_flag','count','ids','source','layer','feature_id','feature_source','feature_cell','feature_result',
    'geojson','property_surface','missing_child','duplicate_child','top_flags','target','operator'])
def test_tampered_sequence_receipt_is_not_displayed_as_verified_success(sequence,mutation):
    s=sequence['structured_result'];c=s['subtasks'][0];q=c['qec'];n=q['provenance']['spatial_execution']
    if mutation=='request': sequence['request_id']='other'
    elif mutation=='query': s['original_query']='other'
    elif mutation=='native_id': n['query_execution_id']='other'
    elif mutation=='child_id': c['query_execution_id']='other'
    elif mutation=='revision':q['revision']+=1
    elif mutation=='plan':q['plan_hash']='0'*64
    elif mutation=='slot':q['slots']['distance_m']=99
    elif mutation=='flag':c['sql_executed']=False
    elif mutation=='native_flag':n['sql_executed']=False
    elif mutation=='count':c['count']=99
    elif mutation=='ids':c['object_ids']=['wrong']
    elif mutation=='source':c['source_ref']='wrong.table'
    elif mutation=='layer':c['source']='wrong.layer'
    elif mutation=='feature_id':sequence['features']['features'][0]['id']='wrong'
    elif mutation=='feature_source':sequence['features']['features'][0]['properties']['source']='wrong.table'
    elif mutation=='feature_cell':sequence['features']['features'][0]['properties']['source_dataset_id']='999'
    elif mutation=='feature_result':sequence['features']['features'][0]['properties']['result_id']='wrong'
    elif mutation=='geojson':s['geojson']={'type':'FeatureCollection','features':[]}
    elif mutation=='property_surface':s['features']=[]
    elif mutation=='missing_child':s['subtasks']=[]
    elif mutation=='duplicate_child':s['subtasks'].append(deepcopy(c))
    elif mutation=='top_flags':sequence['search_execution']['sql_executed']=False
    elif mutation=='target':s['task_contract']['target_features'].append('Wreck')
    elif mutation=='operator':s['task_contract']['operator']='nearest'
    receipt=observed_search_execution(sequence)
    assert receipt['status']=='OBSERVATION_MISMATCH'
    assert receipt['total_count'] is None and receipt['returned_count'] is None


def test_partial_sequence_preserves_success_and_blocked_unmeasured_counts(sequence):
    s=sequence['structured_result'];blocked={'target':'Wreck','status':'BLOCKED','count':None,**dict.fromkeys(FLAGS,False)}
    s['subtasks'].append(blocked);s['task_contract']['target_features'].append('Wreck')
    s['count']=None;sequence['status']='PARTIAL';sequence['orchestrator_v2']['query_execution_context']={}
    receipt=observed_search_execution(sequence)
    assert receipt['status']=='PARTIAL' and receipt['returned_count']==3 and receipt['total_count'] is None
    assert receipt['execution_readiness_scope']=='PER_SUBTASK'
    assert sequence['orchestrator_v2']['query_execution_context']=={}
    blocked['count']=0
    assert observed_search_execution(sequence)['status']=='OBSERVATION_MISMATCH'


def test_transport_failure_retains_attempt_and_unknown_server_execution(sequence):
    s=sequence['structured_result'];c=s['subtasks'][0];n=c['qec']['provenance']['spatial_execution']
    n.update(execution_started=None,sql_executed=None,execution_succeeded=False,observation_complete=False)
    for key in ('matched_count','returned_count','object_ids'):n.pop(key)
    for key in ('matched_count','returned_count','object_ids'):c.pop(key)
    c.update(n,status='FAILED',count=None)
    sequence['features']['features']=[];s['geojson']=deepcopy(sequence['features']);s['features']=[];s['returned_count']=0
    sequence['status']='FAILED';s['count']=None
    for surface in (sequence['search_execution'],s['search_execution']):surface.update(execution_started=None,sql_executed=None)
    receipt=observed_search_execution(sequence)
    assert receipt['status']=='FAILED' and receipt['execution_attempted'] is True
    assert receipt['sql_executed'] is None and receipt['execution_started'] is None
    assert receipt['total_count'] is None


def test_preflight_stop_is_not_zero_results(sequence):
    s=sequence['structured_result'];s['subtasks']=[];s['features']=[];s['returned_count']=None;s['count']=None
    sequence['features']['features']=[];s['geojson']=deepcopy(sequence['features'])
    for surface in (sequence['search_execution'],s['search_execution']):surface.update(dict.fromkeys(FLAGS,False))
    sequence['status']='NEEDS_CLARIFICATION'
    receipt=observed_search_execution(sequence)
    assert receipt['status']=='NOT_RUN' and all(receipt[k] is False for k in FLAGS)
    assert receipt['total_count'] is None and receipt['returned_count'] is None


def test_verified_sequence_map_and_zero_result_require_native_receipts(sequence):
    from services.orchestrator.request_obligations import _has_executed_map_output, _verified_sequence_targets
    assert _has_executed_map_output(sequence)
    assert _verified_sequence_targets(sequence)=={'Obstruction'}
    c=sequence['structured_result']['subtasks'][0];n=c['qec']['provenance']['spatial_execution']
    n.update(matched_count=0,returned_count=0,object_ids=[]);c.update(n,count=0)
    sequence['features']['features']=[]
    sequence['structured_result'].update(features=[],geojson=deepcopy(sequence['features']),returned_count=0,count=0)
    sequence['map_layers'][0].update(inline_geojson=deepcopy(sequence['features']),feature_count=0)
    assert _has_executed_map_output(sequence)
    n['sql_executed']=False
    assert not _has_executed_map_output(sequence)
    assert not _verified_sequence_targets(sequence)


def test_bad_map_surface_and_unverified_legacy_targets_cannot_satisfy_sequence(sequence,monkeypatch):
    from services.orchestrator import request_obligations as output
    sequence['map_layers'][0]['inline_geojson']={'type':'FeatureCollection','features':[]}
    assert not output._has_executed_map_output(sequence)
    sequence['structured_result']['per_target_execution']=[
        {'target':'Wreck','status':'SUCCESS','source_ref':'fake','execution_receipt':{'status':'COMPLETED'}}]
    monkeypatch.setattr(output,'required_outputs',lambda query:['all_requested_feature_groups'])
    monkeypatch.setattr(output,'requested_feature_groups',lambda query:{'wreck':{'Wreck'}})
    result=output.audit_outputs(sequence['structured_result']['original_query'],sequence)
    assert result['orchestrator_v2']['output_obligations'][0]['status']=='UNMET'


def test_verified_target_satisfies_output_family_without_top_level_ready(sequence,monkeypatch):
    from services.orchestrator import request_obligations as output
    sequence['orchestrator_v2']['query_execution_context']={}
    monkeypatch.setattr(output,'required_outputs',lambda query:['all_requested_feature_groups','map_spatial_result'])
    # The tested boundary is output evidence, not the regex family's ontology mapping.
    monkeypatch.setattr(output,'requested_feature_groups',lambda query:{'obstruction':{'Obstruction'}})
    result=output.audit_outputs(sequence['structured_result']['original_query'],sequence)
    assert all(row['status']!='UNMET' for row in result['orchestrator_v2']['output_obligations'])
    assert result['orchestrator_v2']['query_execution_context']=={}


def test_partial_processing_explains_observed_child_execution(sequence):
    from services.orchestrator.processing_explanation import build_processing_steps
    s=sequence['structured_result'];s['subtasks'].append({'target':'Wreck','status':'BLOCKED','count':None,**dict.fromkeys(FLAGS,False)})
    s['task_contract']['target_features'].append('Wreck');s['count']=None
    sequence['status']='PARTIAL';sequence['orchestrator_v2']['query_execution_context']={}
    steps=build_processing_steps(sequence)
    assert steps[2]['status']=='RECORDED' and '하위 과업별' in steps[2]['detail']
    assert steps[3]['status']=='PARTIAL' and '일부 하위 과업' in steps[3]['detail']


@pytest.fixture
def router(monkeypatch,tmp_path):
    from unittest.mock import Mock
    import requests,httpx
    monkeypatch.setenv('APP_STATE_DB_PATH',str(tmp_path/'state.sqlite3'))
    monkeypatch.setenv('DISABLE_LLM_API','true')
    monkeypatch.setattr(requests.sessions.Session,'request',Mock(side_effect=AssertionError('No HTTP')))
    monkeypatch.setattr(httpx.Client,'send',Mock(side_effect=AssertionError('No HTTPX')))
    monkeypatch.setattr(httpx.AsyncClient,'send',Mock(side_effect=AssertionError('No HTTPX')))
    from services.orchestrator import router as module
    return module


def test_sequence_sse_serializer_keeps_verified_children_and_same_aggregate(sequence,router):
    result=router._compact_final_result_for_stream(sequence)
    assert result['search_execution']==result['structured_result']['search_execution']
    assert result['search_execution']['status']=='COMPLETED'
    assert result['structured_result']['subtasks']==sequence['structured_result']['subtasks']
    assert observed_search_execution(result)['status']=='COMPLETED'
