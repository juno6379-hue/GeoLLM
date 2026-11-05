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
    sources=structured.get('source_layers') or [_mapping(structured.get('source_layer'))]
    matches=[b for b in bindings if any(b['relation']==source.get('physical_table') and b['dataset_id']==source.get('layer_id') for source in sources)]
    if any(not any(b['relation']==source.get('physical_table') and b['dataset_id']==source.get('layer_id') for b in matches) for source in sources):return 'MISMATCH'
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
        if not ids:
            from services.orchestrator.gazetteer_corpus import SOURCE_ASSET, SOURCE_SHA256
            csv=[c for c in candidates if c.get('status')=='VERIFIED' and c.get('dataset_id')=='marine_gazetteer'
                 and c.get('relation')=='serving.marine_gazetteer_current'
                 and c.get('source_asset')==SOURCE_ASSET and c.get('source_sha256')==SOURCE_SHA256
                 and c.get('verification')=='full_csv_membership_attributes_provenance_postgis_geometry']
            proof=_mapping(row.get('provenance'))
            expected_id=hashlib.sha256(f"marine_gazetteer_mof|{row.get('공간정보일련번호')}|{row.get('지명명')}".encode()).hexdigest()[:24]
            if (not csv or row.get('layer_id')!='marine_gazetteer_mof' or row.get('source_id')!=expected_id
                    or proof.get('source_asset')!=SOURCE_ASSET or proof.get('source_sha256')!=SOURCE_SHA256
                    or proof.get('native_srid')!=5179 or proof.get('encoding')!='cp949'
                    or row.get('query_execution_id')!=structured.get('query_execution_id')
                    or row.get('result_id')!=structured.get('result_id')):return 'UNVERIFIED'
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


