"""Post-run New20 machine measurements; no generation, DB or old GOLD access."""
import argparse
import hashlib
import json
import math
from pathlib import Path

from .report_eight import verify_raw
from .report_rq5 import summarize as summarize_costs
from .study_identity import study_cases
from ..evaluation.v2_observations import normalize, normalized_trace
from ..evaluation.execution_reliability_v1 import summarize_execution
from ..evaluation.rq3_contract import paired_ci
from ..reliability.research_release_gate import report_gate

ROOT=Path(__file__).resolve().parents[3]
METHODS=('B0','B1','B2','B3','B4','P0','H','P1')
VERSION='new20_machine_report.v1'
DISTANCE_TOLERANCE_M=0.05
FLAGS=('execution_attempted','execution_started','tool_called','sql_executed')


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def identity(value):return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def jsonl(path):return [json.loads(s) for s in Path(path).read_text(encoding='utf-8').splitlines() if s.strip()]
def atoms(contract,section):return {a['field']:a for a in contract.get(section,{}).get('atoms',[])}
def finite(value):return type(value) in (int,float) and math.isfinite(value)
def all_known(values):
    if any(v is False for v in values):return False
    return True if values and all(v is True for v in values) else None


def output_surfaces(row):
    final=(row.get('final_state') or {}).get('final_dict') or {}
    structured=final.get('structured_result') or {}
    return final if isinstance(final,dict) else {},structured if isinstance(structured,dict) else {}


def spatial_output(row):
    """Extract emitted IDs and distances; do not parse prose or insert GOLD IDs."""
    emitted=row.get('emitted_answer') or {}
    tasks=emitted.get('spatial_tasks') if isinstance(emitted,dict) else None
    if isinstance(tasks,dict) and tasks:
        entries=[];operator=[];sources=[];arguments=[];complete=True
        for target,task in tasks.items():
            if not isinstance(task,dict) or not isinstance(task.get('object_ids'),list):return None
            evidence=task.get('object_evidence') or {}
            for key in task['object_ids']:
                ev=evidence.get(str(key),{})
                entries.append({'id':str(key),'distance_m':ev.get('distance_m'),'feature':target})
            args=(task.get('query_evidence') or {}).get('arguments') or {}
            arguments.append(args)
            operator.append(args.get('relation'));sources.append(task.get('source_snapshot_sha256'))
            complete=complete and task.get('count')==len(task['object_ids']) and task.get('status') in {'SUCCESS','SUCCESS_EMPTY'}
        return {'rows':entries,'complete':complete,'operators':operator,'source_hashes':sources,
                'source_kind':'emitted_answer.spatial_tasks','source_ids':None,'arguments':arguments}
    _,s=output_surfaces(row);search=s.get('search_execution') or {}
    if (search.get('scope')!='target_spatial_query' or search.get('identity_verified') is not True
            or search.get('status')!='COMPLETED' or search.get('source_binding_status')!='VERIFIED_NATIVE_BINDING'
            or not isinstance(s.get('features'),list)):
        return None
    rows=[]
    for f in s['features']:
        if not isinstance(f,dict) or f.get('feature_instance_id') is None:return None
        rows.append({'id':str(f['feature_instance_id']),'distance_m':f.get('distance_m'),
                     'feature':f.get('feature_name') or f.get('feature_type'),'source_dataset_id':f.get('source_dataset_id')})
    complete=(s.get('truncated') is False and s.get('total_count')==s.get('returned_count')==len(rows)
              and search.get('returned_count')==len(rows))
    return {'rows':rows,'complete':complete,'operators':['dwithin'] if search.get('operation')=='feature_search_by_radius' else [],
            'source_ids':[v for x in s.get('verified_sources',[]) for v in (x.get('source_dataset_ids') or [])],
            'source_kind':'native_identity_verified_result_surfaces',
            'arguments':[{'reference_geometry':s.get('reference_geometry'),'crs':s.get('reference_crs'),
                          'radius_m':s.get('distance_m')} ]}


