import hashlib
import json

import pytest

from research.marine_geollm_scie.runners import repeat_priority_study as runner


def write_engineering_review(run, collection, evidence):
    """Real receipt/file hashes; this helper never mocks the review gate."""
    contract = run/'contract.json'
    review = {'version': 'k1_engineering_review.v1', 'status': 'APPROVED_FOR_K5',
        'k1_run': str(run), 'k1_contract_sha256': runner.sha(contract),
        'collection_artifacts_sha256': hashlib.sha256(json.dumps(collection['artifact_hashes'],
            sort_keys=True, separators=(',', ':')).encode()).hexdigest(),
        'scope': 'IMPLEMENTATION_AND_RAW_INTEGRITY_NOT_HUMAN_ACCURACY',
        'human_accuracy_measured': False, 'holdout_read': False,
        'blocking_implementation_defects': [], 'remaining_limitations': ['Human scoring pending'],
        'findings': {name: {'disposition': 'RESIDUAL_MODEL_LIMITATION_RECORDED',
            'notes': 'Known model failures retained, no implementation blocker.',
            'evidence': [{'path': str(evidence), 'sha256': runner.sha(evidence)}]}
            for name in ('response_format', 'review_consistency', 'spatial_tool_contract')}}
    destination = run/'k5_readiness_review.json'
    destination.write_text(json.dumps(review))
    return destination, review


def packet(tmp_path):
    run = tmp_path/'k1'; run.mkdir()
    contract = run/'contract.json'; contract.write_text('{}')
    evidence = run/'audit.json'; evidence.write_text('{"model_failures_retained": true}')
    collection = {'artifact_hashes': {str(evidence): runner.sha(evidence)}}
    destination, review = write_engineering_review(run, collection, evidence)
    return run, destination, collection, review, evidence


def test_collection_without_review_cannot_start_k5(tmp_path):
    run, review, collection, _, _ = packet(tmp_path)
    review.unlink()
    with pytest.raises(FileNotFoundError): runner.validate_k1_review(run, review, collection)


def test_explicit_review_retains_residual_model_failures(tmp_path):
    run, review, collection, _, evidence = packet(tmp_path)
    pins = runner.validate_k1_review(run, review, collection)
    assert pins[0] == review and evidence in pins


@pytest.mark.parametrize('field,value', [
    ('status', 'DRAFT'), ('k1_contract_sha256', 'old'),
    ('collection_artifacts_sha256', 'old'), ('blocking_implementation_defects', ['BUG']),
    ('human_accuracy_measured', True), ('holdout_read', True), ('findings', {})])
def test_wrong_run_unreviewed_or_blocking_findings_rejected(tmp_path, field, value):
    run, destination, collection, review, _ = packet(tmp_path)
    review[field] = value; destination.write_text(json.dumps(review))
    with pytest.raises(ValueError): runner.validate_k1_review(run, destination, collection)


def test_modified_review_evidence_rejected(tmp_path):
    run, destination, collection, _, evidence = packet(tmp_path)
    evidence.write_text('changed after review')
    with pytest.raises(ValueError, match='evidence changed'):
        runner.validate_k1_review(run, destination, collection)


def prepared_execute_packet(tmp_path, monkeypatch):
    """Synthetic collection only; real frozen hashes and real review gate."""
    run, review_path, collection, review, evidence = packet(tmp_path)
    config = {'version': runner.VERSION, 'repeats': 5, 'expected_per_repeat': runner.EXPECTED,
              'k1_included': False, 'cohorts': {}, 'k1': str(run),
              'k1_artifact_hashes': collection['artifact_hashes'],
              'k1_engineering_review': {'path': str(review_path), 'sha256': runner.sha(review_path),
                                       'scope': review['scope']},
              'frozen_hashes': {str(path): runner.sha(path)
                                for path in (review_path, evidence, run/'contract.json')}}
    out = tmp_path/'k5'; out.mkdir()
    (tmp_path/'outputs').mkdir()
    monkeypatch.setattr(runner, 'ROOT', tmp_path)

    def verified_collection(k1, _):
        assert k1 == run
        return {'artifact_hashes': {str(evidence): runner.sha(evidence)}}

    monkeypatch.setattr(runner, 'verify_collection', verified_collection)
    return out, config, review_path, evidence


def write_prepared(out, config):
    runner.write(out/'contract.json', config)
    runner.write(out/'status.json', {'status': 'PREPARED_NOT_EXECUTED',
        'contract_sha256': runner.sha(out/'contract.json'), 'completed_repeats': []})


@pytest.mark.parametrize('mutation', ['missing_binding', 'missing_frozen_pin', 'review_changed',
                                     'rehashed_draft_review', 'rehashed_wrong_run_review',
                                     'rehashed_changed_evidence'])
