"""Project observed target SQL facts for displays without granting execution authority."""
from __future__ import annotations
import hashlib
import json
import math

FLAGS=('execution_attempted','execution_started','tool_called','sql_executed')
SPATIAL_OPERATIONS={'feature_search_by_radius','feature_search_by_area'}

def _mapping(value):return value if isinstance(value,dict) else {}
def _count(value):return isinstance(value,int) and not isinstance(value,bool) and value>=0

def _source_surfaces(structured,result,qec):
    bindings=[b for b in qec.get('data_bindings',[]) if b.get('relation') and b.get('dataset_id')]
    source=_mapping(structured.get('source_layer'))
    matches=[b for b in bindings if b['relation']==source.get('physical_table') and b['dataset_id']==source.get('layer_id')]
    if not matches:return 'MISMATCH'
    coverage=_mapping(_mapping(qec.get('provenance')).get('coverage_validation')).get('sources',[])
    approved=[c for c in coverage if any(c.get('relation')==b['relation'] and c.get('dataset_id')==b['dataset_id'] for b in matches)]
    if not approved:return 'UNVERIFIED'
    for declared in structured.get('verified_sources',[]):
        if not any(all(declared.get(k)==c.get(k) for k in ('dataset_id','source_asset','source_sha256','source_dataset_ids')) for c in approved):return 'MISMATCH'
    rows=[]
    if isinstance(structured.get('features'),list):rows.extend(structured['features'])
    for geojson in (structured.get('geojson'),result.get('features')):
        if isinstance(geojson,dict) and geojson.get('type')=='FeatureCollection':
            rows.extend(_mapping(f.get('properties')) for f in geojson.get('features',[]))
    for row in rows:
        candidates=[c for c in approved if c.get('relation')==row.get('source') and c.get('dataset_id')==row.get('dataset_id')]
        if not candidates:return 'MISMATCH'
        ids={str(v) for c in candidates for v in (c.get('source_dataset_ids') or [])}
        if ids and str(row.get('source_dataset_id')) not in ids:return 'MISMATCH'
        if not ids:return 'UNVERIFIED'
    return 'VERIFIED_NATIVE_BINDING'

def _identity(result,structured,qec,operation):
    task=result.get('task_id') or result.get('request_id')
    return (bool(task) and qec.get('request_id')==task and qec.get('task_id') in (None,task)
            and result.get('request_id') in (None,task) and bool(qec.get('original_query'))
            and qec.get('original_query')==structured.get('original_query')
            and structured.get('analysis_type')==operation)