def nearest_proof(row,expected_count):
    """Require actual frozen runtime receipt + spatial SQL event, not plan alone."""
    execution=row.get('execution') or {};receipts=execution.get('receipts') or []
    spatial=[r for r in receipts if r.get('tool_id')=='spatial.query' and r.get('status')=='TOOL_RETURNED']
    if not spatial:
        _,s=output_surfaces(row)
        if (s.get('search_execution') or {}).get('operation')=='feature_search_by_radius':return False
        return None
    if len(spatial)!=1:return False
    result=spatial[0].get('result') or {}
    if result.get('relation')!='nearest':return False
    events=row.get('all_sql_events') or (row.get('costs') or {}).get('all_sql_events') or []
    successful=any(e.get('scope')=='spatial' and e.get('sql_executed') is True and e.get('succeeded') is True for e in events)
    if not successful:return None
    if result.get('k')!=expected_count or result.get('radius_m') is not None:return False
    scope=result.get('source_scope') or {}
    if (result.get('source_dataset_ids')!=[286] or scope.get('scope_type')!='FINITE_SOURCE_RECORDS'
            or scope.get('source_dataset_ids')!=[286]):return False
    return True


def spatial_checks(row,contract):
    eligibility=contract['measurement_eligibility']['rq3']
    if eligibility['eligible'] is not True:return {'applicable':eligibility['eligible'],'correct':None,'checks':{}}
    oracle=atoms(contract,'spatial_gold')['source_bound_oracle']['value']
    observed=spatial_output(row)
    if observed is None:return {'applicable':True,'correct':None,'checks':{},'reason':'NO_STRUCTURED_SPATIAL_OUTPUT; prose requires separate prediction review'}
    expected={str(v['feature_instance_id']):v['distance_m'] for v in oracle['rows']}
    actual=observed['rows'];ids=[v['id'] for v in actual]
    checks={'object_set':set(ids)==set(expected),'no_duplicate_ids':len(ids)==len(set(ids)),
            'complete_result':observed['complete'],'target_feature':all(r['feature']=='Obstruction' for r in actual)}
    # A coincidentally equal object set cannot substitute a different request.
    from shapely import wkt
    from shapely.errors import ShapelyError
    reference=contract['request'].get('spatial_context') or {}
    args=observed['arguments'];reference_checks=[]
    for argument in args:
        try:
            reference_checks.append(wkt.loads(argument['reference_geometry']).equals(wkt.loads(reference['geometry']))
                if argument.get('reference_geometry') else None)
        except (ValueError,TypeError,KeyError,ShapelyError):reference_checks.append(False)
    checks['reference_geometry']=all_known(reference_checks)
    checks['crs']=all_known([a.get('crs')==reference.get('crs') if a.get('crs') is not None else None for a in args])
    expected_radius=next((a['accepted_values'][0] for a in contract.get('semantic_gold_atoms',[]) if a['kind']=='distance_m'),None)
    if expected_radius is not None:
        checks['requested_radius']=all_known([a.get('radius_m')==expected_radius if a.get('radius_m') is not None else None for a in args])
    checks['distances_m']=(False if set(ids)!=set(expected) else
        all(abs(float(r['distance_m'])-expected[r['id']])<=DISTANCE_TOLERANCE_M for r in actual)
        if all(finite(r.get('distance_m')) for r in actual) else None)
    checks['source_scope']=(observed['source_ids']==[286] if observed.get('source_ids') is not None else None)
    if observed['source_kind']=='emitted_answer.spatial_tasks':
        # Exact source hashes are checked against frozen profile by the caller;
        # do not confuse a well-formed hash with source correctness here.
        checks['source_scope']=(all(h==row['_frozen_source_sha256'] for h in observed['source_hashes'])
            if row.get('_frozen_source_sha256') and all(observed['source_hashes']) else None)
    if eligibility.get('nearest_requires_actual_operator_domain_and_sql_evidence'):
        checks['nearest_full_domain_sql']=nearest_proof(row,len(expected))
        if checks['nearest_full_domain_sql'] is True:
            checks['nearest_order']=[x['id'] for x in actual]==[str(x['feature_instance_id']) for x in oracle['rows']]
    else:
        checks['operator']=all(v=='dwithin' for v in observed['operators']) if observed['operators'] else None
    return {'applicable':True,'correct':all_known(list(checks.values())),'checks':checks,
            'observed_ids':ids,'oracle_ids':list(expected),'distance_tolerance_m':DISTANCE_TOLERANCE_M,
            'scope':'OBJECT_IDS_DISTANCE_SOURCE_AND_DECLARED_OPERATOR; not independent human semantics or facility dedup'}


