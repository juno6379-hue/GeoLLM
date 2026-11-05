"""Fresh six-profile production graph runs, under the existing isolated launcher.

Preparation is offline. --execute is an explicit root-runner action and invokes
the same launch_model_graph used by P1, sequentially, with no old output reuse.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path

from .ablation_profiles import PROFILE_MODULE, configuration
from ..evaluation.ablation_identifiability import paired_intervention_coverage


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rows(path):
    return [json.loads(line) for line in Path(path).read_text(encoding='utf-8').splitlines() if line.strip()]


def prepare(base_profile, snapshot, benchmark, output, *, gold_sha256,
            evaluation_contract_sha256, budget_sha256):
    out = Path(output).resolve()
    if out.exists():
        raise FileExistsError('Fresh ablation directory required')
    benchmark = Path(benchmark).resolve()
    if 'holdout' in str(benchmark).lower():
        raise ValueError('Holdout is not authorized for development ablations')
    cases = rows(benchmark)
    ids = [row['case_id'] for row in cases]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError('Unique, nonempty development cases required')
    model = json.loads(Path(base_profile).read_text(encoding='utf-8'))
    if model.get('ablation') is not None:
        raise ValueError('Base profile must be Full P1 without prior ablation overrides')
    for value in (gold_sha256, evaluation_contract_sha256, budget_sha256):
        if len(value) != 64 or any(c not in '0123456789abcdef' for c in value):
            raise ValueError('Explicit frozen SHA256 required')
    frozen = {'benchmark_sha256': digest(benchmark), 'gold_sha256': gold_sha256,
              'snapshot_sha256': digest(snapshot), 'budget_sha256': budget_sha256,
              'evaluation_contract_sha256': evaluation_contract_sha256,
              'model_digest': model['model_digests']['qwen2.5:1.5b']}
    out.mkdir(parents=True)
    profiles = {}
    for name in PROFILE_MODULE:
        profile = copy.deepcopy(model)
        profile['ablation'] = {**configuration(name), **frozen}
        path = out / (name + '.json')
        path.write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding='utf-8')
        profiles[name] = {'path': str(path), 'sha256': digest(path)}
    manifest = {'version': 'controlled_production_graph_ablation.v1', 'status': 'PREPARED_NOT_EXECUTED',
                'case_ids': ids, 'observations_expected': len(ids) * len(PROFILE_MODULE),
                'benchmark': str(benchmark), 'snapshot': str(Path(snapshot).resolve()),
                'base_profile_sha256': digest(base_profile), 'frozen': frozen, 'profiles': profiles,
                'reuse_previous_observations': False}
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    return manifest


def verify_observations(raw, expected_ids, name):
    observations = rows(raw)
    if len(observations) != len(expected_ids) or {r['case_id'] for r in observations} != set(expected_ids):
        raise RuntimeError('Ablation observation membership mismatch: ' + name)
    for row in observations:
        receipt = row.get('ablation_receipt') or {}
        if (receipt.get('configuration_id') != name or receipt.get('case_id') != row['case_id']
                or receipt.get('instrumentation_complete') is not True or receipt.get('leak_free') is not True):
            raise RuntimeError('Missing/incomplete/leaking ablation receipt: ' + name + '/' + row['case_id'])
        if not receipt.get('module_receipts'):
            raise RuntimeError('Ablation hooks were not installed')
    return observations


def execute(output, *, launcher=None):
    if launcher is None:
        from .launch_model_graph import main as launcher
    out = Path(output).resolve()
    manifest_path = out / 'manifest.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    if manifest['status'] != 'PREPARED_NOT_EXECUTED':
        raise ValueError('No reuse/resume: prepare a fresh ablation run')
    def save():
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    manifest['status'] = 'RUNNING'; manifest['completed_profiles'] = []
    manifest['paired_intervention_coverage'] = {}
    reference_observations = None
    save()
    try:
        for name, item in manifest['profiles'].items():
            if digest(item['path']) != item['sha256'] or digest(manifest['benchmark']) != manifest['frozen']['benchmark_sha256']:
                raise RuntimeError('Frozen ablation inputs changed')
            if digest(manifest['snapshot']) != manifest['frozen']['snapshot_sha256']:
                raise RuntimeError('Frozen ablation snapshot changed')
            destination = out / name
            if destination.exists():
                raise FileExistsError('Fresh profile output required')
            manifest['current_profile'] = name; save()
            launcher(str(destination), manifest['snapshot'], item['path'], manifest['benchmark'])
            observations = verify_observations(destination / 'production_rows.jsonl', manifest['case_ids'], name)
            graph_manifest = json.loads((destination / 'model_graph_manifest.json').read_text(encoding='utf-8'))
            if graph_manifest.get('worker_status') != 'EXECUTION_OBSERVED' or graph_manifest.get('source_unchanged_after') is not True:
                raise RuntimeError('Underlying production graph completion gate failed')
            hashes = graph_manifest.get('source_hashes')
            if not hashes:
                raise RuntimeError('Missing production source identity')
            if not manifest.get('common_source_hashes'):
                manifest['common_source_hashes'] = hashes
            elif hashes != manifest['common_source_hashes']:
                raise RuntimeError('Production source changed between ablation profiles')
            if name == 'full_p1':
                reference_observations = observations
            else:
                if reference_observations is None:
                    raise RuntimeError('Full reference profile must be collected first')
                manifest['paired_intervention_coverage'][name] = paired_intervention_coverage(
                    reference_observations, observations, PROFILE_MODULE[name])
            manifest['completed_profiles'].append({'configuration_id': name, 'observations': len(observations),
                'raw_sha256': digest(destination / 'production_rows.jsonl'),
                'graph_manifest_sha256': digest(destination / 'model_graph_manifest.json'),
                'disabled_hook_not_reached': sum(not x['ablation_receipt']['disabled_component_reached'] for x in observations) if name != 'full_p1' else None})
            save()
        manifest['component_effect_evaluation_ready'] = all(
            x['effect_evaluation_ready'] for x in manifest['paired_intervention_coverage'].values())
        manifest['unidentified_components'] = [PROFILE_MODULE[name] for name, item in
            manifest['paired_intervention_coverage'].items() if not item['effect_evaluation_ready']]
        manifest['status'] = 'COLLECTED_PENDING_PAIRED_EVALUATION'; save()
    except Exception as exc:
        manifest.update(status='FAILED_PRESERVED', error_type=type(exc).__name__, error=str(exc)); save()
        raise
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--base-profile', required=True)
    parser.add_argument('--snapshot', required=True)
    parser.add_argument('--benchmark', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--gold-sha256', required=True)
    parser.add_argument('--evaluation-contract-sha256', required=True)
    parser.add_argument('--budget-sha256', required=True)
    parser.add_argument('--execute', action='store_true')
    args = vars(parser.parse_args()); run = args.pop('execute')
    prepare(**args)
    if run:
        execute(args['output'])