def _selected_observation(result,structured,qec,existing):
    from services.orchestrator.execution_validator import is_execution_authorized
    from shared.schemas.agent import QueryExecutionContext
    scope='selected_instance_lookup';operation='selected_feature_lookup'
    receipt={**existing,'observation_version':'target-sql-display/v1','scope':scope,'operation':operation,
             'request_id':qec.get('request_id'),'query_execution_id':None,'tool_ids':[],
             'total_count':None,'returned_count':None,'result_count_status':'UNVERIFIED',
             'execution_time_ms':None,'execution_time_scope':None,'status':'UNRECORDED',
             'origin':'query_execution_context.provenance.execution',
             'count_scope':'OBSERVED_ID_LOOKUP_ROWS_NOT_ACCEPTED_RESULTS',
             'spatial_predicate_execution':False,'identity_verified':_identity(result,structured,qec,operation)}
    if not receipt['identity_verified']:
        receipt.update(status='OBSERVATION_MISMATCH',reason='REQUEST_OR_OPERATION_MISMATCH');return receipt
    if existing.get('status')=='NOT_RUN' and all(existing.get(k) is False for k in FLAGS):
        receipt['status']='NOT_RUN';return receipt
    if existing.get('status')=='FAILED':receipt['status']='FAILED';return receipt
    native=_mapping(_mapping(qec.get('provenance')).get('execution'))
    try:authorized=is_execution_authorized(QueryExecutionContext.model_validate(qec))
    except (ValueError,TypeError):authorized=False
    source=existing.get('source_ref');execution_id=native.get('query_execution_id')
    matches=any(b.get('relation')==source for b in qec.get('data_bindings',[]))
    proof=(authorized and matches and source==native.get('source_ref') and bool(execution_id)
           and native.get('tool_id')=='postgis.selected_feature_lookup'
           and native.get('status')==existing.get('status')=='COMPLETED'
           and native.get('execution_succeeded') is True and existing.get('execution_succeeded') is True
           and all(native.get(k) is True and existing.get(k) is True for k in FLAGS)
           and existing.get('returned_rows')==native.get('returned_rows') and _count(native.get('returned_rows')))
    if not proof:
        receipt.update(status='OBSERVATION_MISMATCH',reason='SELECTED_LOOKUP_NATIVE_RECEIPT_MISMATCH');return receipt
    evidence=_mapping(structured.get('selected_feature_evidence'))
    if evidence and (evidence.get('source_ref')!=source or evidence.get('query_execution_id')!=execution_id
                     or str(evidence.get('feature_id'))!=str(_mapping(qec.get('slots')).get('feature_instance_id'))):
        receipt.update(status='OBSERVATION_MISMATCH',reason='SELECTED_INSTANCE_EVIDENCE_MISMATCH');return receipt
    receipt.update(status='COMPLETED',execution_succeeded=True,query_execution_id=execution_id,
                   total_count=native['returned_rows'],returned_count=native['returned_rows'],
                   result_count_status='VERIFIED_LOOKUP_ROWS',source_binding_status='VERIFIED_NATIVE_BINDING',
                   tool_ids=['postgis.selected_feature_lookup'])
    return receipt

def _counts(structured,result):
    total=structured.get('total_count');returned=structured.get('returned_count')
    if not _count(total) or not _count(returned) or returned>total:return None,None,'UNVERIFIED'
    if structured.get('count') is not None and structured['count']!=total:return None,None,'MISMATCH'
    checks=[]
    for value in (structured.get('features'),structured.get('geojson'),result.get('features')):
        if isinstance(value,list):checks.append(len(value)==returned)
        elif isinstance(value,dict) and value.get('type')=='FeatureCollection' and isinstance(value.get('features'),list):checks.append(len(value['features'])==returned)
    ids=structured.get('feature_ids')
    if isinstance(ids,list):checks.append(len(ids)==len(set(map(str,ids)))==returned)
    if not checks or not all(checks):return None,None,'MISMATCH'
    return total,returned,'VERIFIED_RESULT_SURFACES'