def test_execute_rejects_unreviewed_or_tampered_prepared_contract_before_locks(tmp_path, monkeypatch, mutation):
    out, config, review_path, evidence = prepared_execute_packet(tmp_path, monkeypatch)
    if mutation == 'missing_binding':
        del config['k1_engineering_review']
    elif mutation == 'missing_frozen_pin':
        del config['frozen_hashes'][str(review_path)]
    elif mutation == 'review_changed':
        review_path.write_text('{}')
    elif mutation in {'rehashed_draft_review', 'rehashed_wrong_run_review'}:
        review = runner.read(review_path)
        if mutation == 'rehashed_draft_review':
            review['status'] = 'DRAFT'
        else:
            review['k1_run'] = str(tmp_path/'different_k1')
        runner.write(review_path, review)
        config['frozen_hashes'][str(review_path)] = runner.sha(review_path)
        config['k1_engineering_review']['sha256'] = runner.sha(review_path)
    elif mutation == 'rehashed_changed_evidence':
        evidence.write_text('{"changed_after_review": true}')
        config['frozen_hashes'][str(evidence)] = runner.sha(evidence)
        config['k1_artifact_hashes'][str(evidence)] = runner.sha(evidence)
    write_prepared(out, config)
    monkeypatch.setattr(runner.subprocess, 'Popen', lambda *a, **kw: pytest.fail('No child may start'))
    with pytest.raises(ValueError):
        runner.execute(out)
    assert not list((tmp_path/'outputs').iterdir())
    assert runner.read(out/'status.json')['status'] == 'PREPARED_NOT_EXECUTED'
    assert not (out/'repeat_1').exists()


def test_rehashed_audit_change_cannot_hide_behind_unchanged_raw_collection(tmp_path, monkeypatch):
    out, config, review_path, evidence = prepared_execute_packet(tmp_path, monkeypatch)
    run = tmp_path/'k1'
    raw = run/'actual_rows.jsonl'; raw.write_text('{"case_id":"fixture","status":"MODEL_ERROR"}\n')
    collection = {'artifact_hashes': {str(raw): runner.sha(raw)}}
    review_path, _ = write_engineering_review(run, collection, evidence)
    config['k1_artifact_hashes'] = collection['artifact_hashes']
    config['frozen_hashes'][str(raw)] = runner.sha(raw)
    config['frozen_hashes'][str(review_path)] = runner.sha(review_path)
    config['k1_engineering_review']['sha256'] = runner.sha(review_path)
    monkeypatch.setattr(runner, 'verify_collection', lambda *_: collection)
    # Simulate an audit being changed and freshly pinned after review, while all
    # original model raw files remain unchanged. The receipt must still fail.
    evidence.write_text('{"changed_after_review": true}')
    config['frozen_hashes'][str(evidence)] = runner.sha(evidence)
    write_prepared(out, config)
    monkeypatch.setattr(runner.subprocess, 'Popen', lambda *a, **kw: pytest.fail('No child may start'))
    with pytest.raises(ValueError, match='evidence changed'):
        runner.execute(out)
    assert not list((tmp_path/'outputs').iterdir())


def test_reviewed_execution_reaches_stage_boundary_without_model_or_db(tmp_path, monkeypatch):
    from research.marine_geollm_scie.runners import repeat_experiment
    out, config, _, _ = prepared_execute_packet(tmp_path, monkeypatch)
    write_prepared(out, config)
    monkeypatch.setattr(repeat_experiment, 'require_no_active_research', lambda: None)
    monkeypatch.setattr(runner.subprocess, 'Popen', lambda *a, **kw: pytest.fail('No child may start'))

    def stop_before_stage(*_):
        raise RuntimeError('synthetic stage boundary after real review gate')

    monkeypatch.setattr(runner, 'stages', stop_before_stage)
    with pytest.raises(RuntimeError, match='synthetic stage boundary'):
        runner.execute(out)
    assert runner.read(out/'status.json')['status'] == 'STOPPED_PRESERVED_REQUIRES_REVIEW'
    assert len(list((tmp_path/'outputs').glob('*.lock'))) == 3


def test_review_file_outside_new_study_rejected_before_read(tmp_path, monkeypatch):
    study = tmp_path/'study'; study.mkdir()
    run, _, collection, _, _ = packet(study)
    outside = tmp_path/'must_not_read_review.json'
    original_read = runner.read

    def guarded_read(path):
        assert path != outside, 'Outside study receipt must not be opened'
        return original_read(path)

    monkeypatch.setattr(runner, 'read', guarded_read)
    with pytest.raises(ValueError, match='inside this study'):
        runner.validate_k1_review(run, outside, collection)


def test_review_change_during_evidence_validation_rejected(tmp_path, monkeypatch):
    run, review_path, collection, _, evidence = packet(tmp_path)
    original_sha = runner.sha
    mutated = False

    def mutate_review_when_evidence_is_checked(path):
        nonlocal mutated
        if path == evidence and not mutated:
            mutated = True
            review_path.write_text('{"status": "changed during check"}')
        return original_sha(path)

    monkeypatch.setattr(runner, 'sha', mutate_review_when_evidence_is_checked)
    with pytest.raises(ValueError, match='changed during validation'):
        runner.validate_k1_review(run, review_path, collection)
