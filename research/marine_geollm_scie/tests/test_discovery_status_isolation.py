"""Offline filesystem/launcher tests. No real DB, Docker, API or model calls."""
import hashlib
import json
import os
import socket
import stat
from pathlib import Path
from types import SimpleNamespace

import pytest

from research.marine_geollm_scie.runners import discovery_status_isolation as iso


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def denied(*args, **kwargs):
        raise AssertionError('Offline discovery isolation test forbids network')
    monkeypatch.setattr(socket.socket, 'connect', denied)


def fixture(tmp_path):
    root = tmp_path / 'workspace'
    graph = root / 'outputs/graph'
    graph.mkdir(parents=True)
    for relative in (*iso.STATUS_FILES, iso.TOUCH_FILE, *iso.NEIGHBOURS):
        (root / relative).write_bytes((json.dumps({'source': relative, 'unchanged': True}) + '\n').encode())
    out = root / 'research/marine_geollm_scie/runs/test_new_run/full_p1'
    out.mkdir(parents=True)
    return root, out


def guard(root, out, monkeypatch):
    monkeypatch.setenv('SCIE_MODEL_GRAPH', '1')
    monkeypatch.setenv('SCIE_DISCOVERY_STATUS_ISOLATION', '1')
    monkeypatch.setenv('SCIE_DISCOVERY_STATUS_RECEIPT_SHA256', iso.sha(out / iso.RECEIPT_NAME))
    return iso.install_discovery_status_touch_guard(workspace_root=root, output_root=out)


def test_exact_two_leaf_mounts_preserve_all_original_bytes(tmp_path):
    root, out = fixture(tmp_path)
    before = {p: p.read_bytes() for p in (root / 'outputs/graph').iterdir()}
    receipt = iso.prepare_discovery_status_isolation(root, out)
    args = iso.worker_mount_args(receipt)
    assert len(args) == 4 and args[::2] == ['--mount', '--mount']
    assert [a.split('target=')[1] for a in args[1::2]] == ['/work/' + p for p in iso.STATUS_FILES]
    assert all(iso.TOUCH_FILE not in a for a in args)
    for row in receipt['status_files']:
        assert Path(row['initial_copy']).read_bytes() == (root / row['relative_target']).read_bytes()
        Path(row['host_working_file']).write_text('{"derived":true}\n', encoding='utf-8')
    result = iso.verify_discovery_status_isolation(root, out, receipt)
    assert result['status'] == 'VERIFIED_ORIGINALS_UNCHANGED'
    assert {p: p.read_bytes() for p in before} == before


def test_readonly_verified_touch_is_explicit_noop_not_source_mutation(tmp_path, monkeypatch):
    root, out = fixture(tmp_path)
    receipt = iso.prepare_discovery_status_isolation(root, out)
    target = root / iso.TOUCH_FILE
    before = (target.read_bytes(), target.stat().st_mtime_ns)
    g = guard(root, out, monkeypatch)
    try:
        target.touch(exist_ok=True)
        assert (target.read_bytes(), target.stat().st_mtime_ns) == before
        other = out / 'unrelated_file'
        other.touch()
        assert other.is_file()  # No global unconditional touch no-op.
    finally:
        g.restore()
    events = [json.loads(s) for s in (out / iso.EVENTS_NAME).read_text().splitlines()]
    assert len(events) == 1 and events[0]['actual_os_touch'] is False
    assert events[0]['action'] == 'READONLY_METADATA_TOUCH_NOOP'
    assert iso.verify_discovery_status_isolation(root, out, receipt)['readonly_metadata_noops'] == 1


@pytest.mark.parametrize('kwargs', [{'exist_ok': False}, {'mode': 0o600}, {'mode': True}])
def test_nondefault_verified_touch_denied(tmp_path, monkeypatch, kwargs):
    root, out = fixture(tmp_path)
    iso.prepare_discovery_status_isolation(root, out)
    g = guard(root, out, monkeypatch)
    try:
        with pytest.raises(ValueError, match='exact default'):
            (root / iso.TOUCH_FILE).touch(**kwargs)
    finally:
        g.restore()