def _sequence_observation(result, structured):
    """Read signed child receipts; never turn one child approval into whole readiness."""
    from services.orchestrator.execution_validator import is_execution_authorized
    from shared.schemas.agent import QueryExecutionContext
    task=result.get('task_id') or result.get('request_id')
    query=structured.get('original_query')
    children=structured.get('subtasks')
    contract=_mapping(structured.get('task_contract'))
    receipt={'observation_version':'target-sql-display/sequence-v1', 'scope':'target_spatial_query',
        'operation':'spatial_task_sequence', 'execution_readiness_scope':'PER_SUBTASK',
        'origin':'structured_result.subtasks.qec.provenance.spatial_execution',
        'request_id':task, 'query_execution_id':None, 'query_execution_ids':[], 'tool_ids':[],
        'status':'UNRECORDED', 'total_count':None, 'returned_count':None,
        'result_count_status':'UNVERIFIED', 'identity_verified':False,
        'execution_time_ms':None, 'execution_time_scope':None, **dict.fromkeys(FLAGS,None)}
    def mismatch(reason):
        receipt.update(status='OBSERVATION_MISMATCH',reason=reason,total_count=None,returned_count=None,
                       result_count_status='UNVERIFIED')
        return receipt
    if (not task or result.get('request_id') not in (None,task) or not isinstance(query,str) or not query
            or not isinstance(children,list)):
        return mismatch('SEQUENCE_REQUEST_IDENTITY_MISMATCH')
    features=_mapping(result.get('features')).get('features')
    if not isinstance(features,list):return mismatch('SEQUENCE_FEATURE_SURFACE_MISSING')
    if any(not isinstance(f,dict) or f.get('type')!='Feature' or not isinstance(f.get('properties'),dict) for f in features):
        return mismatch('SEQUENCE_FEATURE_SURFACE_MISMATCH')
    receipts=[]; owned=[]; seen_targets=set(); execution_ids=set(); total=0; tools=set()
    for child in children:
        if not isinstance(child,dict) or not child.get('target') or child['target'] in seen_targets:
            return mismatch('SEQUENCE_SUBTASK_IDENTITY_MISMATCH')
        seen_targets.add(child['target'])
        qec=_mapping(child.get('qec')); native=_mapping(_mapping(qec.get('provenance')).get('spatial_execution'))
        if qec and (qec.get('request_id')!=task or qec.get('original_query')!=query or qec.get('task_id') not in (None,task)):
            return mismatch('SEQUENCE_CHILD_REQUEST_MISMATCH')
        flags={key:child.get(key) for key in FLAGS}
        if any(value is not None and type(value) is not bool for value in flags.values()):
            return mismatch('SEQUENCE_FLAG_TYPE_MISMATCH')
        if child.get('status')=='BLOCKED' and all(value is False for value in flags.values()):
            if child.get('count') is not None or child.get('returned_count') is not None or child.get('object_ids'):
                return mismatch('SEQUENCE_BLOCKED_COUNT_MISMATCH')
            if native and any(native.get(key) not in (None,False) for key in FLAGS):
                return mismatch('SEQUENCE_BLOCKED_NATIVE_MISMATCH')
            receipts.append(flags);continue
        try: authorized=is_execution_authorized(QueryExecutionContext.model_validate(qec))
        except (ValueError,TypeError): authorized=False
        if (not authorized or not native or native.get('scope') not in {'SPATIAL_EXECUTION_ONLY','target_spatial_query'}
                or any(native.get(key) is not flags[key] for key in FLAGS)):
            return mismatch('SEQUENCE_NATIVE_AUTHORIZATION_OR_FLAGS_MISMATCH')
        operation=_mapping(qec.get('route_plan')).get('analysis_type')
        if operation not in SPATIAL_OPERATIONS|{'nearest_feature','nearest_feature_search'}:
            return mismatch('SEQUENCE_CHILD_OPERATION_MISMATCH')
        expected_operation=('nearest_feature' if contract.get('operator')=='nearest' else
                            'feature_search_by_radius' if contract.get('operator')=='dwithin' else 'feature_search_by_area')
        slots=_mapping(qec.get('slots'))
        target_match=(set(slots.get('target_features') or [])=={child['target']} or
                      child['target']=='Lighthouse' and set(slots.get('target_layers') or [])=={'navigation_aid_busan'}
                      and not slots.get('target_features'))
        if operation!=expected_operation or not target_match:
            return mismatch('SEQUENCE_CHILD_TARGET_OR_OPERATOR_MISMATCH')
        execution_id=native.get('query_execution_id'); plan_hash=qec.get('plan_hash')
        expected=f"{task}:r{qec.get('revision')}:{str(plan_hash)[:16]}"
        if (not plan_hash or execution_id!=expected or child.get('query_execution_id')!=execution_id
                or execution_id in execution_ids):
            return mismatch('SEQUENCE_EXECUTION_ID_MISMATCH')
        execution_ids.add(execution_id)
        source=native.get('source_ref')
        bindings=[b for b in qec.get('data_bindings',[]) if b.get('dataset_id')==child.get('source') and b.get('relation')==source]
        approved=[s for s in _mapping(_mapping(qec.get('provenance')).get('coverage_validation')).get('sources',[])
                  if s.get('dataset_id')==child.get('source') and s.get('relation')==source]
        if child.get('source_ref')!=source or not bindings or not approved:
            return mismatch('SEQUENCE_SOURCE_BINDING_MISMATCH')
        selected=[f for f in features if f['properties'].get('query_execution_id')==execution_id]
        if child.get('status')=='FAILED':
            if native.get('execution_succeeded') is not False or selected or any(native.get(k) is not None for k in ('matched_count','returned_count','object_ids')):
                return mismatch('SEQUENCE_FAILED_RECEIPT_MISMATCH')
        elif child.get('status')=='COMPLETED':
            ids=native.get('object_ids'); matched=native.get('matched_count'); returned=native.get('returned_count')
            if (native.get('observation_complete') is not True or native.get('execution_succeeded') is not True
                    or child.get('execution_succeeded') is not True or not all(value is True for value in flags.values())
                    or not _count(matched) or not _count(returned) or returned>matched
                    or not isinstance(ids,list) or len(ids)!=len(set(map(str,ids))) or len(ids)!=returned
                    or child.get('count')!=matched or child.get('matched_count')!=matched
                    or child.get('returned_count')!=returned or child.get('object_ids')!=ids
                    or len(selected)!=returned or {str(f.get('id')) for f in selected}!=set(map(str,ids))):
                return mismatch('SEQUENCE_RESULT_COUNT_OR_ID_MISMATCH')
            for feature in selected:
                props=feature['properties']
                if (str(props.get('feature_instance_id'))!=str(feature.get('id'))
                        or props.get('feature_name')!=child['target'] or props.get('source')!=source
                        or props.get('dataset_id')!=child.get('source') or props.get('result_id')!='result:'+execution_id):
                    return mismatch('SEQUENCE_FEATURE_IDENTITY_MISMATCH')
                allowed_dataset_ids={str(v) for row in approved for v in row.get('source_dataset_ids') or []}
                allowed_source_ids={str(v) for row in approved for v in row.get('target_source_ids') or []}
                if (allowed_dataset_ids and str(props.get('source_dataset_id')) not in allowed_dataset_ids
                        or allowed_source_ids and str(feature.get('id')) not in allowed_source_ids
                        or not (allowed_dataset_ids or allowed_source_ids)):
                    return mismatch('SEQUENCE_FEATURE_SOURCE_MEMBERSHIP_MISMATCH')
            total+=matched;owned.extend(selected)
        else:return mismatch('SEQUENCE_CHILD_STATUS_MISMATCH')
        tools.update(b['tool_id'] for b in qec.get('tool_bindings',[]) if b.get('tool_id'))
        receipts.append(flags)
    if len(owned)!=len(features):return mismatch('SEQUENCE_UNOWNED_FEATURES')
    expected_targets=set(_mapping(structured.get('task_contract')).get('target_features') or [])
    # Preflight can stop before any child exists. Nonempty child sets must cover every task.
    if children and seen_targets!=expected_targets:return mismatch('SEQUENCE_TARGET_UNION_MISMATCH')
    for surface in (structured.get('geojson'),):
        if surface is not None and surface!=result.get('features'):return mismatch('SEQUENCE_GEOJSON_SURFACE_MISMATCH')
    if structured.get('features') is not None and structured['features']!=[f['properties'] for f in features]:
        return mismatch('SEQUENCE_PROPERTY_SURFACE_MISMATCH')
    aggregate={key:True if any(row[key] is True for row in receipts) else
               None if any(row[key] is None for row in receipts) else False for key in FLAGS}
    for existing in (structured.get('search_execution'),result.get('search_execution')):
        if isinstance(existing,dict) and any(existing.get(key) is not aggregate[key] for key in FLAGS):
            return mismatch('SEQUENCE_AGGREGATE_FLAGS_MISMATCH')
    attempted=aggregate['execution_attempted'] is True
    if structured.get('returned_count')!=(len(features) if attempted else None):
        return mismatch('SEQUENCE_AGGREGATE_COUNT_MISMATCH')
    completed=bool(children) and all(c.get('status')=='COMPLETED' for c in children)
    complete_output=completed and not any(c.get('truncated') for c in children)
    if structured.get('count')!=(len(features) if complete_output else None):
        return mismatch('SEQUENCE_ACCEPTED_COUNT_MISMATCH')
    status='COMPLETED' if completed else 'FAILED' if any(c.get('status')=='FAILED' for c in children) else 'PARTIAL' if attempted else 'NOT_RUN'
    receipt.update(aggregate, status=status,identity_verified=True,query_execution_ids=sorted(execution_ids),
        tool_ids=sorted(tools),total_count=total if completed else None,
        returned_count=len(features) if attempted else None,
        result_count_status='VERIFIED_SUBTASK_RESULT_SURFACES' if attempted else 'NOT_APPLICABLE',
        source_binding_status='VERIFIED_NATIVE_BINDING' if attempted else 'NOT_APPLICABLE')
    return receipt

