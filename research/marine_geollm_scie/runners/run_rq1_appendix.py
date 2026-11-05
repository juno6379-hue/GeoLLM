"""Separate 16xB1/B2 development appendix; never loads GOLD or executes domain tools."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time

from .eight_method_runner import (ROOT, build_packet, call_model, parse_candidate, make_prompt,
                                 ensure_identity, model_digest, costs, NO_SPATIAL, V2_PLAN_SCHEMA)
from .study_identity import study_cases, verify_benchmark
from .matched_branches import save_new
from ..evaluation.rq5_costs import event_ledger
from ..baselines.plan_comparison import generation_status

METHODS=('B1','B2')
CONDITIONS={'OFFICIAL_TERM','DOMAIN_KOREAN','COLLOQUIAL','UNREGISTERED_SYNONYM_MIXED'}

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def validate_cohort(profile, benchmark):
    verify_benchmark(profile,benchmark)
    cases=study_cases(profile)
    if cases is None or len(cases)!=16:raise ValueError('Explicit appendix16 study required')
    manifest=json.loads((ROOT/profile['study_contract']['path']).read_text(encoding='utf-8'))
    if manifest.get('methods')!=list(METHODS):raise ValueError('Only B1/B2 appendix methods allowed')
    groups={c.get('equivalence_group') for c in cases}
    if len(groups)!=4 or None in groups:raise ValueError('Four explicit equivalence groups required')
    for group in groups:
        members=[c for c in cases if c['equivalence_group']==group]
        if len(members)!=4 or {c.get('condition') for c in members}!=CONDITIONS:
            raise ValueError('Frozen four-condition cells required per group')
    if any(c.get('case_kind')!='SEPARATE_RQ1_APPENDIX_NOT_NEW20_OR_OLD18' for c in cases):
        raise ValueError('Appendix identity must not be ordinary New20/old18')
    if any(c.get('spatial_context') is not None for c in cases):
        raise ValueError('FC definition appendix does not accept injected geometry')
    query_file=Path(benchmark)/manifest['queries_file']
    if sha(query_file)!=profile['execution_identity']['benchmark_inputs_sha256']:
        raise ValueError('Appendix query profile hash mismatch')
    if profile.get('temperature',0.2)!=0.2 or profile.get('context_tokens',8192)!=8192:
        raise ValueError('Shared call_model options must match frozen profile')
    return cases

def run(profile_path, benchmark, output, *, execute=False, inputs=None):
    profile_path=Path(profile_path).resolve();benchmark=Path(benchmark).resolve();output=Path(output).resolve()
    profile=json.loads(profile_path.read_text(encoding='utf-8'))
    ensure_identity(profile,benchmark)
    cases=validate_cohort(profile,benchmark)
    if inputs is not None:
        manifest=json.loads((ROOT/profile['study_contract']['path']).read_text(encoding='utf-8'))
        frozen_inputs=benchmark/manifest['queries_file']
        if sha(inputs)!=sha(frozen_inputs) or sha(inputs)!=profile['execution_identity']['benchmark_inputs_sha256']:
            raise ValueError('Explicit inputs must be the frozen public appendix queries')
    budget=profile.get('rq1_appendix_budget',{'max_tokens':768,'timeout_seconds':180,'packet_max_chars':6000})
    if budget!={'max_tokens':768,'timeout_seconds':180,'packet_max_chars':6000}:
        raise ValueError('New appendix budget requires an explicitly versioned runner contract')
    output.mkdir(parents=True,exist_ok=False)
    manifest={'version':'rq1_appendix_collection.v1','scope':'SEPARATE_NEW_DEVELOPMENT_RQ1_APPENDIX_NOT_OLD18_OR_NEW20_8METHODS',
        'status':'PREPARED','expected_rows':32,'observed_rows':0,'methods':list(METHODS),'case_count':16,'clusters':4,
        'profile_sha256':sha(profile_path),'study_manifest_sha256':profile['study_contract']['sha256'],
        'execution_identity':profile['execution_identity'],'budget':budget,'created_at':datetime.now(timezone.utc).isoformat(),
        'gold_loaded_for_generation':False,'holdout_used':False,'human_approval':False,'semantic_metrics':None,
        'model_run_requested':execute,'limits':['Four feature clusters; exploratory CI only','Mixed unregistered expression includes canonical anchor; not model-pretraining unseen claim','Missing/invalid outputs remain observations; no automatic repair/retry']}
    def state():
        (output/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    state()
    if not execute:return manifest
    rows=[];manifest['status']='RUNNING';state()
    try:
        for case in cases:
            directory=output/case['case_id'];directory.mkdir()
            for method in METHODS:
                ensure_identity(profile,benchmark);validate_cohort(profile,benchmark);model_digest(profile)
                manifest.update(current_case=case['case_id'],current_method=method);state()
                start=time.perf_counter();calls=[];packet=None;candidate=None;schema_errors=[];valid=False
                try:
                    packet=build_packet(case['query'],method,max_chars=budget['packet_max_chars'])
                    save_new(directory/(method+'_evidence.json'),packet)
                except Exception as exc:
                    retrieval_error={'error_type':type(exc).__name__,'stage':'EVIDENCE_RETRIEVAL','model_called':False}
                    save_new(directory/(method+'_retrieval_error.json'),retrieval_error)
                    status='RETRIEVAL_ERROR';schema_errors=[retrieval_error]
                else:
                    # Source changes after retrieval must stop, not masquerade as a model error.
                    ensure_identity(profile,benchmark)
                    prompt=make_prompt(case,packet,profile,tools=False)
                    save_new(directory/(method+'_prompt.json'),{'prompt':prompt,'query_sha256':hashlib.sha256(case['query'].encode()).hexdigest()})
                    try:
                        call=call_model(prompt,model=profile['model'],seed=profile.get('seed',42),
                            max_tokens=budget['max_tokens'],timeout=budget['timeout_seconds'],
                            response_schema=V2_PLAN_SCHEMA)
                    except Exception as exc:
                        call={'status':'error','error_type':type(exc).__name__,'raw_response':None,
                              'input_tokens':None,'output_tokens':None,'latency_ms':(time.perf_counter()-start)*1000}
                    call['event_id']=case['case_id']+':'+method+':appendix_generation:0'
                    calls=[call];save_new(directory/(method+'_call.json'),call)
                    candidate,valid,schema_errors=parse_candidate(call.get('raw_response'),schema=V2_PLAN_SCHEMA)
                    if call.get('status')!='completed':schema_errors=[]
                    generation_state=generation_status(call)
                    status=(generation_state if generation_state!='completed' else 'completed' if valid else 'INVALID_RESPONSE')
                finish_reason=calls[0].get('done_reason') if calls else None
                row={'case_id':case['case_id'],'query':case['query'],'method':method,'repeat':0,
                    'condition':case['condition'],'terminology_subcondition':case.get('terminology_subcondition'),
                    'equivalence_group':case['equivalence_group'],'status':status,'plan':candidate,
                    'schema_valid':valid if calls and calls[0].get('status')=='completed' else None,'schema_errors':schema_errors,
                    'generation_finish_reason':finish_reason,
                    'generation_completion_status':generation_status(calls[0]) if calls else None,
                    'generation_output_limit_reached':finish_reason=='length' if finish_reason in ('stop','length') else None,
                    'candidate_answer':candidate.get('answer') if isinstance(candidate,dict) else None,
                    'emitted_answer':{'answer_text':candidate.get('answer')} if isinstance(candidate,dict) else None,
                    'domain_tools_enabled':False,'domain_tools_executed':False,'execution_observation':dict(NO_SPATIAL),
                    'calls':calls,'costs':costs(calls,{},time.perf_counter()-start,sql_events=[],telemetry_complete=True),
                    'evidence_packet_sha256':packet.get('packet_sha256') if packet else None,
                    'query_sha256':hashlib.sha256(case['query'].encode()).hexdigest(),
                    'benchmark_sha256':profile['benchmark_sha256'],'execution_identity':profile['execution_identity'],
                    'gold_used_for_generation':False,'prediction_atoms':None,'semantic_score':None,
                    'measurement_status':'COLLECTED_PENDING_INDEPENDENT_RAW_PREDICTION_ANNOTATION'}
                raw=directory/(method+'_raw.json');save_new(raw,row)
                row.update(raw_artifact_path=raw.relative_to(output).as_posix(),raw_artifact_sha256=sha(raw))
                with (output/'observations.jsonl').open('a',encoding='utf-8') as stream:stream.write(json.dumps(row,ensure_ascii=False)+'\n')
                rows.append(row);manifest['observed_rows']=len(rows);state()
                print(f'{len(rows)}/32 {case["case_id"]} {method} {status}',flush=True)
        ensure_identity(profile,benchmark);validate_cohort(profile,benchmark);model_digest(profile)
        if len(rows)!=32 or {(r['case_id'],r['method']) for r in rows}!={(c['case_id'],m) for c in cases for m in METHODS}:
            raise ValueError('Incomplete or duplicated appendix observations')
        if not all(sha(output/r['raw_artifact_path'])==r['raw_artifact_sha256'] for r in rows):raise ValueError('Raw changed')
        save_new(output/'rq5_event_ledger.json',event_ledger(rows))
        manifest.update(status='COLLECTED_PENDING_RQ1_ANNOTATION',observations_sha256=sha(output/'observations.jsonl'),
            source_integrity_after=True,model_digest_after_verified=True,scientific_completion=False)
    except BaseException as exc:
        manifest.update(status='STOPPED',error_type=type(exc).__name__,error=str(exc),original_rows_preserved=True)
        raise
    finally:
        manifest['finished_at']=datetime.now(timezone.utc).isoformat();state()
    return manifest

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--profile',required=True);p.add_argument('--benchmark',required=True)
    p.add_argument('--output',required=True);p.add_argument('--execute',action='store_true');a=p.parse_args()
    print(json.dumps(run(a.profile,a.benchmark,a.output,execute=a.execute),ensure_ascii=False,indent=2))
