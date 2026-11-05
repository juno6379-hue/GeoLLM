"""모델 활성화 실제 production graph: 연구 DB/고정 모델, 전체18문항 K1."""
import argparse
import asyncio
import hashlib
import importlib
import json
import os
from pathlib import Path
import signal
import time
from urllib.parse import urlsplit
import uuid
from research.marine_geollm_scie.baselines.production_adapter import observable,extract_artifacts
from research.marine_geollm_scie.runners.model_graph_conditions import graph_condition,validate_condition_environment
from research.marine_geollm_scie.runners.reliability_telemetry import ReliabilityObserver as ExecutionObserver
from research.marine_geollm_scie.runners.error_diagnostics import record_graph_error

METHOD='P_current_production_model_enabled_restricted'

def require_profile(profile, snapshot):
    from .study_identity import database_for_profile
    research_database=database_for_profile(profile,snapshot)
    validate_condition_environment(profile,os.environ)
    if os.getenv('SCIE_MODEL_GRAPH')!='1' or not Path('/.dockerenv').exists():raise RuntimeError('Isolated model worker required')
    if os.getenv('DISABLE_LLM_API')!='0':raise RuntimeError('Explicit model-enabled profile required')
    for key in ['S101_DB_URL','POSTGIS_URL']:
        url=urlsplit(os.getenv(key,''))
        if url.hostname!='marine-scie-pilot-db' or url.path!='/'+research_database:raise RuntimeError('Research DB mismatch')
    if 'default_transaction_read_only=on' not in os.getenv('PGOPTIONS',''):raise RuntimeError('Read-only required')
    if profile.get('embedding_ready') is not True:raise RuntimeError('Embedding completion not verified')
    if set(profile.get('model_digests',{}))!={'qwen2.5:1.5b','bge-m3:latest'}:raise RuntimeError('Pinned model identities required')
    if profile.get('embedding_model_digest')!=profile['model_digests']['bge-m3:latest']:raise RuntimeError('Embedding model mismatch')
    if snapshot.get('status')!='LOADED_VERIFIED':raise RuntimeError('Loaded research snapshot required')
    if os.getenv('OLLAMA_BASE_URL')!='http://marine-scie-model-proxy:11434':raise RuntimeError('Proxy-only model access required')

def current_case(out, payload):
    pending=out/'current_case.pending.json'
    pending.write_text(json.dumps(payload))
    pending.replace(out/'current_case.json')

def main(benchmark,output,profile_path,snapshot_path):
    profile=json.loads(Path(profile_path).read_text());snapshot=json.loads(Path(snapshot_path).read_text())
    pinned=profile.get('benchmark_inputs_sha256')
    if pinned is not None and hashlib.sha256(Path(benchmark).read_bytes()).hexdigest()!=pinned:
        raise ValueError('Worker benchmark bytes differ from pinned profile')
    require_profile(profile,snapshot)
    from .discovery_status_isolation import install_discovery_status_touch_guard
    discovery_guard = install_discovery_status_touch_guard()
    try:
        return _run_graph_session(benchmark, output, profile, snapshot)
    finally:
        discovery_guard.restore()