def test_verified_content_changed_after_install_denied(tmp_path, monkeypatch):
    root, out = fixture(tmp_path)
    iso.prepare_discovery_status_isolation(root, out)
    g = guard(root, out, monkeypatch)
    try:
        (root / iso.TOUCH_FILE).write_text('changed')
        with pytest.raises(RuntimeError, match='content changed'):
            (root / iso.TOUCH_FILE).touch(exist_ok=True)
    finally:
        g.restore()


def test_missing_verified_file_not_created(tmp_path):
    root, out = fixture(tmp_path)
    (root / iso.TOUCH_FILE).unlink()
    with pytest.raises(FileNotFoundError):
        iso.prepare_discovery_status_isolation(root, out)
    assert not (root / iso.TOUCH_FILE).exists()


def test_requires_explicit_research_environment_and_receipt_hash(tmp_path, monkeypatch):
    root, out = fixture(tmp_path)
    iso.prepare_discovery_status_isolation(root, out)
    monkeypatch.delenv('SCIE_DISCOVERY_STATUS_ISOLATION', raising=False)
    with pytest.raises(RuntimeError, match='explicit isolated'):
        iso.install_discovery_status_touch_guard(workspace_root=root, output_root=out)
    monkeypatch.setenv('SCIE_MODEL_GRAPH', '1')
    monkeypatch.setenv('SCIE_DISCOVERY_STATUS_ISOLATION', '1')
    monkeypatch.setenv('SCIE_DISCOVERY_STATUS_RECEIPT_SHA256', '0' * 64)
    with pytest.raises(RuntimeError, match='SHA mismatch'):
        iso.install_discovery_status_touch_guard(workspace_root=root, output_root=out)


def test_original_and_initial_seed_change_fail_gate(tmp_path):
    root, out = fixture(tmp_path)
    receipt = iso.prepare_discovery_status_isolation(root, out)
    (root / iso.STATUS_FILES[0]).write_text('changed')
    with pytest.raises(RuntimeError, match='Original discovery/KG source changed'):
        iso.verify_discovery_status_isolation(root, out, receipt)


def test_initial_copy_change_fails_gate(tmp_path):
    root, out = fixture(tmp_path)
    receipt = iso.prepare_discovery_status_isolation(root, out)
    Path(receipt['status_files'][0]['initial_copy']).write_text('changed')
    with pytest.raises(RuntimeError, match='initial copy changed'):
        iso.verify_discovery_status_isolation(root, out, receipt)


def test_status_leaf_replacement_detected(tmp_path):
    root, out = fixture(tmp_path)
    receipt = iso.prepare_discovery_status_isolation(root, out)
    working = Path(receipt['status_files'][0]['host_working_file'])
    replacement = out / 'temporary_status'
    replacement.write_bytes(working.read_bytes())
    os.replace(replacement, working)
    with pytest.raises(RuntimeError, match='leaf was replaced'):
        iso.verify_discovery_status_isolation(root, out, receipt)


def test_hardlink_original_rejected(tmp_path):
    root, out = fixture(tmp_path)
    os.link(root / iso.STATUS_FILES[0], out / 'alias')
    with pytest.raises(ValueError, match='unaliased'):
        iso.prepare_discovery_status_isolation(root, out)


def test_reparse_original_rejected_without_following(tmp_path, monkeypatch):
    root, out = fixture(tmp_path)
    target = root / iso.STATUS_FILES[0]
    real = Path.lstat
    def lstat(path):
        info = real(path)
        if path == target:
            return SimpleNamespace(st_mode=info.st_mode, st_nlink=info.st_nlink,
                                   st_file_attributes=getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0x400))
        return info
    monkeypatch.setattr(Path, 'lstat', lstat)
    with pytest.raises(ValueError, match='reparse'):
        iso.prepare_discovery_status_isolation(root, out)