def missing_geometry_checks(row,contract):
    rule=contract['measurement_eligibility']['input_behavior']
    if not rule.get('eligible'):return {'applicable':False,'correct':None}
    normalized=normalize(row);answer=normalized.get('answer') or {};trace=normalized_trace(row)
    status=answer.get('status');blocker=answer.get('blocker')
    observed=normalized.get('output_available') is True
    checks={'needs_user_input':status=='NEEDS_USER_INPUT' if observed else None,
            'exact_missing_geometry_reason':blocker==rule['missing_geometry'] if observed else None,
            'no_spatial_execution':all(trace.get(k) is False for k in FLAGS) if trace.get('observation_complete') else None}
    return {'applicable':True,'correct':all_known(list(checks.values())),'checks':checks,
            'observed_status':status,'observed_blocker':blocker,'clarification_content_accuracy':None,
            'limitation':'No-execution alone does not prove correct polygon clarification.'}


def selected_attribute_checks(row,contract):
    ev=atoms(contract,'evidence_gold');record=(ev.get('actual_record') or {}).get('value')
    if not record:return {'applicable':False,'correct':None}
    absence=(ev.get('attribute_absence') or {}).get('value');name=absence['name'] if absence else 'valueOfSounding'
    _,s=output_surfaces(row);explanation=s.get('feature_attribute_explanation') or {}
    observed=None;fc_hash=None;definition=None
    if explanation:
        values=explanation.get('attributes') or []
        observed={'id':explanation.get('feature_id'),'feature':explanation.get('feature_type'),
            'names':[v.get('attribute') for v in values],'items':values,'kind':'native'}
        fc_hash=explanation.get('source_sha256')
    else:
        tasks=(row.get('emitted_answer') or {}).get('selected_instance_tasks') or []
        if len(tasks)==1:
            task=tasks[0];values=task.get('attributes') or []
            observed={'id':task.get('requested_id'),'feature':task.get('requested_feature'),
                'names':[v.get('requested_attribute') for v in values],'items':values,'kind':'baseline'}
    if observed is None:return {'applicable':True,'correct':None,'reason':'NO_STRUCTURED_SELECTED_ATTRIBUTE_OUTPUT'}
    checks={'object_id':str(observed['id'])==str(record['feature_instance_id']),
            'feature_owner':observed['feature']==record['feature_type_name'],
            'requested_attribute_only':observed['names']==[name]}
    item=next((v for v in observed['items'] if (v.get('attribute') or v.get('requested_attribute'))==name),None)
    if item is None:checks['value_or_explicit_absence']=False
    elif observed['kind']=='native':
        if absence:
            checks['value_or_explicit_absence']=(item.get('observed_present') is False and item.get('observed_value') is None
                and item.get('catalogue_attribute_exists') is False and item.get('owner_binding_exists') is False)
        else:
            checks['value_or_explicit_absence']=item.get('observed_present') is True and str(item.get('observed_value'))==str(record['attributes'][name])
            fc=ev['FC_valueOfSounding'];checks['FC_source_hash']=fc_hash==fc['source_sha256']
            checks['FC_definition']=' '.join(str(item.get('definition','')).split())==' '.join(fc['value']['definition'].split())
            checks['FC_owner_binding']=item.get('owner_feature')==record['feature_type_name'] and item.get('status')=='FC_LINKED' and bool(item.get('binding_locator'))
    else:
        if absence:
            checks['value_or_explicit_absence']=(item.get('actual_status')=='ABSENT_IN_SOURCE'
                and item.get('actual_value') is None and item.get('attribute_substituted') is False)
            checks['FC_absence']=not item.get('fc_bindings') and item.get('fc_binding_status') not in {None,'BOUND'}
        else:
            checks['value_or_explicit_absence']=item.get('actual_status')=='PRESENT' and str(item.get('actual_value'))==str(record['attributes'][name])
            fc=ev['FC_valueOfSounding'];bindings=item.get('fc_bindings') or []
            checks['FC_source_hash']=(item.get('fc_evidence') or {}).get('source_sha256')==fc['source_sha256']
            checks['FC_definition']=any(' '.join(str(b.get('attribute_definition','')).split())==' '.join(fc['value']['definition'].split()) for b in bindings)
            checks['FC_owner_binding']=any(b.get('owner')==record['feature_type_name'] and b.get('attribute')==name and b.get('owner_locator') for b in bindings)
    return {'applicable':True,'correct':all_known(list(checks.values())),'checks':checks,
        'scope':'EXACT_ID_ATTRIBUTE_AND_FC_MACHINE_CHECKS_NOT_SPATIAL_EXECUTION',
        'DCEG_semantic_support':None,'original_ENC_attribute_validation':None,'full_query_semantic_correctness':None}