def _run_graph_session(benchmark, output, profile, snapshot):
    out=Path(output)
    metadata_start=time.perf_counter()
    from .runtime_metadata_initialization import initialize_runtime_metadata
    launch_manifest = out/'model_graph_manifest.json'
    image_id = json.loads(launch_manifest.read_text(encoding='utf8')).get('image_id') if launch_manifest.is_file() else None
    metadata_initialization = initialize_runtime_metadata(out, image_id=image_id)
    metadata_wall_ms=(time.perf_counter()-metadata_start)*1000
    from .study_identity import expected_case_count, validate_case_inputs
    from research.marine_geollm_scie.runners.graph_source_scope import install
    source_scope=install(snapshot,'/research_snapshot')
    (out/'source_scope_install.json').write_text(json.dumps(source_scope,indent=2),encoding='utf-8')
    condition=graph_condition(profile)
    rows=[json.loads(x) for x in Path(benchmark).read_text(encoding='utf-8').splitlines() if x.strip()]
    count=expected_case_count(profile)
    if len(rows)!=count or len({r['case_id'] for r in rows})!=count:raise ValueError('Exact frozen case set required')
    if profile.get('study_contract') is not None:
        validate_case_inputs(profile,rows)
    start=time.perf_counter()
    from .production_graph_ablation import install as install_ablation
    ablation=install_ablation(profile,snapshot)
    graph_module=importlib.import_module('services.orchestrator.graph')
    if ablation:
        ablation.configure_graph(graph_module)
        with (out/'ablation_manifest.json').open('x',encoding='utf-8') as stream:
            json.dump(ablation.manifest(),stream,ensure_ascii=False,indent=2)
    orchestrator_graph,cache=graph_module.orchestrator_graph,graph_module.cache
    from shared.schemas.agent import AgentStatus
    (out/'warmup.json').write_text(json.dumps({
        'latency_ms':metadata_wall_ms+(time.perf_counter()-start)*1000,
        'latency_scope':'SDK OS metadata setup plus graph import/ablation initialization; source-scope installation and input validation excluded',
        'cache_policy':'fresh process startup including SDK OS metadata initialization; per-case semantic cache reset; other read-only production caches reused',
        'runtime_metadata_initialization': {
            'receipt_path':'runtime_metadata_initialization.json',
            'receipt_sha256':hashlib.sha256((out/'runtime_metadata_initialization.json').read_bytes()).hexdigest(),
            'status':metadata_initialization['status'],
            'wall_latency_ms':metadata_wall_ms,
            'included_in_warmup_latency':True,
            'case_latency_scope':'after explicit SDK OS metadata initialization; setup cost reported separately',
        },
    }))
    def expired(signum, frame):raise TimeoutError('Research case 600s deadline')
    signal.signal(signal.SIGALRM,expired)
    with (out/'production_rows.jsonl').open('x',encoding='utf-8') as stream:
        for case in rows:
            identifier=str(uuid.uuid4()); start=time.perf_counter()
            current_case(out, {'case_id':case['case_id'],'task_id':identifier,'repeat':0})
            # Prevent earlier benchmark answers from becoming semantic-cache hits.
            cache.vectorstore=None
            state={'task_id':identifier,'query':case['query'],'organization_id':'scie_isolated','user_id':'scie_research','status':AgentStatus.RECEIVED,'spatial_context':case.get('spatial_context') or {},'state_history':[], 'retry_count':0}
            row={'method':METHOD,'case_id':case['case_id'],'query':case['query'],'source_case':case,'repeat':0,'initial_state':observable(state),'semantic_correct':None,'spatial_correct':None,'execution_success':None,'comparison_condition':'actual production graph with its own prompts and budgets; not planning-baseline equivalent'}
            row['method']=condition['method']
            row['graph_condition']=condition
            if ablation:
                ablation.begin_case(case['case_id'],identifier)
                row['configuration_id']=ablation.config['configuration_id']
                row['execution_kind']='MODULE_ABLATION'
                row['equivalence_group']=case.get('equivalence_group')
                row['comparison_condition']='scoped actual production graph intervention; residual guards and component coupling retained'
            signal.alarm(600)
            observer = ExecutionObserver(identifier)
            final = None
            try:
                if ablation:
                    ablation.attach_observer(observer)
                with observer:
                    final=observable(asyncio.run(orchestrator_graph.ainvoke(state,config={'configurable':{'thread_id':identifier},'recursion_limit':30})))
                row.update(status='GRAPH_RETURNED',graph_status=final.get('status'),final_state=final,**extract_artifacts(final))
            except Exception as exc:
                record_graph_error(row, exc, root=Path(__file__).resolve().parents[3])
            finally:signal.alarm(0)
            row['execution_observation'] = observer.result()
            row['reliability_telemetry'] = observer.telemetry(final)
            if ablation:
                row['ablation_receipt']=ablation.case_receipt()
            row['latency_ms']=(time.perf_counter()-start)*1000
            stream.write(json.dumps(row,ensure_ascii=False)+'\n');stream.flush()
            print(case['case_id'],row['status'],row.get('graph_status'),flush=True)
    current_case(out, {'case_id':'SESSION_COMPLETE'})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--benchmark',required=True);p.add_argument('--output',required=True);p.add_argument('--profile',required=True);p.add_argument('--snapshot',required=True)
    a=p.parse_args();main(a.benchmark,a.output,a.profile,a.snapshot)
