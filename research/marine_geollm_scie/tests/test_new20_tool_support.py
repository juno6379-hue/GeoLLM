"""New research tools use fixture DB only; no operational or model invocation."""
import copy
import hashlib
import json
import pytest
from jsonschema import Draft202012Validator
from research.marine_geollm_scie.baselines.v2_runtime import V2Executor,ToolBlocked,finite_scope,spatial_statement
from research.marine_geollm_scie.baselines.execution_dsl import Executor
from research.marine_geollm_scie.baselines.tool_contract import TOOL_SCHEMAS
from research.marine_geollm_scie.baselines.v2_answer_projection import render
from research.marine_geollm_scie.baselines.lossless_qec import compile_plan

class DB:
    def __init__(self):self.events=[];self.scope='metadata';self.requests=[];self.rows=[]
    def query(self,body,args):
        self.requests.append((body,copy.deepcopy(args)))
        self.events.append({'scope':self.scope,'sql_executed':True,'succeeded':True})
        return copy.deepcopy(self.rows)

@pytest.fixture
def executor(tmp_path):
    p=tmp_path/'fc.json';p.write_text(json.dumps({'features':[{'code':'Obstruction'},{'code':'Wreck'}]}))
    return V2Executor(DB(),catalogue=p,catalogue_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),anchors=[],
      coverage={'s101':{'scope_verified':True,'scope_type':'FINITE_SOURCE_RECORDS','source_dataset_ids':[9],
        'target_features':['Obstruction'],'source_sha256':'1'*64,'bbox_epsg4326':None,
        'source_geometry_wkt':'POLYGON((0 0,1 0,1 1,0 1,0 0))','real_world_complete':False}})

def spatial(**kw):return dict(source='s101',relation='nearest',radius_m=None,k=3,feature_types=['Obstruction'],crs='EPSG:4326',reference_geometry='POINT(0.5 0.5)',**kw)
def lookup(**kw):return dict(source='s101',feature_id=73,feature='Obstruction',attributes=['valueOfSounding'],analysis_type='selected_feature_lookup',**kw)

def test_nearest_k_and_source_filter_are_explicit(executor):
    executor.call('spatial.query',spatial());sql,values=executor.db.requests[-1]
    assert 'LIMIT 3' in sql and 'ST_DWithin' not in sql
    assert 'p.dataset_id IN' in sql and values['source_dataset_ids']==[9]
    assert 'ST_Distance(p.geometry::geography' in sql and 'ST_Centroid' not in sql

@pytest.mark.parametrize('bad',[0,-1,101,True,2.5,'3',None])
def test_bad_k_not_repaired(executor,bad):
    args=spatial();args['k']=bad
    with pytest.raises(ToolBlocked,match='INVALID_NEAREST_K'):executor.call('spatial.query',args)
    assert executor.db.requests==[]

def test_default_nearest_one_and_touches_distinct():
    assert 'LIMIT 1' in spatial_statement('s101','nearest')
    sql=spatial_statement('s101','touches');assert 'ST_Touches' in sql and 'ST_Intersects' not in sql

def test_finite_domain_rejects_other_feature(executor):
    args=spatial();args['feature_types']=['Wreck']
    with pytest.raises(ToolBlocked,match='FINITE_SOURCE_TARGET'):executor.call('spatial.query',args)
    assert not executor.db.requests

def test_finite_snapshot_scope_cannot_be_box_or_world_complete(executor):
    scope=executor.coverage['s101'];record={'coverage':dict(scope,selection='FINITE_SOURCE_RECORDS')}
    assert finite_scope(record,scope)==scope
    for change in ({'real_world_complete':True},{'bbox_epsg4326':[0,0,1,1]},{'source_dataset_ids':[10]}):
        with pytest.raises(ToolBlocked):finite_scope(record,dict(scope,**change))

def test_selected_exact_id_does_not_execute_spatial_predicate(executor):
    executor.db.rows=[{'source_id':'73','label':'Obstruction','dataset_id':9,'dataset_version_id':9,'attributes':{'valueOfSounding':'7.5','other':'unrequested'}}]
    plan={'action':'search','tool_calls':[{'tool_id':'features.lookup','arguments':lookup()}]}
    out=executor.execute(plan);result=out['receipts'][0]['result']
    assert result['rows'][0]['attributes']=={'valueOfSounding':'7.5'}
    assert result['rows'][0]['requested_attributes'][0]['fc_binding_status']=='UNVERIFIED'
    assert result['spatial_predicate_execution'] is False
    assert out['execution_observation']['sql_executed'] is False
    assert out['selected_lookup_observation']['sql_executed'] is True
    assert executor.db.requests[-1][1]=={'feature_id':'73'}