def observed_search_execution(result):
    """Return a canonical observation for native radius/area paths; preserve other scopes.

    Counts, readiness and final COMPLETED alone are never evidence of execution.
    This reads already recorded observations only; no SQL/model/network calls.
    """
    from services.orchestrator.execution_validator import is_execution_authorized
    from shared.schemas.agent import QueryExecutionContext
    structured=_mapping(result.get('structured_result'));orch=_mapping(result.get('orchestrator_v2'))
    if structured.get('analysis_type')=='spatial_task_sequence':return _sequence_observation(result,structured)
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
    if 'spatial_select_calls' in provenance:
        calls=provenance['spatial_select_calls'];sources=structured.get('source_layers') or []
        if (not isinstance(calls,list) or not calls or len(calls)!=native.get('statement_count')
                or len(calls)!=len(sources)
                or {(c.get('dataset_id'),c.get('relation')) for c in calls}!={(s.get('layer_id'),s.get('physical_table')) for s in sources}
                or any(c.get('scope')!='SPATIAL_EXECUTION_ONLY' or c.get('execution_succeeded') is not True
                       or c.get('observation_complete') is not True or not all(c.get(k) is True for k in FLAGS)
                       or not _count(c.get('matched_count')) or not _count(c.get('returned_count'))
                       or c['returned_count']>c['matched_count'] for c in calls)
                or sum(c['matched_count'] for c in calls)!=native.get('matched_count')
                or native.get('matched_count')!=structured.get('total_count')):
            receipt.update(status='OBSERVATION_MISMATCH',reason='SPATIAL_BATCH_RECEIPT_MISMATCH');return receipt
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
        if receipt.get('operation')=='spatial_task_sequence':result['search_execution']=dict(receipt)
    return result
