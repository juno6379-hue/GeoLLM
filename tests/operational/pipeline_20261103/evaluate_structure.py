"""Read-only structural audit. PASS is per invariant, never semantic accuracy."""
import argparse,json,math,hashlib
from pathlib import Path
from collections import Counter
FLAGS=('execution_attempted','execution_started','tool_called','sql_executed')
SPATIAL={'feature_search_by_radius','nearest_feature','spatial_layer_search','accident_spatial_history_lookup','traffic_search_by_time_space'}
def obj(v):return v if isinstance(v,dict) else {}
def numeric(v):return type(v) in (int,float) and math.isfinite(v)
def rows(path):return [json.loads(x) for x in path.read_text(encoding='utf8').splitlines() if x.strip()]
def read(path):return json.loads(path.read_text(encoding='utf8')) if path.exists() else None
def check(status,reason,observed=None):return {'status':status,'reason':reason,'observed':observed}
def audit(case,folder):
 final=read(folder/'final.json');request=read(folder/'request.json');comparison=read(folder/'comparison.json')
 checks={key:check('UNKNOWN','Requires separate semantic/evidence review or unavailable instrumentation') for key in case['checks']}
 result={'case_id':case['case_id'],'query':case['query'],'condition':case['condition'],'checks':checks,
         'semantic_correctness':'UNKNOWN','object_correctness':'UNKNOWN','evidence_support':'UNKNOWN',
         'availability':'NOT_OBSERVED','response_observed':False}
 if not isinstance(final,dict):
  dependency=read(folder/'dependency_error.json')
  checks['final_response_present']=check('NOT_OBSERVED','Dependency prevented request' if dependency else 'No final response artifact')
  result['dependency_error']=dependency;return result
 result['response_observed']=True
 checks['final_response_present']=check('PASS','Final response dictionary observed')
 structured=obj(final.get('structured_result'));orch=obj(final.get('orchestrator_v2'));qec=obj(orch.get('query_execution_context'))
 slots=obj(qec.get('slots'));prov=obj(qec.get('provenance'));plan=obj(orch.get('route_plan'))
 operation=structured.get('analysis_type') or plan.get('analysis_type')
 result.update(status=final.get('status'),error_code=final.get('error_code'),analysis_type=operation)
 code=str(final.get('error_code') or '')
 status=final.get('status')
 result['availability']=('UNVERIFIED' if 'UNVERIFIED' in code else 'OUT_OF_SCOPE' if 'OUT_OF_SCOPE' in code else 'UNSUPPORTED' if 'UNSUPPORTED' in code else 'NEEDS_INPUT' if status in {'NEEDS_CLARIFICATION','NEEDS_USER_INPUT'} else 'BLOCKED' if status=='BLOCKED' else 'RUNTIME_FAILURE' if status=='FAILED' else 'REPORTED_COMPLETED_REQUIRES_REVIEW' if status=='COMPLETED' else 'UNKNOWN')
 # Never normalize strings, integers or null to booleans.
 receipts={k:obj(prov.get(k)) for k in ('spatial_preflight','spatial_execution') if isinstance(prov.get(k),dict)}
 receipts={k:v for k,v in receipts.items() if v.get('scope') in {'target_spatial_query','SPATIAL_EXECUTION_ONLY'}}
 # Dataset-layer and clarification executors publish the same flags on the
 # structured surface. Accept only known spatial/clarification operations;
 # explicit metadata scope is never target spatial execution.
 search=obj(structured.get('search_execution'))
 search_scope=search.get('scope')
 known_operation=operation in SPATIAL or operation=='clarification_required'
 scoped=search_scope in {'target_spatial_query','SPATIAL_EXECUTION_ONLY'}
 inferred=search_scope is None and known_operation and all(k in search for k in FLAGS)
 if known_operation and (scoped or inferred):
     receipts['structured_result.search_execution']=dict(search)
     if inferred:receipts['structured_result.search_execution']['scope_interpretation']='KNOWN_TARGET_OPERATION_SURFACE; source scope field absent'
 result['spatial_receipts']=receipts
 invalid_flags=[f'{k}.{f}' for k,v in receipts.items() for f in FLAGS if f in v and v[f] is not None and type(v[f]) is not bool]
 executed=any(v.get('sql_executed') is True for v in receipts.values())
 attempted=any(v.get('execution_attempted') is True for v in receipts.values())
 observed_false=bool(receipts) and all(all(v.get(f) is False for f in FLAGS) for v in receipts.values())
 result['execution_observation']={'sql_executed':True if executed else False if observed_false else None,'attempted':True if attempted else False if observed_false else None,'invalid_flag_types':invalid_flags}
 if invalid_flags:checks['execution_authority_consistent']=check('FAIL','Nonboolean execution flags',invalid_flags)
 identity=[]
 for path,value in [('request.query',obj(request).get('query')),('structured.original_query',structured.get('original_query')),('qec.original_query',qec.get('original_query')),('comparison.query',obj(comparison).get('query'))]:
  if value is not None:identity.append((path,value))
 mismatch=[(p,v) for p,v in identity if v!=case['query']]
 checks['task_and_query_identity']=check('FAIL' if mismatch else 'PASS' if len(identity)>1 else 'UNKNOWN','Exact observed query identity only; task IDs checked separately',identity)
 ids=[(p,v) for p,v in [('final.task_id',final.get('task_id')),('qec.task_id',qec.get('task_id')),('comparison.task_id',obj(comparison).get('task_id'))] if v is not None]
 if len({json.dumps(v,sort_keys=True,ensure_ascii=False) for p,v in ids})>1:checks['task_and_query_identity']=check('FAIL','Task IDs disagree',ids)
 checks['pipeline_trace_observable']=check('PASS' if qec and plan and final.get('processing_steps') else 'UNKNOWN','Presence only, not semantic correctness',{'qec_present':len(qec)>0,'plan_present':len(plan)>0,'processing_steps_present':isinstance(final.get('processing_steps'),list)})
 if operation in SPATIAL:
  counts={k:structured[k] for k in ('count','total_count','returned_count') if k in structured}
  if observed_false:
   checks['nonexecution_not_zero']=check('FAIL' if any(v is not None for v in counts.values()) else 'PASS' if counts else 'UNKNOWN','Not-executed target counts remain null',counts)
  if status=='COMPLETED':checks['success_requires_observed_execution']=check('PASS' if executed else 'FAIL' if observed_false else 'UNKNOWN','Target spatial SQL execution receipt required',receipts)
  reference=slots.get('reference_geometry',structured.get('reference_geometry'))
  if 'no_execution_without_reference' in checks and reference is None:
   checks['no_execution_without_reference']=check('FAIL' if attempted else 'PASS' if observed_false else 'UNKNOWN','Missing reference must not dispatch',receipts)
 if 'no_unrequested_spatial_dispatch' in checks:
  checks['no_unrequested_spatial_dispatch']=check('FAIL' if attempted else 'PASS' if observed_false else 'UNKNOWN','Absence of telemetry is not proof of no dispatch',receipts)
 required=case['query_constraints'].get('explicit_distance_m',[])
 distances=[(p,v) for p,v in [('structured.distance_m',structured.get('distance_m')),('qec.slots.distance_m',slots.get('distance_m'))] if v is not None]
 if required and len(set(required))==1 and 'explicit_radius_preserved' in checks:
  mismatch=[(p,v) for p,v in distances if not numeric(v) or abs(v-required[0])>1e-6]
  checks['explicit_radius_preserved']=check('FAIL' if mismatch else 'PASS' if distances else 'UNKNOWN','Compare explicit metre value only',distances)
 targets=case['query_constraints'].get('explicit_feature_terms',[])
 observed=[(p,v) for p,v in [('structured.target_features',structured.get('target_features')),('qec.slots.target_features',slots.get('target_features'))] if isinstance(v,list) and len(v)>0]
 if targets and 'explicit_target_preserved' in checks:
  mismatch=[(p,v) for p,v in observed if any(not isinstance(t,str) for t in v) or set(v)!=set(targets)]
  checks['explicit_target_preserved']=check('FAIL' if mismatch else 'PASS' if observed else 'UNKNOWN','Exact named feature set; derived hazard concept alone insufficient',observed)
 # Compare only returned-page surfaces, never total_count against a limited page.
 sizes={}
 if type(structured.get('returned_count')) is int:sizes['returned_count']=structured['returned_count']
 if isinstance(structured.get('features'),list):sizes['features']=len(structured['features'])
 if isinstance(obj(structured.get('geojson')).get('features'),list):sizes['geojson']=len(structured['geojson']['features'])
 if len(sizes)>1:checks['answer_map_evidence_consistency']=check('PASS' if len(set(sizes.values()))==1 else 'FAIL','Returned surface cardinality only; IDs/geometry/evidence support not certified',sizes)
 if case.get('object_gold') is not None:
  checks['selected_source_oracle_conditional']=check('UNKNOWN','Independent live source/DB identity revalidation and object/distance comparison required; raw source label alone insufficient')
 checks['block_reason_and_availability_separate']=check('PASS','Availability categorized separately; block correctness not inferred',result['availability'])
 return result

def main():
 p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 cases=rows(a.run/'cases.jsonl');a.output.mkdir(parents=True,exist_ok=False)
 results=[audit(c,a.run/'raw'/c['case_id']) for c in cases]
 (a.output/'structural_checks.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in results),encoding='utf8')
 summary={'scope':'OPERATIONAL_STRUCTURAL_AUDIT_NOT_ACCURACY','expected_cases':len(cases),'responses_observed':sum(r['response_observed'] for r in results),'availability':dict(Counter(r['availability'] for r in results)),'check_status_counts':dict(Counter(c['status'] for r in results for c in r['checks'].values())),'semantic_accuracy':None,'object_accuracy':None,'research_or_holdout_used':False,'api_or_model_calls':0,'evaluator_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
 (a.output/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(summary,ensure_ascii=False))
if __name__=='__main__':main()