def test_unknown_requested_attribute_remains_absent_no_fallback(executor):
    executor.db.rows=[{'source_id':'73','label':'Obstruction','dataset_id':9,'attributes':{'valueOfSounding':'7.5'}}]
    args=lookup();args['attributes']=['invented']
    result=executor.call('features.lookup',args);row=result['rows'][0]
    assert row['attributes']=={} and row['requested_attributes'][0]['actual_status']=='ABSENT_IN_SOURCE'
    projected=render({'tool_calls':[{'tool_id':'features.lookup','arguments':args}]},
      {'receipts':[{'tool_id':'features.lookup','status':'TOOL_RETURNED','result':result}]},coverage=executor.coverage)
    assert projected['status']=='PARTIAL'
    assert projected['selected_instance_tasks'][0]['requested_attributes']==['invented']
    assert 'no substitute' in projected['selected_instance_answer']
    assert projected['spatial_tasks']=={}

@pytest.mark.parametrize('field,bad',[('feature_id',True),('feature_id','73 OR 1=1'),('feature',[]),('attributes',[{}]),('attributes',[]),('attributes',['a','a'])])
def test_bad_selected_arguments_not_sql(executor,field,bad):
    args=lookup();args[field]=bad
    with pytest.raises(ToolBlocked):executor.call('features.lookup',args)
    assert not executor.db.requests

def test_type_mismatch_observed_no_substitution(executor):
    executor.db.rows=[{'source_id':'73','label':'Wreck','dataset_id':9,'attributes':{}}]
    with pytest.raises(ToolBlocked,match='SELECTED_FEATURE_TYPE_MISMATCH'):executor.call('features.lookup',lookup())

def test_actual_attribute_fc_binding_and_projection_identity(executor,monkeypatch):
    executor.db.rows=[{'source_id':'73','label':'Obstruction','dataset_id':9,'dataset_version_id':9,'attributes':{'valueOfSounding':'7.5'}}]
    doc={'attribute_bindings':[{'owner':'Obstruction','attribute':'valueOfSounding','attribute_definition':'fixture source definition','attribute_locator':'FC/valueOfSounding','owner_locator':'FC/Obstruction'}],
         'evidence':{'source_sha256':'a'*64,'source_path':'fixture.xml'}}
    monkeypatch.setattr(Executor,'call',lambda *a,**k:{'document_answer':doc})
    result=executor.call('features.lookup',lookup())
    plan={'tool_calls':[{'tool_id':'features.lookup','arguments':lookup()}]}
    execution={'receipts':[{'tool_id':'features.lookup','status':'TOOL_RETURNED','result':result}]}
    projected=render(plan,execution,coverage=executor.coverage)
    assert projected['status']=='COMPLETED' and projected['selected_instance_tasks'][0]['status']=='OBSERVED_VALUE_AND_FC_LINK'
    changed=copy.deepcopy(execution);changed['receipts'][0]['result']['rows'][0]['requested_attributes'][0]['actual_evidence']['source_id']='other'
    bad=render(plan,changed,coverage=executor.coverage)
    assert bad['status']=='PARTIAL' and bad['projection_errors']

def test_new_typed_interfaces_accept_nearest_and_selected():
    schema=next(s for s in TOOL_SCHEMAS if s['properties']['tool_id']['const']=='spatial.query')
    args=spatial();args['analysis_type']='nearest_feature'
    assert not list(Draft202012Validator(schema).iter_errors({'tool_id':'spatial.query','arguments':args}))
    schema=next(s for s in TOOL_SCHEMAS if s['properties']['tool_id']['const']=='features.lookup')
    assert not list(Draft202012Validator(schema).iter_errors({'tool_id':'features.lookup','arguments':lookup()}))

def test_lossless_original_selected_and_k_are_preserved_without_inference():
    plan={'tool_calls':[{'tool_id':'features.lookup','arguments':lookup()}]}
    compiled=compile_plan(plan)
    assert compiled[0]['trace']['original_plan']==plan
    assert compiled[0]['trace']['semantic_inference_performed'] is False
    # Unsupported native field binding is not replaced by an inferred geometry or approval.
    assert compiled[0]['qec'].slots.reference_geometry is None
    assert compiled[0]['qec'].readiness!='EXECUTION_READY'
