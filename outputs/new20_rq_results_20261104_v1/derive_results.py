"""Derive descriptive RQ results from immutable New20 development observations."""
from pathlib import Path
import hashlib,importlib.util,json,math,statistics
ROOT=Path.cwd();OUT=Path(__file__).parent;BASE=ROOT/'outputs/new20_development_test_20261104_v1'
def load(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
def quantile(v,q):
 s=sorted(v);x=(len(s)-1)*q;i=int(x);return s[i]+(s[min(i+1,len(s)-1)]-s[i])*(x-i)
def descriptive(v):return {'n':len(v),'p50':quantile(v,.5),'p95':quantile(v,.95),'min':min(v),'max':max(v),'percentile_method':'linear interpolation, index=(n-1)*q'}
closure=load(BASE/'collection_verification.json');assert closure['unique_requests']==19 and closure['pipeline_finals']==13
old=load(BASE/'delivery_manifest.json');assert all(sha(ROOT/f['path'])==f['sha256'] for f in old['files'])
spatial=load(BASE/'spatial_review/combined_final_v1.json');by_id={c['case_id']:c for c in spatial['cases']}
native=load(BASE/'validator_diagnostic/native_seed_diagnostic_v1.json')
assert native['clean_ready_reproduced_offline'] and native['target_fault_code_detected'] and not native['fault_false_ready_under_captured_metadata']
assert not native['recovery_attempted'] and not native['new_spatial_execution']
evidence=load(BASE/'evidence_review/actual_final_review_v1.json')
rows=closure['rows'];accepted=[r for r in rows if r['status']!='HTTP_INPUT_REJECTED'];rejected=[r for r in rows if r['status']=='HTTP_INPUT_REJECTED']
assert len(accepted)==13 and len(rejected)==6
inputs={}
totals=[];pipeline=[];shadow=[];prompt=[];output=[];model_calls=0
for r in rows:
 folder=BASE/r['segment']/'raw'/r['case_id'];inputs[str(folder/'request.json')]=sha(folder/'request.json')
 if r['status']=='HTTP_INPUT_REJECTED':
  inputs[str(folder/'http_error.json')]=sha(folder/'http_error.json');continue
 f=folder/'final.json';assert sha(f)==r['final_sha256'];inputs[str(f)]=sha(f)
 p=folder/'comparison.json';d=load(p);inputs[str(p)]=sha(p);assert d['status']=='COMPLETED'
 totals.append(r.get('total_with_shadow_s',r.get('total_s')))
 if 'pipeline_latency_s' in r:pipeline.append(r['pipeline_latency_s'])
 shadow.append(d['latency_ms']/1000);raw=d['raw_response'];prompt.append(raw['prompt_eval_count']);output.append(raw['eval_count']);model_calls+=int(d['called'] is True)
spec=importlib.util.spec_from_file_location('reliability',ROOT/'research/marine_geollm_scie/evaluation/execution_reliability_v1.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
controls=['P01A','P02A','P04A','P09A'];es=[]
for cid in controls:
 c=by_id[cid];assert c['spatial_correctness'] is True and c['canonical_execution']['execution_succeeded'] is True
 es.append({'case_id':cid,'repeat_id':'development-single-observation','equivalence_group':'same_source286_same_anchor','eligible':True,'execution_success':True,'spatial_correct':True})
radius=module.summarize_execution(es)
near=by_id['P04B'];assert near['error_code']=='UNSUPPORTED_OPERATOR' and all(v is False for v in near['flags'].values())
extended=module.summarize_execution(es+[{'case_id':'P04B','repeat_id':'development-single-observation','equivalence_group':'same_source286_same_anchor','eligible':True,'execution_success':False,'spatial_correct':None}])
result={'scope':'DESCRIPTIVE_AI_PREREVIEW_DEVELOPMENT_RESULTS_NOT_EIGHT_METHOD_BENCHMARK','source_run':'new20_development_test_20261104_v1','unique_requests':19,'pipeline_finals':13,'http_422':6,'plan_fault_replay_cases':1,'human_review_complete':False,'old18_results_combined':False,'holdout_used':False,'operating_model':'qwen2.5:1.5b shadow, not an independently evaluated B4 reviewer',
 'RQ1':{'B1_B2_semantic_f1':None,'paired_ci':None,'missing_reason':'No New20 B1/B2 outputs or frozen terminology-condition annotations; AI content review is not atom-level F1','selected_attribute_content_match':{'numerator':2,'denominator':4,'scope':'P07A/B P10A/B response-obligation audit, NOT general semantic accuracy'},'unknown_attribute_substitution_and_false_completion':['P07B']},
 'RQ2':{'scope':'One captured-metadata deterministic validator replay, not B4/P0/H common-fault experiment','invalid_detection':{'numerator':1,'denominator':1},'target_fault_code_detection':{'numerator':1,'denominator':1,'code':'REQUEST_TARGET_MISMATCH'},'false_ready':{'numerator':0,'denominator':1},'false_block':{'numerator':0,'denominator':1},'normal_accept':{'numerator':1,'denominator':1},'LLM_review':None,'hybrid':None},
 'RQ3':{'radius_controls':radius,'radius_case_ids':controls,'posthoc_including_valid_unsupported_nearest':extended,'posthoc_caveat':'Sensitivity only, eligibility not a new frozen paper denominator; P04B was conditionally eligible for operator identifiability. Do not hide unsupported normal request.','independent_source_anchor_clusters':1,'paired_method_ci':None},
 'RQ4':{'recovery_experiment_attempts':0,'recovery_success_rate':None,'semantic_preservation_rate':None,'note':'P07B semantic drift is answer substitution, not a recovery trial'},'ablation':{'executed_profiles':0,'causal_module_effects':None},
 'RQ5':{'request_to_shadow_terminal_seconds_13':descriptive(totals),'final_response_pipeline_seconds_first_segment_only_8':descriptive(pipeline),'shadow_model_recorded_seconds_13':descriptive(shadow),'shadow_prompt_tokens_13':sum(prompt),'shadow_generated_tokens_13':sum(output),'shadow_total_tokens_13':sum(prompt)+sum(output),'shadow_calls_observed':model_calls,'complete_pipeline_tokens':None,'complete_sql_tool_retry_call_counts':None,'human_escalation_rate':None,'claim_provenance_completeness_rate':None,'EVQSR':None,'rejected_6_excluded_from_accepted_latency_but_reported':True},
 'input_hashes':inputs,'evaluator_sha256':sha(ROOT/'research/marine_geollm_scie/evaluation/execution_reliability_v1.py'),'old_development_delivery_preserved':len(old['files'])}
assert radius['ESR']['value']==1 and extended['ESR']['value']==.8 and extended['raw_spatial_correctness']['value'] is None
assert extended['CGE']['value']==1 and extended['SSFR']['value']==0 and extended['execution_correctness_gap']==0
write(OUT/'metrics.json',result)
print(json.dumps({'RQ3':result['RQ3'],'RQ5':result['RQ5'],'old_files_preserved':len(old['files'])},ensure_ascii=False))
