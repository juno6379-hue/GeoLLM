"""Five fresh full development repetitions; K1 is a prerequisite, never repeat 0.

No profile/seed/source rewriting and no automatic retry. Raw repeat indices inside
the existing runners remain unchanged; the parent repetition is an external key.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / 'research/marine_geollm_scie'
VERSION = 'priority_full_development_k5.v2_reviewed_k1'
EXPECTED = {'main': 296, 'fault_recovery': 207, 'rq1_appendix': 32, 'ablation': 222}
METHODS = ('B0', 'B1', 'B2', 'B3', 'B4', 'P0', 'H', 'P1')
OLD = R / 'benchmark/gold_v2_immutable_20261101_v1'
NEW = R / 'benchmark/new20_development_20261104_v1'
FAULTS = R / 'fixtures/rq2_rq4_expanded_20261103_v3'
MEASUREMENT = R / 'protocol/rq_complete_execution_20261104_v1.json'


def path(value):
    result = Path(value).resolve()
    if 'holdout' in str(result).lower():
        raise ValueError('Prospective holdout is forbidden')
    return result


def sha(value):
    return hashlib.sha256(path(value).read_bytes()).hexdigest()


def read(value):
    return json.loads(path(value).read_text(encoding='utf-8'))


def rows(value):
    return [json.loads(line) for line in path(value).read_text(encoding='utf-8').splitlines() if line.strip()]


def write(destination, value):
    destination = path(destination)
    temporary = destination.with_suffix('.pending.json')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    temporary.replace(destination)


def membership(observations, ids, methods):
    expected = {(cid, method) for cid in ids for method in methods}
    actual = [(row.get('case_id'), row.get('method')) for row in observations]
    if len(ids) != len(set(ids)) or len(actual) != len(expected) or set(actual) != expected:
        raise ValueError('Exact case/method set missing, duplicate or extra')


def _raw(folder, observations):
    from .report_eight import verify_raw
    for row in observations:
        verify_raw(folder, row)


def verify_collection(folder, config):
    """Actual artifact checks, including failed observations; no score filtering."""
    from ..reliability.research_release_gate import report_gate
    from .controlled_ablation import verify_observations
    from .expanded_fault_runner import load_contract
    from .ablation_profiles import PROFILE_MODULE
    folder = path(folder)
    pins, counts = {}, dict.fromkeys(EXPECTED, 0)
    def pin(p):
        pins[str(path(p))] = sha(p)
    for cohort in ('legacy18', 'new19'):
        settings = config['cohorts'][cohort]
        base = folder / cohort
        comparison = base / 'comparison'
        manifest = read(comparison / 'manifest.json')
        data = rows(comparison / 'observations.jsonl')
        membership(data, settings['case_ids'], METHODS)
        _raw(comparison, data)
        for row in data: pin(comparison/row['raw_artifact_path'])
        gate = report_gate(case_ids=settings['case_ids'], repeats=[0], observations=data,
            execution_identity=manifest['execution_identity'], benchmark_sha256=manifest['benchmark_sha256'],
            raw_integrity_verified=True)
        if (not gate['observation_comparison_complete'] or manifest.get('status') != 'COMPLETED_OBSERVATIONS'
                or manifest.get('source_integrity_after') is not True
                or manifest.get('model_digest_after_verified') is not True
                or manifest.get('rows_sha256') != sha(comparison / 'observations.jsonl')):
            raise ValueError('Main observation integrity gate failed: '+cohort)
        profile = read(settings['baseline_profile'])
        if manifest['execution_identity'] != profile['execution_identity']:
            raise ValueError('Comparison condition differs from fixed K1 profile')
        graph = read(base / 'graph/model_graph_manifest.json')
        graph_rows = rows(base / 'graph/production_rows.jsonl')
        if (graph.get('worker_status') != 'EXECUTION_OBSERVED' or graph.get('source_unchanged_after') is not True
                or len(graph_rows) != len(settings['case_ids'])
                or {row['case_id'] for row in graph_rows} != set(settings['case_ids'])):
            raise ValueError('Actual P1 graph collection incomplete')
        counts['main'] += len(data)
        for p in (comparison/'manifest.json', comparison/'observations.jsonl',
                  base/'graph/model_graph_manifest.json', base/'graph/production_rows.jsonl'):
            pin(p)
        ablation = folder / ('ablation_'+cohort)
        manifest = read(ablation/'manifest.json')
        completed = manifest.get('completed_profiles', [])
        if (manifest.get('status') != 'COLLECTED_PENDING_PAIRED_EVALUATION'
                or {item['configuration_id'] for item in completed} != set(PROFILE_MODULE)
                or len(completed) != len(PROFILE_MODULE)):
            raise ValueError('Ablation collection incomplete')
        for name in PROFILE_MODULE:
            raw = ablation/name/'production_rows.jsonl'
            data = verify_observations(raw, settings['case_ids'], name)
            record = next(item for item in completed if item['configuration_id'] == name)
            if record['raw_sha256'] != sha(raw):
                raise ValueError('Ablation raw changed')
            counts['ablation'] += len(data)
            pin(raw)
        pin(ablation/'manifest.json')
    fault = folder/'legacy18/expanded_faults'
    manifest = read(fault/'manifest.json')
    data = rows(fault/'rows.jsonl')
    contract, _, _ = load_contract(path(config['faults']))
    membership(data, [item['case_id'] for item in contract['cases']], ('B4', 'P0', 'H'))
    if (manifest.get('status') != 'COMPLETED_CONTROLLED_DIAGNOSTICS'
            or manifest.get('rows_sha256') != sha(fault/'rows.jsonl')
            or manifest.get('contract_manifest_sha256') != sha(path(config['faults'])/'manifest.json')):
        raise ValueError('Fault collection/hash gate failed')
    counts['fault_recovery'] = len(data)
    cases = {item['case_id']: item for item in contract['cases']}
    for row in data:
        directory = path(fault/row['case_id'])
        raw = directory/(row['method']+'.json')
        if (not directory.is_relative_to(fault) or read(raw) != row
                or read(directory/'input.json') != cases[row['case_id']]
                or sha(directory/'review.json') != row['review_artifact_sha256']):
            raise ValueError('Fault raw artifact changed')
        pin(raw); pin(directory/'input.json'); pin(directory/'review.json')
    pin(fault/'manifest.json'); pin(fault/'rows.jsonl')
    appendix = folder/'rq1_appendix16/comparison'
    manifest = read(appendix/'manifest.json')
    data = rows(appendix/'observations.jsonl')
    membership(data, config['cohorts']['appendix16']['case_ids'], ('B1', 'B2'))
    _raw(appendix, data)
    for row in data: pin(appendix/row['raw_artifact_path'])
    if (manifest.get('status') != 'COLLECTED_PENDING_RQ1_ANNOTATION'
            or manifest.get('observations_sha256') != sha(appendix/'observations.jsonl')):
        raise ValueError('Appendix collection gate failed')
    counts['rq1_appendix'] = len(data)
    pin(appendix/'manifest.json'); pin(appendix/'observations.jsonl')
    diagnostics = folder/'legacy18/rq3_diagnostics'
    summary = read(diagnostics/'summary.json')
    if summary.get('status') != 'COMPLETED' or summary.get('observations') != 8 or summary.get('sources_unchanged') is not True:
        raise ValueError('Separate SQL diagnostic gate failed')
    pin(diagnostics/'summary.json'); pin(diagnostics/'observations.json')
    if counts != EXPECTED:
        raise ValueError('Full 757 observation contract mismatch')
    return dict(counts=counts, total_observations=sum(counts.values()), sql_diagnostics=8, artifact_hashes=pins)


def validate_k1_review(k1, review_path, collection):
    """Require an explicit raw-bound engineering review, never human scoring.

    Collection completion alone cannot start K5. A reviewer must inspect the
    new K1 implementation failures and retain residual model failures. This
    receipt is an engineering sign-off, not proof of semantic correctness.
    """
    k1, review_path = path(k1), path(review_path)
    if not review_path.is_relative_to(k1.parent):
        raise ValueError('K1 engineering review must be inside this study directory')
    initial_review_hash = sha(review_path)
    review = read(review_path)
    expected_fingerprint = hashlib.sha256(json.dumps(collection['artifact_hashes'],
        sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    if (review.get('version') != 'k1_engineering_review.v1'
            or review.get('status') != 'APPROVED_FOR_K5'
            or path(review.get('k1_run', '')) != k1
            or review.get('k1_contract_sha256') != sha(k1/'contract.json')
            or review.get('collection_artifacts_sha256') != expected_fingerprint
            or review.get('scope') != 'IMPLEMENTATION_AND_RAW_INTEGRITY_NOT_HUMAN_ACCURACY'
            or review.get('human_accuracy_measured') is not False
            or review.get('holdout_read') is not False
            or review.get('blocking_implementation_defects') != []):
        raise ValueError('New K1 requires an exact raw-bound engineering review before K5')
    findings = review.get('findings')
    if not isinstance(findings, dict) or set(findings) != {'response_format', 'review_consistency', 'spatial_tool_contract'}:
        raise ValueError('All three repaired failure families require review')
    evidence = []
    for finding in findings.values():
        if (finding.get('disposition') not in {'VERIFIED', 'RESIDUAL_MODEL_LIMITATION_RECORDED'}
                or not isinstance(finding.get('notes'), str) or not finding['notes'].strip()
                or not isinstance(finding.get('evidence'), list) or not finding['evidence']):
            raise ValueError('Reviewed failure family needs explicit disposition and evidence')
        for entry in finding['evidence']:
            artifact = path(entry['path'])
            if not artifact.is_relative_to(k1.parent) or sha(artifact) != entry['sha256']:
                raise ValueError('K1 engineering review evidence changed or outside this study')
            evidence.append(artifact)
    if not isinstance(review.get('remaining_limitations'), list):
        raise ValueError('Remaining model and measurement limitations must be explicit')
    if sha(review_path) != initial_review_hash:
        raise ValueError('K1 engineering review changed during validation')
    return [review_path, *evidence]


def require_reviewed_k1(config):
    """Revalidate the engineering gate at execution, not only preparation."""
    binding = config.get('k1_engineering_review')
    if not isinstance(binding, dict) or binding.get('scope') != 'IMPLEMENTATION_AND_RAW_INTEGRITY_NOT_HUMAN_ACCURACY':
        raise ValueError('K5 execution requires the pinned new K1 engineering review')
    review_path = path(binding['path'])
    if (binding.get('sha256') != sha(review_path)
            or config.get('frozen_hashes', {}).get(str(review_path)) != binding['sha256']):
        raise ValueError('K1 engineering review is missing from the frozen contract or changed')
    collection = verify_collection(path(config['k1']), config)
    verified = validate_k1_review(config['k1'], review_path, collection)
    for artifact in verified:
        if config['frozen_hashes'].get(str(artifact)) != sha(artifact):
            raise ValueError('Reviewed K1 evidence is not frozen at the verified bytes')
    return collection


def prepare(k1, output, review_path=None):
    k1, output = path(k1), path(output)
    if output.exists() or output.is_relative_to(k1):
        raise FileExistsError('Fresh separate repeat directory required')
    if read(k1/'status.json').get('status') != 'COLLECTED_PENDING_RAW_ANNOTATION_AND_REPORT':
        raise ValueError('Completed new K1 collection required before K5 preparation')
    k1_contract=read(k1/'contract.json')
    if (k1_contract.get('version')!='priority_full_development_k1.v1'
            or read(k1/'status.json').get('contract_sha256')!=sha(k1/'contract.json')):
        raise ValueError('Explicit new priority K1 contract required; legacy fixed faults are not reused')
    check_frozen(k1_contract)
    config = dict(version=VERSION, k1=str(k1), repeats=5, k1_included=False,
        mode='FULL_RQ', expected_per_repeat=EXPECTED, expected_total=3785,
        expected_primary=1480, separate_sql_diagnostics=40, cohorts={}, faults=str(path(k1_contract['faults'])),
        measurement_contract=str(path(k1_contract['measurement_contract'])), rq3_contract=str(path(k1_contract['rq3_contract'])),
        fixed_seed_policy='Original frozen seed/options unchanged; five fresh processes, no claim of independent random seeds',
        schedule='Serial repeat then legacy18/new19/appendix/fault/ablation, fixed-order confounding disclosed',
        holdout_read=False, human_accuracy_measured=False, scientific_completion=False)
    files = [Path(__file__), k1/'status.json',k1/'contract.json',path(config['measurement_contract']), NEW/'manifest.json']
    files += [path(filename) for filename in k1_contract['frozen_hashes']]
    generation_condition = None
    for name, relative, benchmark, size in (
            ('legacy18', 'legacy18', OLD, 18), ('new19', 'new19', NEW/'inputs', 19),
            ('appendix16', 'rq1_appendix16', NEW/'appendix_rq1_16/inputs', 16)):
        p = k1/relative/'profiles'
        baseline, model = read(p/'baseline_profile.json'), read(p/'model_profile.json')
        snapshot = path(model['snapshot_manifest']['path'])
        inputs = p/'common_inputs.jsonl'
        ids = [row['case_id'] for row in rows(inputs)]
        if len(ids) != size or len(set(ids)) != size:
            raise ValueError('Fixed development cohort mismatch')
        if (baseline.get('contains_gold_answers') is not False or model.get('contains_gold_answers') is not False
                or baseline['snapshot_manifest']['sha256'] != sha(snapshot)
                or model['snapshot_manifest']['sha256'] != sha(snapshot)
                or model['model_digests'].get(baseline['model']) != baseline['model_digest']):
            raise ValueError('Answer-free model/snapshot identity mismatch')
        condition = {key:baseline[key] for key in ('model','model_digest','temperature','seed','context_tokens','generation_budget_per_condition')}
        condition['model_digests'] = model['model_digests']
        if generation_condition is None: generation_condition = condition
        elif condition != generation_condition: raise ValueError('Generation conditions differ across development cohorts')
        config['cohorts'][name] = dict(case_ids=ids, baseline_profile=str(p/'baseline_profile.json'),
            model_profile=str(p/'model_profile.json'), snapshot=str(snapshot), inputs=str(inputs), benchmark=str(benchmark))
        files += [p/'baseline_profile.json', p/'model_profile.json', inputs, snapshot]
        files += [item for item in path(benchmark).rglob('*') if item.is_file()]
    if config['cohorts']!=k1_contract['cohorts']:
        raise ValueError('K5 cohort paths/inputs must exactly retain the actual K1 contract')
    files += [item for base in (path(config['faults']), path(config['rq3_contract'])) for item in base.rglob('*') if item.is_file()]
    prerequisite = verify_collection(k1, config)
    reviewed = validate_k1_review(k1, review_path or k1/'k5_readiness_review.json', prerequisite)
    files += reviewed
    config['k1_engineering_review'] = {'path': str(reviewed[0]), 'sha256': sha(reviewed[0]),
        'scope': 'IMPLEMENTATION_AND_RAW_INTEGRITY_NOT_HUMAN_ACCURACY'}
    config['frozen_hashes'] = {str(path(p)):sha(p) for p in files}
    config['k1_artifact_hashes'] = prerequisite['artifact_hashes']
    check_frozen(config)
    require_reviewed_k1(config)
    output.mkdir(parents=True)
    write(output/'contract.json', config)
    write(output/'status.json', dict(status='PREPARED_NOT_EXECUTED', contract_sha256=sha(output/'contract.json'),
        completed_repeats=[], scientific_completion=False))
    return config


def check_frozen(config):
    from .binding_snapshot import verify_files
    for filename, expected in {**config['frozen_hashes'], **config.get('k1_artifact_hashes',{})}.items():
        if sha(filename) != expected:
            raise ValueError('Frozen condition or preserved K1 artifact changed: '+filename)
    for cohort in config['cohorts'].values():
        snapshot = path(cohort['snapshot'])
        verify_files(read(snapshot), snapshot.parent)


def stages(config, destination):
    """Fixed public runner commands only; no arbitrary shell/program in contract."""
    destination = path(destination)
    result = []
    def add(name, module, *args):
        result.append((name, 'research.marine_geollm_scie.runners.'+module, list(map(str,args))))
    for name in ('legacy18', 'new19'):
        c = config['cohorts'][name]; out = destination/name
        add(name+'_graph', 'launch_model_graph', '--snapshot',c['snapshot'],'--profile',c['model_profile'],
            '--benchmark',c['inputs'],'--output',out/'graph')
        add(name+'_comparison','eight_method_runner','--profile',c['baseline_profile'],'--benchmark',c['benchmark'],
            '--inputs',c['inputs'],'--p1-rows',out/'graph/production_rows.jsonl','--output',out/'comparison','--execute')
        if name == 'legacy18':
            add('legacy18_machine_report','report_eight','--run-dir',out/'comparison','--benchmark',c['benchmark'],'--output',out/'base_report')
        else:
            add('new19_machine_report','report_new20_methods','--run',out/'comparison','--contract',NEW,'--output',out/'machine_report')
    c = config['cohorts']['appendix16']
    add('appendix16','supplemental_rq1_runner','--profile',c['baseline_profile'],'--benchmark',c['benchmark'],
        '--inputs',c['inputs'],'--output',destination/'rq1_appendix16/comparison','--execute')
    c = config['cohorts']['legacy18']
    add('faults','expanded_fault_runner','--contract-dir',config['faults'],'--profile',c['baseline_profile'],
        '--benchmark',c['benchmark'],'--output',destination/'legacy18/expanded_faults','--execute')
    add('fault_report','expanded_fault_runner','--contract-dir',config['faults'],
        '--report-run',destination/'legacy18/expanded_faults','--output',destination/'legacy18/expanded_report')
    for name in ('legacy18','new19'):
        c = config['cohorts'][name]
        gold = OLD/'manifest.json' if name == 'legacy18' else NEW/'manifest.json'
        add('ablation_'+name,'controlled_ablation','--base-profile',c['model_profile'],'--snapshot',c['snapshot'],
            '--benchmark',c['inputs'],'--output',destination/('ablation_'+name),'--gold-sha256',sha(gold),
            '--evaluation-contract-sha256',sha(config['measurement_contract']),
            '--budget-sha256',sha(c['model_profile']),'--execute')
    add('sql_diagnostics','rq3_execution_faults','--contract',config['rq3_contract'],
        '--output',destination/'legacy18/rq3_diagnostics')
    return result


def collect_once(config, destination, stage_runner):
    """Shared K1/K5 stage engine. Caller owns exclusive locks and child lifecycle.

    stage_runner(name, module, args) must raise on any nonzero child exit; this
    function verifies complete actual artifacts independently after all stages.
    A new K1 may supply no k1_artifact_hashes; K5 includes the preserved K1 pins.
    """
    destination=path(destination)
    for name,module,args in stages(config,destination):
        check_frozen(config)
        stage_runner(name,module,args)
        check_frozen(config)
    gate=verify_collection(destination,config)
    write(destination/'collection_gate.json',gate)
    return gate


def aggregate(output, config):
    """Repetition variability of observed outputs, not human semantic accuracy."""
    output = path(output)
    verified = [verify_collection(output/f'repeat_{i+1}',config) for i in range(5)]
    groups = {}
    for i in range(5):
        for cohort in ('legacy18','new19'):
            for row in rows(output/f'repeat_{i+1}'/cohort/'comparison/observations.jsonl'):
                group = groups.setdefault((cohort,row['case_id'],row['method']),[])
                group.append(dict(repeat=i+1,status=row.get('status'),
                    answer_sha256=hashlib.sha256(json.dumps(row.get('emitted_answer'),sort_keys=True,ensure_ascii=False).encode()).hexdigest(),
                    raw_artifact_sha256=row['raw_artifact_sha256']))
    if len(groups) != 296 or any(len(group) != 5 for group in groups.values()):
        raise ValueError('Five full matched main repetitions required')
    result = dict(version=VERSION, expected_total=3785, observed_total=sum(v['total_observations'] for v in verified),
        main_observations=1480, fault_recovery_observations=1035, ablation_observations=1110,
        appendix_observations=160, sql_diagnostics=40, repeats=verified,
        repeat_variability=[dict(cohort=k[0],case_id=k[1],method=k[2],
            distinct_answers=len({r['answer_sha256'] for r in value}),statuses=dict(Counter(r['status'] for r in value)),
            observations=value) for k,value in sorted(groups.items())],
        accuracy=None, scientific_completion=False, human_accuracy_measured=False,
        required_next=['Fresh RQ1 raw-answer annotation for every repeated B1/B2 answer',
            'Raw-linked outcome/evidence grading and paired cluster CI across cases, not independent repeat pooling',
            'Actual independent human labels; no K1 labels copied to changed K5 answers'],
        limitations=['Identical options/seeds, not five independent random seed conditions',
            'Fixed serial order and cache/time effects remain', 'Output variability does not measure correctness'])
    write(output/'repeat_collection_summary.json',result)
    return result


def execute(output):
    output=path(output); config=read(output/'contract.json'); status=read(output/'status.json')
    if (config.get('version') != VERSION or config.get('repeats') != 5
            or config.get('expected_per_repeat') != EXPECTED or config.get('k1_included') is not False):
        raise ValueError('Frozen full K5 contract required')
    if status.get('status') != 'PREPARED_NOT_EXECUTED' or sha(output/'contract.json') != status['contract_sha256']:
        raise ValueError('No resume/reuse or changed contract')
    check_frozen(config)
    require_reviewed_k1(config)
    locks=[]
    try:
        for name in ('rq_complete_active.lock','eight_comparison_active.lock','scie_repeat_active.lock'):
            lock=ROOT/'outputs'/name
            with lock.open('x',encoding='utf8') as stream:
                json.dump(dict(pid=os.getpid(),output=str(output),kind=VERSION),stream)
            locks.append(lock)
    except BaseException:
        for lock in locks: lock.unlink()
        raise
    status.update(pid=os.getpid(),status='RUNNING')
    def save():
        status['updated_at']=datetime.now(timezone.utc).isoformat(); write(output/'status.json',status)
    try:
        from .repeat_experiment import require_no_active_research, require_models
        require_no_active_research()
        for i in range(5):
            destination=output/f'repeat_{i+1}'; destination.mkdir(exist_ok=False)
            def stage_runner(name,module,args):
                if (output/'STOP_AFTER_STAGE').exists(): raise InterruptedError('Requested stop at stage boundary')
                require_models(read(config['cohorts']['legacy18']['model_profile'])['model_digests'])
                status.update(stage=name,repeat=i+1); save()
                with (destination/(name+'.log')).open('xb') as log:
                    child=subprocess.Popen([sys.executable,'-u','-X','utf8','-m',module,*args],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
                    status['child_pid']=child.pid;save();code=child.wait()
                status['last_child_pid']=child.pid;status['child_pid']=None;save()
                if code: raise RuntimeError('Stage failed and preserved: '+name)
                require_models(read(config['cohorts']['legacy18']['model_profile'])['model_digests'])
            collect_once(config,destination,stage_runner)
            status['completed_repeats'].append(i+1);save()
        aggregate(output,config)
        check_frozen(config)
        status.update(status='COLLECTED_PENDING_FRESH_ANNOTATION_AND_PAIRED_REPORT',scientific_completion=False,lock_retained=False);save()
        for lock in locks: lock.unlink()
    except BaseException as exc:
        status.update(status='STOPPED_PRESERVED_REQUIRES_REVIEW',error_type=type(exc).__name__,
            error=str(exc),lock_retained=True,automatic_restart_allowed=False);save();raise
    return status


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--k1');parser.add_argument('--output',required=True)
    parser.add_argument('--k1-review', help='Raw-bound engineering sign-off for this new K1')
    parser.add_argument('--execute',action='store_true')
    args=parser.parse_args()
    if args.k1: prepare(args.k1,args.output,args.k1_review)
    if args.execute: execute(args.output)
    elif not args.k1: parser.error('--k1 is required for offline preparation')