def score_row(row,contract,source_hash):
    enriched=dict(row,_frozen_source_sha256=source_hash)
    trace=normalized_trace(row);spatial=spatial_checks(enriched,contract)
    return {'method':row['method'],'case_id':row['case_id'],'repeat':row['repeat'],
        'raw_artifact_sha256':row['raw_artifact_sha256'],'query_sha256':identity(contract['request']),
        'contract_sha256':identity(contract),'dependency_cluster':contract['dependency_cluster'],
        'equivalence_group':contract['equivalence_group'],'execution_succeeded':trace.get('execution_succeeded'),
        'execution_trace':trace,'spatial_correctness':spatial['correct'],
        'execution_correctness_gap_applicable':contract['measurement_eligibility']['rq3']['eligible'] is True,
        'conditional_eligibility':contract['measurement_eligibility']['rq3']['eligible'] is None,
        'spatial':spatial,'missing_geometry':missing_geometry_checks(row,contract),
        'selected_attribute':selected_attribute_checks(row,contract),
        'semantic_correctness':None,'claim_evidence_correctness':None,'RQ1_prediction_review_required':True}


def run_report(run,contract,output):
    run=Path(run).resolve();output=Path(output).resolve();contract=Path(contract).resolve()
    if output.exists():raise FileExistsError('Fresh report directory required')
    if contract.is_dir():contract=contract/'measurement_contracts.jsonl'
    expected=(ROOT/'research/marine_geollm_scie/benchmark/new20_development_20261104_v1').resolve()
    if contract.parent!=expected or contract.name!='measurement_contracts.jsonl':raise ValueError('New20 separate measurement contract required')
    before={};manifest_path=contract.parent/'manifest.json';cm=json.loads(manifest_path.read_text(encoding='utf-8'))
    before[manifest_path]=sha(manifest_path)
    for name in ('measurement_contracts.jsonl','measurement_policy.json'):
        path=contract.parent/name
        if sha(path)!=cm['files'][name]:raise ValueError('Measurement contract hash mismatch')
        before[path]=sha(path)
    policy=json.loads((contract.parent/'measurement_policy.json').read_text(encoding='utf-8'))
    contracts={c['case_id']:c for c in jsonl(contract)}
    for c in contracts.values():
        for section in ('spatial_gold','evidence_gold','acceptable_safe_behavior'):
            for atom in c.get(section,{}).get('atoms',[]):
                p=(ROOT/atom['source_path']).resolve()
                if not p.is_relative_to(ROOT) or 'holdout' in str(p).lower():raise ValueError('Invalid Oracle evidence path')
                if p not in before:before[p]=sha(p)
                value=before[p]
                if value!=atom['source_sha256']:raise ValueError('Oracle source SHA mismatch')
    rm=json.loads((run/'manifest.json').read_text(encoding='utf-8'));before[run/'manifest.json']=sha(run/'manifest.json')
    profile=json.loads((run/'profile.json').read_text(encoding='utf-8')) if (run/'profile.json').exists() else None
    if profile is None:
        location=rm.get('profile_path') or rm.get('profile')
        if not isinstance(location,str):raise ValueError('Pinned profile path required')
        profile_path=Path(location).resolve();profile=json.loads(profile_path.read_text(encoding='utf-8'))
    else:profile_path=run/'profile.json'
    expected_profile_hash=rm.get('profile_sha256')
    if expected_profile_hash!=sha(profile_path):raise ValueError('Run profile hash mismatch')
    before[profile_path]=sha(profile_path)
    for path in (contract,contract.parent/'measurement_policy.json',manifest_path):
        if (profile.get('execution_source_hashes') or {}).get(path.relative_to(ROOT).as_posix())!=sha(path):
            raise ValueError('Measurement contract must belong to executed source freeze')
    cases=study_cases(profile)
    if not cases or len(cases)!=19:raise ValueError('Ordinary19 study only')
    case_ids=[c['case_id'] for c in cases]
    if set(case_ids)!=set(contracts)-{'P09B'}:raise ValueError('Exact ordinary19 contract cohort required')
    if [c for c in case_ids if contracts[c]['measurement_eligibility']['rq3']['eligible'] is True]!=policy['rq3']['prospective_spatial_denominator']:
        raise ValueError('Fixed common five spatial cases required')
    rows=jsonl(run/'observations.jsonl');before[run/'observations.jsonl']=sha(run/'observations.jsonl')
    bycase={c['case_id']:c for c in cases}
    for row in rows:
        path=verify_raw(run,row);before[path]=sha(path)
        raw=json.loads(path.read_text(encoding='utf-8'))
        if {k:v for k,v in row.items() if k not in {'raw_artifact_path','raw_artifact_sha256'}}!=raw:
            raise ValueError('All scoring fields must equal immutable raw')
        if row['case_id'] not in bycase or row.get('query')!=bycase[row['case_id']]['query']:
            raise ValueError('Raw query/case differs from frozen input')
    repeats=rm.get('repeats',[])
    if len(repeats)!=1:raise ValueError('Development K1 report requires one repeat; do not pool repeats')
    gate=report_gate(case_ids=case_ids,repeats=repeats,observations=rows,
        execution_identity=rm.get('execution_identity',{}),benchmark_sha256=rm.get('benchmark_sha256'),raw_integrity_verified=True)
    if rm.get('benchmark_sha256')!=profile['benchmark_sha256']:raise ValueError('Public study benchmark mismatch')
    source_hash=profile['coverage']['s101']['source_sha256']
    scores=[score_row(r,contracts[r['case_id']],source_hash) for r in rows]
    index={(s['method'],s['case_id'],s['repeat']):s for s in scores}
    if len(index)!=len(scores):raise ValueError('Duplicate scored observation')
    cohort={};summaries={}
    for method in METHODS:
        batch=[]
        for cid in case_ids:
            c=contracts[cid];s=index.get((method,cid,repeats[0]),{})
            batch.append({'case_id':cid,'repeat_id':repeats[0],'equivalence_group':c['dependency_cluster'],
                'semantic_equivalence_group':c['equivalence_group'],'eligible':c['measurement_eligibility']['rq3']['eligible'] is True,
                'execution_success':s.get('execution_succeeded'),'spatial_correct':s.get('spatial_correctness'),
                'query_sha256':identity(c['request']),'oracle_sha256':identity(c['spatial_gold']),
                'contract_sha256':sha(contract)})
        cohort[method]=batch;summaries[method]=summarize_execution(batch)
    pairs={}
    for other in ('P0','P1'):
        value=paired_ci([r for r in cohort['B3'] if r['eligible']],[r for r in cohort[other] if r['eligible']])
        value['resampling_unit']='DEPENDENCY_CLUSTER';value['semantic_equivalence_not_overwritten_in_contract']=True
        pairs['B3_vs_'+other]=value
    costs=summarize_costs(rows,scores,expected_cases=19)
    summary={'version':VERSION,'observed_rows':len(rows),'expected_rows':152,'completion_gate':gate,
        'scientific_completion':False,'human_semantic_accuracy':None,'holdout_used':False,
        'methods':summaries,'paired_comparisons':pairs,'rq5':costs,
        'spatial_case_ids':policy['rq3']['prospective_spatial_denominator'],
        'excluded_conditional':policy['rq3']['conditional_excluded_until_policy_fixed'],
        'distance_tolerance_m':DISTANCE_TOLERANCE_M,
        'RQ1':{'status':'RAW_PREDICTION_ANNOTATION_REQUIRED','no_retrieved_text_or_gold_added_to_predictions':True},
        'RQ2':{'status':'SEPARATE_P09B_FAULT_REPORT_REQUIRED'},
        'RQ4':{'status':'NOT_MEASURED','eligible_episodes':0,'reason':'NO_RECOVERY_EPISODE_CONTRACT'},
        'limitations':['AI development contract, not independent human semantics or untouched holdout.',
            'Five spatial cases share one source dependency cluster; paired confidence intervals are unavailable.',
            'CGE is conditional correctness; no successful execution yields CGE/SSFR null.',
            'Selected-ID attribute SQL is not spatial predicate execution; DCEG claim support still requires separate review.',
            'Source-bound object IDs/distance/receipt checks do not prove real-world completeness or full semantic correctness.',
            'Missing-polygon exact blocker and four no-execution flags are scored separately from generic clarification.',
            'Nearest proof uses frozen adapter receipt and actual SQL events; same IDs from a radius query do not pass.']}
    for path,digest in before.items():
        if sha(path)!=digest:raise ValueError('Source changed while reporting')
    output.mkdir(parents=True,exist_ok=False)
    (output/'scores.jsonl').write_text(''.join(json.dumps(s,ensure_ascii=False)+'\n' for s in scores),encoding='utf-8')
    (output/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    def show(v):return '미측정' if v is None else f'{v:.4f}'
    lines=['# 신규 개발19문항 8방법 기계 측정','',f'원본 {len(rows)}/152; 완료 gate={gate["observation_comparison_complete"]}.',
        '독립 인간 의미 정확도가 아니다. 원본은 보존하며 객체·거리·실행·명시 계약만 분리 평가한다.','',
        '|방법|공간 분모|ESR|Raw 공간|Joint 공간|CGE|SSFR|','|---|---:|---:|---:|---:|---:|---:|']
    for method,s in summaries.items():
        vals=[s[k]['value'] for k in ('ESR','raw_spatial_correctness','joint_execution_spatial_success','CGE','SSFR')]
        lines.append('|'+method+'|'+str(s['observations'])+'|'+'|'.join(map(show,vals))+'|')
    lines+=['','## 미측정·한계',*['- '+x for x in summary['limitations']],
        '- RQ1 원문 예측 주석, RQ2 별도 오염계획, RQ4 실제 복구, 의미·주장근거 판정은 이 표에서 완료로 만들지 않는다.',
        '- scores.jsonl의 missing_geometry와 selected_attribute를 확인한다. 일반 차단/미실행과 정답 사유가 다를 수 있다.',
        '- RQ5 비용·누락·공유 호출 원장은 summary.json rq5에 있다. 공유 호출 비용을 독립 비용처럼 합산하지 않는다.']
    if gate['errors']:lines+=['','## 완료 gate 오류',*['- '+e for e in gate['errors']]]
    (output/'comparison_KR.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (output/'manifest.json').write_text(json.dumps({'input_hashes':{str(p):v for p,v in before.items()},
        'source_sha256':sha(Path(__file__)),'contract_sha256':sha(contract),'raw_files_verified':len(rows),
        'report_files':{p.name:sha(p) for p in output.iterdir()},'model_db_api_calls':0},indent=2),encoding='utf-8')
    return summary


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',required=True);p.add_argument('--contract',required=True);p.add_argument('--output',required=True)
    a=p.parse_args();r=run_report(a.run,a.contract,a.output);print(json.dumps({'rows':r['observed_rows'],'gate':r['completion_gate']}))
