"""Explicit baseline response renderer, not a post-hoc GOLD normalizer.

Only observed tool receipts / validator blockers are projected. Candidate prose
is retained separately and is never rewritten into a source quotation.
"""
import math
import re
from .tool_obligations import spatial_tool_obligation


def render(plan, execution, *, coverage, validated_qecs=(), query=None):
    result={'answer_text':plan.get('answer','') if isinstance(plan,dict) else '',
            'rendering':'DETERMINISTIC_RECEIPT_PROJECTION_V2','spatial_tasks':{},
            'tool_receipts':execution.get('receipts',[]),'candidate_prose_is_unverified':True,
            'projection_errors':[]}
    calls=plan.get('tool_calls',[]) if isinstance(plan,dict) else []
    receipts=execution.get('receipts',[])
    obligation=spatial_tool_obligation(query, plan)
    result['spatial_tool_obligation']=obligation
    if receipts and len(calls)!=len(receipts):
        result['projection_errors'].append({'reason':'CALL_RECEIPT_COUNT_MISMATCH'})
    documents=[];selected_tasks=[]
    for index,(call,receipt) in enumerate(zip(calls,receipts)):
        if not isinstance(call,dict) or not isinstance(receipt,dict):
            result['projection_errors'].append({'call_index':index,'reason':'INVALID_CALL_OR_RECEIPT_TYPE'})
            continue
        if call.get('tool_id')!=receipt.get('tool_id'):
            result['projection_errors'].append({'call_index':index,'reason':'CALL_RECEIPT_TOOL_MISMATCH'})
            continue
        if call.get('tool_id')=='catalogue.search' and receipt.get('status')=='TOOL_RETURNED':
            doc=receipt.get('result',{}).get('document_answer')
            if doc:documents.append(doc)
        if call.get('tool_id')=='features.lookup':
            args=call.get('arguments');payload=receipt.get('result') or {}
            if not isinstance(args,dict) or not isinstance(payload,dict):
                result['projection_errors'].append({'call_index':index,'reason':'INVALID_SELECTED_LOOKUP_RECEIPT'});continue
            task={'tool_id':'features.lookup','scope':'EXACT_ID_ATTRIBUTE_LOOKUP','spatial_predicate_execution':False,
                'requested_id':args.get('feature_id'),'requested_feature':args.get('feature'),
                'requested_attributes':args.get('attributes'),'status':'NOT_COMPLETED','semantic_correct':None}
            if receipt.get('status')!='TOOL_RETURNED':
                task['reason']=receipt.get('reason') or receipt.get('error_type');selected_tasks.append(task);continue
            rows=payload.get('rows')
            if (payload.get('spatial_predicate_execution') is not False or payload.get('execution_scope')!='EXACT_ID_ATTRIBUTE_LOOKUP'
                    or str(payload.get('requested_id'))!=str(args.get('feature_id'))
                    or payload.get('requested_feature')!=args.get('feature')
                    or payload.get('requested_attributes')!=args.get('attributes') or not isinstance(rows,list) or len(rows)>1):
                result['projection_errors'].append({'call_index':index,'reason':'SELECTED_LOOKUP_IDENTITY_MISMATCH'});continue
            task['source_snapshot_sha256']=payload.get('source_sha256');task['source_relation']=payload.get('source_relation')
            if not rows:
                task.update(status='NOT_FOUND',attributes=[],answer_text='Selected object is absent from the bound source; no attribute value inferred.')
            else:
                row=rows[0];values=row.get('requested_attributes') if isinstance(row,dict) else None
                if (not isinstance(row,dict) or str(row.get('source_id'))!=str(args.get('feature_id')) or row.get('label')!=args.get('feature')
                        or not isinstance(values,list) or [v.get('requested_attribute') for v in values if isinstance(v,dict)]!=args.get('attributes')):
                    result['projection_errors'].append({'call_index':index,'reason':'SELECTED_ATTRIBUTE_BINDING_MISMATCH'});continue
                complete=True;sentences=[]
                for value in values:
                    name=value['requested_attribute'];actual=value.get('actual_evidence') or {};fc=value.get('fc_evidence') or {}
                    matches=(str(actual.get('source_id'))==str(row['source_id']) and actual.get('dataset_id')==row.get('dataset_id')
                        and row.get('dataset_id') is not None and actual.get('dataset_version_id')==row.get('dataset_version_id')
                        and row.get('dataset_version_id') is not None and actual.get('relation')==payload.get('source_relation')
                        and bool(re.fullmatch(r'[0-9a-f]{64}',str(payload.get('source_sha256',''))))
                        and actual.get('attribute')==name and actual.get('source_snapshot_sha256')==payload.get('source_sha256')
                        and value.get('attribute_substituted') is False)
                    bound=(value.get('fc_binding_status')=='BOUND' and bool(value.get('fc_bindings'))
                        and bool(re.fullmatch(r'[0-9a-f]{64}',str(fc.get('source_sha256','')))) and bool(fc.get('source_path'))
                        and all(b.get('owner')==row['label'] and b.get('attribute')==name and b.get('owner_locator')
                            and b.get('attribute_locator') and b.get('attribute_definition') for b in value.get('fc_bindings',[])))
                    if not matches:result['projection_errors'].append({'call_index':index,'reason':'SELECTED_ACTUAL_PROVENANCE_MISMATCH'})
                    complete=complete and matches and bound and value.get('actual_status')=='PRESENT'
                    sentences.append(f"{name}: {value.get('actual_value')!s}" if value.get('actual_status')=='PRESENT' else f'{name}: absent in selected source object; no substitute attribute.')
                    sentences.append(f"FC binding: {value.get('fc_binding_status')}; "+' '.join(b.get('attribute_definition') or '' for b in value.get('fc_bindings',[])))
                task.update(status='OBSERVED_VALUE_AND_FC_LINK' if complete else 'PARTIAL_OR_UNAVAILABLE',attributes=values,
                    dataset_id=row.get('dataset_id'),dataset_version_id=row.get('dataset_version_id'),answer_text=' '.join(sentences))
            selected_tasks.append(task)
        if call.get('tool_id')!='spatial.query':continue
        args=call.get('arguments')
        if not isinstance(args,dict):
            result['projection_errors'].append({'call_index':index,'reason':'INVALID_ARGUMENTS_TYPE'})
            continue
        source=args.get('source')
        targets=args.get('feature_types',args.get('target_features'))
        invalid=[]
        if not isinstance(source,str):invalid.append('source')
        if not isinstance(targets,list) or any(not isinstance(x,str) for x in targets):invalid.append('feature_types')
        if invalid:
            # Preserve the original plan/receipt; never select an item from a
            # list, stringify an object, or fabricate a target for bad input.
            result['projection_errors'].append({'call_index':index,'reason':'INVALID_SPATIAL_ARGUMENT_TYPES','fields':invalid})
            continue
        scope=coverage.get(source,{})
        payload=receipt.get('result',{})
        rows=payload.get('rows',[]) if isinstance(payload,dict) else None
        if receipt.get('status')=='TOOL_RETURNED' and (not isinstance(rows,list) or any(
                not isinstance(r,dict) or not isinstance(r.get('source_id'),(str,int)) or isinstance(r.get('source_id'),bool)
                or (r.get('distance_m') is not None and (type(r['distance_m']) not in (int,float) or not math.isfinite(r['distance_m'])))
                for r in rows)):
            result['projection_errors'].append({'call_index':index,'reason':'INVALID_SPATIAL_RECEIPT_ROWS'})
            continue
        for target in targets:
            if receipt.get('status')=='TOOL_RETURNED':
                selected=[r for r in rows if source!='s101' or r.get('label')==target]
                ids=[str(r['source_id']) for r in selected]
                result['spatial_tasks'][target]={'status':'SUCCESS' if ids else 'SUCCESS_EMPTY',
                    'object_ids':ids,'count':len(ids),'source_snapshot_sha256':scope.get('source_sha256'),
                    'object_evidence':{str(r['source_id']):{'object_id':str(r['source_id']),
                        'source_snapshot_sha256':scope.get('source_sha256'),'geometry':r.get('geometry'),
                        'attributes':r.get('attributes'),'distance_m':r.get('distance_m')} for r in selected},
                    'query_evidence':{'source':source,'arguments':args,'postcondition':payload.get('postcondition')}}
            else:
                reason=receipt.get('reason') or receipt.get('error_type')
                result['spatial_tasks'][target]={'status':'DATA_OUT_OF_SCOPE' if reason=='DATA_OUT_OF_SCOPE' else 'BLOCKED_DATA',
                    'object_ids':None,'count':None,'reason':reason}
        if receipt.get('status')=='TOOL_RETURNED' or receipt.get('reason')=='DATA_OUT_OF_SCOPE':
            result['source_coverage']={'source_snapshot_sha256':scope.get('source_sha256'),
                'requested_extent_covered':receipt.get('status')=='TOOL_RETURNED',
                'explanation':scope.get('explanation') or 'Declared frozen research source scope only; real-world completeness not established.',
                'scope':scope}
    if documents:
        result['document_answers']=documents
        if len(documents)==1:result['document_answer']=documents[0]
    if selected_tasks:
        result['selected_instance_tasks']=selected_tasks
        result['selected_instance_answer']='\n'.join(t.get('answer_text') or t.get('reason') or 'Lookup not completed.' for t in selected_tasks)
        result['completion_scope']='OBSERVED_SELECTED_VALUE_AND_FC_RECEIPTS_NOT_FULL_QUERY_SEMANTIC_SUCCESS'
        result['semantic_success']=None
    blockers=[b for q in validated_qecs for b in q.get('blockers',[])]
    if blockers:
        result['validator_blockers']=blockers
        result['status']=next((q['readiness'] for q in validated_qecs if q.get('blockers')), 'BLOCKED_CONFIG')
        if any('geometry' in b.casefold() for b in blockers):
            result.update(blocker='MISSING_REFERENCE_GEOMETRY',clarification_request='Provide the required reference geometry.')
    elif isinstance(plan,dict) and plan.get('action')=='clarify':
        result.update(status='NEEDS_USER_INPUT',clarification_request=plan.get('answer'))
        if 'MISSING_REFERENCE_GEOMETRY' in plan.get('missing_inputs',[]):result['blocker']='MISSING_REFERENCE_GEOMETRY'
    else:
        result['status']='COMPLETED' if receipts and all(isinstance(r,dict) and r.get('status')=='TOOL_RETURNED' for r in receipts) else 'PARTIAL'
        if selected_tasks and any(t['status']!='OBSERVED_VALUE_AND_FC_LINK' for t in selected_tasks):result['status']='PARTIAL'
    if result['projection_errors']:
        result['status']='PARTIAL'
        result['error_code']='ANSWER_PROJECTION_INPUT_INVALID'
    if obligation['status']=='REQUESTED_SPATIAL_TOOL_MISSING':
        result['task_obligation_errors']=['REQUESTED_SPATIAL_TASK_NOT_EXECUTED']
        # Retain original candidate prose, actual receipts and any stronger
        # validator blocker. This is failure disclosure, never forced routing.
        if result['status']=='COMPLETED':
            result['status']='PARTIAL'
        result.setdefault('error_code','REQUESTED_SPATIAL_TASK_NOT_EXECUTED')
        result['completion_scope']='DOCUMENT_TOOL_RETURNED_WITHOUT_REQUESTED_SPATIAL_EXECUTION'
    # Counts/distances are explicit receipt aggregation, not model interpretation.
    if len(result['spatial_tasks'])>1 and all(t.get('object_ids') is not None for t in result['spatial_tasks'].values()):
        tasks=result['spatial_tasks']
        result['comparison']={'counts':{k:v['count'] for k,v in tasks.items()},'distance_ranges_m':{},
                              'feature_definition_evidence':{}}
        for target,task in tasks.items():
            values=[e['distance_m'] for e in task['object_evidence'].values() if e.get('distance_m') is not None]
            result['comparison']['distance_ranges_m'][target]={'minimum':min(values) if values else None,'maximum':max(values) if values else None}
            for doc in documents:
                if any(f.get('code')==target for f in doc.get('features',[])):
                    result['comparison']['feature_definition_evidence'][target]=doc.get('evidence')
    return result
