"""Offline diagnosis of preserved development outputs; never rescore old runs.

No model/DB execution, no GOLD/Oracle inputs to admission, no holdout access.
Writes a new diagnostic folder
only, pins every old file read, and distinguishes admission replay from efficacy.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from .eight_fault_recovery import recovery_admission
from .ablation_profiles import PROFILE_MODULE
from ..evaluation.ablation_identifiability import paired_intervention_coverage


def audit(run, output):
    run, output = Path(run).resolve(), Path(output).resolve()
    if 'holdout' in str(run).lower() or 'holdout' in str(output).lower():
        raise ValueError('Holdout is forbidden in development diagnosis')
    if output.exists():
        raise FileExistsError('Fresh diagnostic output required')
    if output == run or run in output.parents:
        raise ValueError('Diagnosis output must be outside the preserved run')
    pins = {}
    def read(path, lines=False):
        data = path.read_bytes()
        pins[str(path.resolve())] = hashlib.sha256(data).hexdigest()
        return [json.loads(line) for line in data.decode('utf8').splitlines() if line.strip()] if lines else json.loads(data)
    replay = []
    rows = read(run/'legacy18/expanded_faults/rows.jsonl', True)
    for row in rows:
        if row['method'] != 'H' or row.get('recovery_attempted') is not True:
            continue
        original = read(run/'legacy18/expanded_faults'/row['case_id']/'input.json')
        verdict = recovery_admission('H', original['plan'], row['recovered_plan'],
            query=original['query'], spatial_context=original['spatial_context'])
        replay.append({'case_id': row['case_id'], 'old_semantic_preservation': row['semantic_preservation'],
                       'old_recovery_success': row['recovery_success'], 'new_admission_replay': verdict,
                       'new_execution_observed': False})
    coverage = {}
    for cohort in ('ablation_legacy18', 'ablation_new19'):
        reference = read(run/cohort/'full_p1/production_rows.jsonl', True)
        coverage[cohort] = {}
        for profile, component in PROFILE_MODULE.items():
            if component is None:
                continue
            observed = read(run/cohort/profile/'production_rows.jsonl', True)
            coverage[cohort][profile] = paired_intervention_coverage(reference, observed, component)
    for path, expected in pins.items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != expected:
            raise ValueError('Original artifact changed during diagnosis')
    result = {'mode': 'POST_HOC_OFFLINE_DIAGNOSIS_NOT_NEW_EXPERIMENT',
              'recovery_admission_replay': replay, 'paired_ablation_identifiability': coverage,
              'preserved_input_sha256': pins, 'old_artifacts_unchanged': True,
              'model_calls': 0, 'database_calls': 0, 'holdout_used': False,
              'corrected_performance_claim': None,
              'implementation_sha256': {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in (
                  Path(__file__), Path(__file__).with_name('recovery_semantics.py'),
                  Path(__file__).with_name('eight_fault_recovery.py'),
                  Path(__file__).parents[1]/'evaluation/ablation_identifiability.py')},
              'limitations': ['New gates are replayed on old proposals, not new model responses.',
                              'Old ablation FC-binding coupling is not repaired retroactively.',
                              'A new source/model/input freeze and complete run are required.']}
    output.mkdir(parents=True)
    (output/'diagnostic.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    result = audit(args.run, args.output)
    replay = result['recovery_admission_replay']
    print(json.dumps({'proposals': len(replay), 'admitted': sum(r['new_admission_replay']['allowed'] for r in replay),
                      'old_artifacts_unchanged': result['old_artifacts_unchanged']}, ensure_ascii=False))