def observed_search_execution(result):
    """Return a canonical observation for native radius/area paths; preserve other scopes.

    Counts, readiness and final COMPLETED alone are never evidence of execution.
    This reads already recorded observations only; no SQL/model/network calls.
    """
    from services.orchestrator.execution_validator import is_execution_authorized
    from shared.schemas.agent import QueryExecutionContext
    structured=_mapping(result.get('structured_result'));orch=_mapping(result.get('orchestrator_v2'))
    qec=_mapping(orch.get('query_execution_context') or result.get('query_execution_context'))
    plan=_mapping(qec.get('route_plan') or orch.get('route_plan'))
    operation=plan.get('analysis_type') or structured.get('analysis_type')
    existing=_mapping(structured.get('search_execution'))
    if operation=='selected_feature_lookup':return _selected_observation(result,structured,qec,existing)
    if operation not in SPATIAL_OPERATIONS:return dict(existing)
    provenance=_mapping(qec.get('provenance'))
    native=_mapping(provenance.get('spatial_execution')) or _mapping(provenance.get('spatial_preflight'))
    if not native and existing.get('status')=='NOT_RUN' and all(existing.get(k) is False for k in FLAGS):native=existing
    receipt={**native,'observation_version':'target-sql-display/v1','scope':'target_spatial_query',
             'native_scope':native.get('scope'),'operation':operation,'status':'UNRECORDED',
             'request_id':qec.get('request_id'),'query_execution_id':None,'tool_ids':[],
             'total_count':None,'returned_count':None,'result_count_status':'UNVERIFIED',
             'execution_time_ms':None,'execution_time_scope':None,
             'origin':'query_execution_context.provenance.spatial_execution'}
    for key in FLAGS:receipt.setdefault(key,None)
    task=result.get('task_id') or result.get('request_id')
    identity=_identity(result,structured,qec,operation)
    receipt['identity_verified']=identity
    if not identity:
        receipt.update(status='OBSERVATION_MISMATCH',reason='REQUEST_OR_OPERATION_MISMATCH');return receipt
    if not native:return receipt
    if native.get('scope') not in {'SPATIAL_EXECUTION_ONLY','target_spatial_query'}:
        receipt.update(status='OBSERVATION_MISMATCH',reason='EXECUTION_SCOPE_MISMATCH');return receipt
    if all(native.get(k) is False for k in FLAGS):
        receipt.update(status='NOT_RUN',origin='query_execution_context.provenance.spatial_preflight');return receipt
    if native.get('execution_succeeded') is False:
        receipt.update(status='FAILED',reason='TARGET_SQL_FAILURE_OR_UNCONFIRMED_SERVER_EXECUTION');return receipt
    if not (native.get('observation_complete') is True and native.get('execution_succeeded') is True and all(native.get(k) is True for k in FLAGS)):
        receipt.update(status='INCOMPLETE',reason='INCOMPLETE_NATIVE_OBSERVATION');return receipt
    try:authorized=is_execution_authorized(QueryExecutionContext.model_validate(qec))
    except (ValueError,TypeError):authorized=False
    if not authorized:
        receipt.update(status='OBSERVATION_MISMATCH',reason='NATIVE_EXECUTION_VALIDATION_MISMATCH');return receipt
    snapshot_hash=hashlib.sha256(json.dumps(qec.get('snapshot_versions') or {},sort_keys=True).encode()).hexdigest()[:12]
    plan_hash=qec.get('plan_hash')
    expected=f"{task}:r{qec.get('revision')}:{str(plan_hash)[:16]}:{snapshot_hash}"
    execution_id=structured.get('query_execution_id')
    if not plan_hash or execution_id!=expected or structured.get('result_id')!='result:'+expected:
        receipt.update(status='OBSERVATION_MISMATCH',reason='QUERY_EXECUTION_ID_MISMATCH');return receipt
    total,returned,count_status=_counts(structured,result)
    source_status=_source_surfaces(structured,result,qec)
    if source_status!='VERIFIED_NATIVE_BINDING':total,returned,count_status=None,None,'SOURCE_BINDING_'+source_status
    receipt.update(status='COMPLETED',query_execution_id=execution_id,total_count=total,
                   returned_count=returned,result_count_status=count_status,
                   source_binding_status=source_status,
                   tool_ids=[b['tool_id'] for b in qec.get('tool_bindings',[]) if b.get('tool_id')],
                   query_template_id=plan.get('radius_template_id'))
    stages=[row for row in provenance.get('execution_stages',[]) if row.get('stage')=='spatial_select' and row.get('status')=='COMPLETED']
    if len(stages)==1:
        elapsed=stages[0].get('elapsed_ms')
        if isinstance(elapsed,(int,float)) and not isinstance(elapsed,bool) and math.isfinite(elapsed) and elapsed>=0:
            receipt.update(execution_time_ms=elapsed,execution_time_scope='spatial_select_only')
    return receipt

def attach_observed_search_execution(result):
    receipt=observed_search_execution(result)
    if receipt.get('observation_version'):
        result.setdefault('structured_result',{})['search_execution']=receipt
    return result
