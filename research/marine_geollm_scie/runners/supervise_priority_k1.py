"""Execute a fresh full K1 from prepared E: snapshots and immutable profiles."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
from . import repeat_priority_study as engine
from .repeat_experiment import require_models,require_no_active_research


def validate_cohort_profiles(folder, snapshot, benchmark, size):
    """Validate every cohort before the first model call, not stage by stage."""
    from .eight_method_runner import ensure_identity
    from .launch_model_graph import validate_profile,validated_benchmark
    baseline=engine.read(folder/'baseline_profile.json');model=engine.read(folder/'model_profile.json')
    ensure_identity(baseline,benchmark)
    validate_profile(model,engine.read(snapshot))
    inputs=folder/'common_inputs.jsonl';actual=engine.sha(inputs)
    for profile in (baseline,model):
        if (profile.get('benchmark_inputs_sha256')!=actual
                or engine.path(profile.get('benchmark_inputs_path',''))!=engine.path(inputs)
                or validated_benchmark(profile,inputs)[1]!=size):
            raise ValueError('Exact common input profile binding required')
    if (baseline.get('p1_profile_sha256')!=engine.sha(folder/'model_profile.json')
            or baseline.get('execution_identity',{}).get('benchmark_inputs_sha256')!=actual
            or model.get('model_digests',{}).get(baseline['model'])!=baseline['model_digest']):
        raise ValueError('Baseline/P1 model and input identity mismatch')


def validate_oracle_receipt(filename, config):
    from .derive_execution_snapshot import RELATION_KEYS
    from .validate_priority_oracles import DATABASE_PAIRS
    filename=engine.path(filename);oracle=engine.read(filename)
    cohort=oracle.get('cohort')
    if cohort not in DATABASE_PAIRS or cohort not in config['cohorts']:
        raise ValueError('Independent development Oracle cohort required')
    snapshot_path=engine.path(config['cohorts'][cohort]['snapshot']);snapshot=engine.read(snapshot_path)
    binding=oracle.get('snapshot_binding') or {}
    if (oracle.get('status')!='PASS' or oracle.get('inputs_unchanged') is not True
            or oracle.get('identity',{}).get('old_rows_preserved') is not True
            or binding.get('status')!='VERIFIED' or binding.get('manifest_unchanged') is not True
            or engine.path(binding.get('manifest_path',''))!=snapshot_path
            or binding.get('manifest_sha256')!=engine.sha(snapshot_path)
            or binding.get('db_identity')!=snapshot.get('db_identity')
            or snapshot.get('db_identity')!={'container':'marine-scie-pilot-db','database':DATABASE_PAIRS[cohort][1]}):
        raise ValueError('Independent Oracle must bind this exact frozen clone snapshot')
    records=snapshot.get('relations',[]);checks=binding.get('relations',[])
    if (len(records)!=6 or {r['relation'] for r in records}!=set(RELATION_KEYS)
            or len(checks)!=6 or {r['relation'] for r in checks}!=set(RELATION_KEYS)):
        raise ValueError('Oracle requires six exact independently re-extracted relations')
    for record in records:
        check=next(r for r in checks if r['relation']==record['relation'])
        if (check.get('verified') is not True or check.get('expected_sha256')!=record['sha256']
                or check.get('actual_sha256')!=record['sha256'] or check.get('rows')!=record['rows']
                or check.get('actual_rows')!=record['rows']):
            raise ValueError('Oracle actual DB source hash mismatch')
    for field in ('old_checks','clone_checks'):
        items=oracle.get(field)
        if not isinstance(items,list) or not items or any(r.get('passed') is False for r in items):
            raise ValueError('Oracle object checks incomplete or failed')
    expected={database+'.json' for database in DATABASE_PAIRS[cohort]}|{'independent_oracle.sql'}
    evidence=oracle.get('evidence_pins',[])
    if len(evidence)!=len(expected) or {r.get('path') for r in evidence}!=expected:
        raise ValueError('Independent Oracle raw evidence pins required')
    pins=[filename]
    for entry in evidence:
        artifact=filename.parent/entry['path']
        if engine.sha(artifact)!=entry['sha256']:
            raise ValueError('Independent Oracle raw evidence changed')
        pins.append(artifact)
        if artifact.suffix=='.json':
            transaction=engine.read(artifact).get('transaction',{})
            if (transaction.get('database')!=artifact.stem or transaction.get('read_only')!='on'
                    or transaction.get('isolation')!='repeatable read'):
                raise ValueError('Independent Oracle transaction identity invalid')
    if engine.sha(filename.parent/'independent_oracle.sql')!=oracle.get('oracle_sql_sha256'):
        raise ValueError('Independent Oracle SQL identity changed')
    inputs=oracle.get('input_pins')
    if not isinstance(inputs,dict) or not inputs:
        raise ValueError('Independent Oracle original input pins required')
    for relative,expected_sha in inputs.items():
        source=engine.path(engine.ROOT/relative)
        if not source.is_relative_to(engine.ROOT) or engine.sha(source)!=expected_sha:
            raise ValueError('Independent Oracle original input changed')
        pins.append(source)
    return cohort,pins


def validate_diagnostic_contracts(config):
    from .expanded_fault_runner import load_contract,snapshot_bridge
    from .rq3_execution_faults import verify_contract,profile_load,CODE_FILES,dependencies
    legacy=config['cohorts']['legacy18'];profile=engine.read(legacy['baseline_profile'])
    contract,oracles,_=load_contract(engine.path(config['faults']))
    if len(contract.get('cases',[]))!=69:
        raise ValueError('Full 69-case fault contract required')
    snapshot_bridge(contract['snapshot_manifest'],profile['snapshot_manifest'])
    diagnostic,_=verify_contract(engine.path(config['rq3_contract']))
    pins=diagnostic.get('pins',{})
    if engine.path(pins.get('profile_path',''))!=engine.path(legacy['baseline_profile']):
        raise ValueError('RQ3 contract must bind the current legacy profile')
    _,current,_=profile_load(pins['profile_path'])
    if pins!=current or len(diagnostic.get('cases',[]))!=8:
        raise ValueError('Current profile and complete RQ3 diagnostic contract required')
    if (diagnostic.get('frozen_code')!={p:engine.sha(engine.ROOT/p) for p in CODE_FILES}
            or diagnostic.get('dependencies')!=dependencies()):
        raise ValueError('RQ3 code/dependencies must be frozen before K1')


def prepare(output, faults, oracle_receipts):
    out=engine.path(output)
    if not out.is_relative_to(Path('E:/Marine_GeoLLM_ResearchRuns').resolve()):raise ValueError('E storage required')
    if (out/'status.json').exists() or (out/'contract.json').exists():raise FileExistsError('Fresh K1 state required')
    config={'version':'priority_full_development_k1.v1','cohorts':{},'faults':str(engine.path(faults)),
        'measurement_contract':str(engine.MEASUREMENT),'rq3_contract':str(out/'legacy18/rq3_contract'),
        'expected_observations':757,'expected_primary':296,'separate_sql_diagnostics':8,
        'holdout_read':False,'human_accuracy_measured':False,'scientific_completion':False}
    pins=[engine.MEASUREMENT,Path(__file__)]
    condition=None
    for cohort,relative,benchmark,size in [('legacy18','legacy18',engine.OLD,18),('new19','new19',engine.NEW/'inputs',19),('appendix16','rq1_appendix16',engine.NEW/'appendix_rq1_16/inputs',16)]:
        folder=out/relative/'profiles';baseline=engine.read(folder/'baseline_profile.json');model=engine.read(folder/'model_profile.json')
        inputs=folder/'common_inputs.jsonl';ids=[r['case_id'] for r in engine.rows(inputs)]
        snapshot=engine.path(model['snapshot_manifest']['path'])
        if len(ids)!=size or len(set(ids))!=size or baseline.get('contains_gold_answers') is not False or model.get('contains_gold_answers') is not False:
            raise ValueError('Answer-free exact development cohort required')
        if any(p['snapshot_manifest']['sha256']!=engine.sha(snapshot) for p in (baseline,model)):
            raise ValueError('Profile snapshot changed')
        validate_cohort_profiles(folder,snapshot,benchmark,size)
        model_condition={k:baseline[k] for k in ('model','model_digest','temperature','seed','context_tokens','generation_budget_per_condition')}
        if condition is not None and condition!=model_condition:raise ValueError('Model conditions differ across cohorts')
        condition=model_condition
        config['cohorts'][cohort]={'case_ids':ids,'baseline_profile':str(folder/'baseline_profile.json'),'model_profile':str(folder/'model_profile.json'),'snapshot':str(snapshot),'inputs':str(inputs),'benchmark':str(benchmark)}
        pins.extend([*folder.glob('*'),snapshot,*benchmark.rglob('*')])
    if len(oracle_receipts)!=2:raise ValueError('Both independent cohort Oracle receipts required')
    seen=set()
    for filename in oracle_receipts:
        cohort,artifacts=validate_oracle_receipt(filename,config)
        seen.add(cohort);pins.extend(artifacts)
    if seen!={'legacy18','new19'}:raise ValueError('Both independent cohort Oracle receipts required')
    for folder in (engine.path(faults),out/'legacy18/rq3_contract'):
        pins.extend(folder.rglob('*'))
    validate_diagnostic_contracts(config)
    config['frozen_hashes']={str(engine.path(p)):engine.sha(p) for p in pins if p.is_file()}
    engine.check_frozen(config)
    engine.write(out/'contract.json',config)
    engine.write(out/'status.json',{'status':'PREPARED_NOT_EXECUTED','contract_sha256':engine.sha(out/'contract.json'),'stages':[], 'scientific_completion':False})
    return config


def execute(output):
    out=engine.path(output);config=engine.read(out/'contract.json');status=engine.read(out/'status.json')
    if config.get('version')!='priority_full_development_k1.v1' or status.get('status')!='PREPARED_NOT_EXECUTED' or status['contract_sha256']!=engine.sha(out/'contract.json'):
        raise ValueError('Fresh unchanged prepared K1 required')
    engine.check_frozen(config);require_no_active_research()
    locks=[]
    try:
        for name in ('rq_complete_active.lock','eight_comparison_active.lock','scie_repeat_active.lock'):
            path=engine.ROOT/'outputs'/name
            with path.open('x',encoding='utf8') as stream:json.dump({'pid':os.getpid(),'run':str(out),'kind':config['version']},stream)
            locks.append(path)
    except BaseException:
        for path in locks:path.unlink()
        raise
    status.update(status='RUNNING',pid=os.getpid())
    def save():status['updated_at']=datetime.now(timezone.utc).isoformat();engine.write(out/'status.json',status)
    save()
    try:
        def stage(name,module,args):
            if (out/'STOP_AFTER_STAGE').exists():raise InterruptedError('Requested stop before next stage')
            require_models(engine.read(config['cohorts']['legacy18']['model_profile'])['model_digests'])
            status.update(stage=name);save()
            with (out/(name+'.log')).open('xb') as log:
                child=subprocess.Popen([sys.executable,'-u','-X','utf8','-m',module,*args],cwd=engine.ROOT,stdout=log,stderr=subprocess.STDOUT)
                status['child_pid']=child.pid;save();code=child.wait()
            status.update(child_pid=None,last_child_pid=child.pid)
            status['stages'].append({'stage':name,'exit_code':code});save()
            if code:raise RuntimeError('Stage failed and preserved: '+name)
        gate=engine.collect_once(config,out,stage)
        status.update(status='COLLECTED_PENDING_RAW_ANNOTATION_AND_REPORT',collection=gate['counts'],lock_retained=False);save()
        for path in locks:path.unlink()
    except BaseException as exc:
        status.update(status='STOPPED_PRESERVED_REQUIRES_REVIEW',error_type=type(exc).__name__,error=str(exc),lock_retained=True,automatic_restart_allowed=False);save();raise
    return status


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--faults');p.add_argument('--oracle-receipt',action='append');p.add_argument('--execute',action='store_true')
    a=p.parse_args()
    if a.faults:prepare(a.output,a.faults,a.oracle_receipt or [])
    if a.execute:execute(a.output)
    elif not a.faults:p.error('--faults or --execute is required')
