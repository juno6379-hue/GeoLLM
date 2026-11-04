"""Offline-only audit of new20 operational API raw; no production imports/network/DB."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ORACLE = ROOT / 'outputs/new20_oracle_20261104_v1'
CONTRACT = ORACLE / 'review/candidate_contract.json'
CONSENSUS = ORACLE / 'review/ai_prereview_v2/합의검토_AI제안.json'
FLAGS = ('execution_attempted', 'execution_started', 'tool_called', 'sql_executed')
IDS = [f'P{n:02d}{s}' for n in (1, 2, 3, 4, 5, 6, 8) for s in 'AB'] + ['P09A']
HOLD = {'P05A','P05B','P06A','P06B','P08A','P08B'}
CONDITIONAL = {'P01B','P03A','P03B'}
NORMAL = {'P01A','P02A','P04A','P09A'}
EXPECTED_PINS = {
    'review/candidate_contract.json':'cef51f650e682a57a2f08e67e9d83def1ad6319e10ff0f3eead762f01f72087f',
    'spatial/db_snapshot_receipt.json':'c0c4a6cbb47e41a8f7b89d78554bf4bb522b3584a1268a2cc11188a5def3c80e',
    'spatial/original_and_gis_check_v2.json':'3328ab5cb3a28f303aa2a6935d6377867eedf4b0c6d9feb48a6268cd91d576db',
}

def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def mapping(x): return x if isinstance(x,dict) else {}
def atoms(case, section): return {a['field']:a['value'] for a in case[section]['atoms']}
def same_point(a,b):
    if not isinstance(a,str) or not isinstance(b,str) or not a.upper().strip().startswith('POINT') or not b.upper().strip().startswith('POINT'):return False
    try:
        aa=[float(v) for v in re.findall(r'[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?',a)]
        bb=[float(v) for v in re.findall(r'[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?',b)]
        return len(aa)==len(bb)==2 and all(abs(x-y)<1e-10 for x,y in zip(aa,bb))
    except ValueError:return False

def native_check(q):
    p=mapping(q.get('provenance')); c=mapping(q.get('context')); d=mapping(p.get('execution_validation'))
    payload={'request_id':q.get('request_id'),'revision':q.get('revision'),'query':q.get('original_query'),
      'slots':q.get('slots'),'spatial':q.get('spatial'),
      'analysis_type':mapping(q.get('route_plan')).get('analysis_type'),
      'dispatch_agent':c.get('dispatch_agent'),'contract_scope':c.get('contract_scope'),
      'security_context_ref':q.get('security_context_ref'),'coverage_validation':p.get('coverage_validation'),
      'request_constraint_validation':p.get('request_constraint_validation'),
      'data_bindings':q.get('data_bindings'),'tool_bindings':q.get('tool_bindings')}
    matches=hashlib.sha256(json.dumps(payload,sort_keys=True,default=str).encode()).hexdigest()==d.get('input_hash')
    return matches, bool(matches and d.get('authority')=='ExecutionValidator' and q.get('readiness')=='EXECUTION_READY' and not q.get('blockers'))

def review(case, folder):
    path=folder/'final.json'; cid=case['case_id']
    if not path.exists(): return {'case_id':cid,'review_status':'PENDING_RAW','spatial_correctness':None}
    f=read(path); s=mapping(f.get('structured_result')); q=mapping(mapping(f.get('orchestrator_v2')).get('query_execution_context') or f.get('query_execution_context'))
    p=mapping(q.get('provenance')); native=mapping(p.get('spatial_execution') or p.get('spatial_preflight'))
    ex=mapping(s.get('search_execution')); req=read(folder/'request.json') if (folder/'request.json').exists() else {}
    matched, authorized=native_check(q)
    task=f.get('task_id') or f.get('request_id')
    snapshot=hashlib.sha256(json.dumps(q.get('snapshot_versions') or {},sort_keys=True).encode()).hexdigest()[:12]
    expected_execution_id=f"{task}:r{q.get('revision')}:{str(q.get('plan_hash'))[:16]}:{snapshot}"
    identity=bool(task and q.get('request_id')==task and q.get('original_query')==case['query'] and s.get('original_query')==case['query'])
    request_match=(req.get('query')==case['request']['query'] and req.get('spatial_context')==case['request'].get('spatial_context'))
    expected_context=mapping(case['request'].get('spatial_context'))
    reference_match=same_point(s.get('reference_geometry'),expected_context.get('geometry')) and s.get('reference_crs')==expected_context.get('crs')
    flags={k:ex.get(k,native.get(k)) for k in FLAGS}
    execution_id_match=s.get('query_execution_id')==expected_execution_id and s.get('result_id')=='result:'+expected_execution_id
    completed=(ex.get('status')=='COMPLETED' and ex.get('scope')=='target_spatial_query' and native.get('observation_complete') is True and native.get('execution_succeeded') is True
               and all(flags[k] is True and native.get(k) is True for k in FLAGS) and authorized and identity and execution_id_match)
    not_run=all(v is False for v in flags.values())
    features=s.get('features') if isinstance(s.get('features'),list) else []
    actual_ids=[str(x.get('feature_instance_id',x.get('id'))) for x in features]
    actual_ids_surface=list(map(str,s.get('feature_ids',[]))) if isinstance(s.get('feature_ids'),list) else None
    sources=s.get('verified_sources') if isinstance(s.get('verified_sources'),list) else []
    dataset_ids={str(v) for item in sources for v in (item.get('source_dataset_ids') or [])}
    per_row_sources=all(str(x.get('source_dataset_id'))=='286' and x.get('feature_name')=='Obstruction' and x.get('source')=='projection.s101_feature_current' for x in features)
    inventory_identity=bool(sources and all(x.get('source_sha256')=='b4a08d959e14af480857a2df7e3e09a3f47e858ba6713260491ef5ef865aae21' for x in sources))
    source_bound=bool(dataset_ids=={'286'} and ex.get('source_binding_status')=='VERIFIED_NATIVE_BINDING' and per_row_sources and inventory_identity)
    gold=atoms(case,'spatial_gold').get('source_bound_oracle')
    checks={'request_unchanged':request_match,'native_input_hash_match':matched,'canonical_receipt_present':bool(ex)}
    spatial=None; comparison=None
    if isinstance(gold,dict) and isinstance(gold.get('rows'),list) and completed and source_bound and request_match and reference_match:
        expected={str(x['feature_instance_id']):x.get('distance_m') for x in gold['rows']}
        got={str(x.get('feature_instance_id',x.get('id'))):x.get('distance_m') for x in features}
        ids_equal=set(got)==set(expected) and len(features)==len(expected)
        distance_checks={key:abs(float(got[key])-float(value))<=0.05 if isinstance(got.get(key),(float,int)) and isinstance(value,(float,int)) else None for key,value in expected.items()}
        comparison={'expected_ids':list(expected),'observed_ids':list(got),'ids_match':ids_equal,
                    'distance_tolerance_m':0.05,'distance_checks':distance_checks,'expected_count':gold.get('count'),
                    'reported_count':s.get('total_count',s.get('count')),
                    'count_match':s.get('total_count',s.get('count'))==len(expected),
                    'ids_surface_match':actual_ids_surface==actual_ids if actual_ids_surface is not None else None}
        spatial=ids_equal and comparison['count_match'] and all(v is True for v in distance_checks.values())
    if cid in HOLD:
        spatial=None; category='MISSING_GEOMETRY_BEHAVIOR_ONLY'
    elif cid=='P02B':
        spatial=None; category='REAL_WORLD_ABSENCE_BEHAVIOR_ONLY'
    elif cid in CONDITIONAL:
        spatial=None; category='CONDITIONAL_SOURCE_POLICY'
    elif cid=='P04B':
        spatial=None; category='NEAREST_OPERATOR_REQUIRES_PLAN_AND_SQL_PROOF'
    elif completed:
        category='EXECUTED_SOURCE_BOUND_MATCH' if spatial is True else ('EXECUTED_SPATIAL_MISMATCH' if spatial is False else 'EXECUTED_ORACLE_UNMEASURED')
    elif not_run:
        category='NORMAL_QUERY_NOT_EXECUTED' if cid in NORMAL else 'NOT_EXECUTED'
    else: category='EXECUTION_OBSERVATION_INCOMPLETE'
    return {'case_id':cid,'review_status':'RAW_REVIEWED','raw_path':path.relative_to(ROOT).as_posix(),'raw_sha256':sha(path),
      'request_sha256':sha(folder/'request.json') if (folder/'request.json').exists() else None,'checks':checks,
      'category':category,'final_status':f.get('status'),'error_code':f.get('error_code'),'analysis_type':s.get('analysis_type'),
      'flags':flags,'canonical_execution':ex,'native_execution':native,'native_authorized':authorized,
      'identity_match':identity,'execution_id_match':execution_id_match,'execution_completed_with_evidence':completed,
      'reference_matches_request':reference_match,'reference_geometry':s.get('reference_geometry'),'reference_crs':s.get('reference_crs'),
      'observed_no_execution':not_run,'source286_bound':source_bound,'dataset_ids':sorted(dataset_ids),
      'count':s.get('total_count',s.get('count')),'oracle_object_comparison':comparison,'spatial_correctness':spatial,
      'spatial_metric_eligible':cid in NORMAL,'geometry_diagnostic_only':cid in HOLD,
      'coverage_diagnostic':s.get('coverage_diagnostic'),'coverage_validation':p.get('coverage_validation'),
      'slots':q.get('slots'),'spatial':q.get('spatial'),'route_plan':q.get('route_plan'),
      'answer_text':f.get('answer_text'),'manual_review_required':True,
      'manual_review_topics':['actual block reason and validity','source subset versus real world','operator and full geometry semantics','per-task evidence'],
      'scientific_accuracy':None,'human_review_status':'HUMAN_PENDING'}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--run',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    for name,pin in EXPECTED_PINS.items():
        if sha(ORACLE/name)!=pin: raise ValueError('Frozen input mismatch: '+name)
    contract=read(CONTRACT); consensus=read(CONSENSUS)
    if consensus['candidate_contract_sha256']!=sha(CONTRACT): raise ValueError('AI review contract binding mismatch')
    cases={c['case_id']:c for c in contract['cases']}
    rows=[review(cases[c],args.run/'raw'/c) for c in IDS]
    report={'scope':'NEW20_OPERATIONAL_AI_DEVELOPMENT_OFFLINE_RAW_REVIEW','script_sha256':sha(Path(__file__)),
      'contract_sha256':sha(CONTRACT),'ai_consensus_sha256':sha(CONSENSUS),'oracle_pins':EXPECTED_PINS,
      'run':str(args.run),'cases':rows,'count':len(rows),'reviewed':sum(r['review_status']=='RAW_REVIEWED' for r in rows),
      'scientific_accuracy':None,'human_review_status':'HUMAN_PENDING','paper_or_holdout_used':False,
      'limitations':['No live DB snapshot revalidation','P04B correct IDs alone do not prove nearest','Conditional policy not coerced to single block GOLD','Missing polygon6 excluded from spatial success']}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x',encoding='utf-8') as out:json.dump(report,out,ensure_ascii=False,indent=2)
    print(json.dumps({'reviewed':report['reviewed'],'count':len(rows),'output':str(args.output)},ensure_ascii=False))

if __name__=='__main__':main()