def test_output_cannot_be_operational_or_reused(tmp_path):
    root, out = fixture(tmp_path)
    with pytest.raises(ValueError, match='dedicated research'):
        iso.prepare_discovery_status_isolation(root, root / 'outputs/graph')
    iso.prepare_discovery_status_isolation(root, out)
    with pytest.raises(FileExistsError):
        iso.prepare_discovery_status_isolation(root, out)


def test_modified_mount_allowlist_rejected(tmp_path):
    root, out = fixture(tmp_path)
    receipt = iso.prepare_discovery_status_isolation(root, out)
    receipt['status_files'][0]['container_target'] = '/work/outputs/graph'
    with pytest.raises(ValueError, match='mount identity'):
        iso.worker_mount_args(receipt)


def test_launcher_keeps_parent_readonly_db_floor_and_worker_only_leaf_mounts(tmp_path, monkeypatch):
    from research.marine_geollm_scie.runners import launch_model_graph as launch
    root, existing = fixture(tmp_path)
    out = existing.parent / 'launcher_profile'
    registry = root / 'data/tool_registry.yaml'
    registry.parent.mkdir()
    registry.write_text('tools: {}')
    benchmark = root / 'research/marine_geollm_scie/benchmark/query_cases_v1.jsonl'
    benchmark.parent.mkdir(parents=True)
    cases = [{'case_id': f'TEST_{i}', 'query': f'query {i}'} for i in range(18)]
    benchmark.write_text(''.join(json.dumps(x) + '\n' for x in cases))
    snapshot = root / 'snapshot.json'
    snapshot.write_text(json.dumps({'relations': [{'relation': 'knowledge.capability_embeddings'}],
                                   'db_identity': {'container': 'marine-scie-pilot-db', 'database': 'scie_model_v3'}}))
    profile = root / 'profile.json'
    profile.write_text(json.dumps({'snapshot_manifest_sha256': launch.sha(snapshot)}))
    monkeypatch.setattr(launch, 'ROOT', root)
    monkeypatch.setattr(launch, 'validate_profile', lambda *a: None)
    monkeypatch.setattr(launch, 'verify_files', lambda *a: None)
    calls = []
    def check_output(args, **kwargs):
        if args[1:3] == ['network', 'inspect']:
            return json.dumps([{'Internal': True, 'Id': 'offline-test'}]).encode()
        return 'offline-image'
    def run(args, **kwargs):
        calls.append(args)
        if args[1] == 'inspect':
            return SimpleNamespace(returncode=1)
        if 'research.marine_geollm_scie.runners.model_graph_session' in args:
            (out / 'production_rows.jsonl').write_text(''.join(json.dumps(dict(c, status='GRAPH_RETURNED', graph_status='COMPLETED'))+'\n' for c in cases))
            (out / 'model_calls.jsonl').write_text(json.dumps({'case': {'case_id': 'IMPORT_WARMUP'}, 'path': '/api/embed', 'status': 'RETURNED', 'upstream_http_status': 200})+'\n')
        return SimpleNamespace(returncode=0, stdout=b'', stderr=b'')
    monkeypatch.setattr(launch.subprocess, 'run', run)
    monkeypatch.setattr(launch.subprocess, 'check_output', check_output)
    launch.main(out, snapshot, profile, benchmark)
    worker = next(c for c in calls if 'research.marine_geollm_scie.runners.model_graph_session' in c)
    proxy = next(c for c in calls if 'research.marine_geollm_scie.runners.model_proxy' in c)
    assert f'type=bind,source={root},target=/work,readonly' in worker
    assert any('PGOPTIONS=-c default_transaction_read_only=on' in arg for arg in worker)
    leaves = [arg for arg in worker if 'target=/work/outputs/graph' in arg]
    assert len(leaves) == 2 and all(any(arg.endswith('/' + Path(p).name) for p in iso.STATUS_FILES) for arg in leaves)
    assert not any('target=/work/outputs/graph' in arg for arg in proxy)
    assert not any(iso.TOUCH_FILE in arg for arg in worker)
    manifest = json.loads((out / 'model_graph_manifest.json').read_text())
    assert manifest['discovery_status_isolation']['verification_after']['status'] == 'VERIFIED_ORIGINALS_UNCHANGED'
