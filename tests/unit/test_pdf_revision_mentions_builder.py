import hashlib
import json
import sys
from pathlib import Path

import pytest
from scripts import build_pdf_revision_mentions as builder


def test_rebuild_rejects_changed_input_before_processing(tmp_path):
    path = tmp_path / 'changed.json'
    path.write_text('{}')
    with pytest.raises(ValueError, match='INPUT_HASH_MISMATCH:source_audit'):
        builder.build({'source_audit': path}, {'source_audit_sha256': '0' * 64})


def test_cli_never_overwrites_existing_output(tmp_path, monkeypatch):
    target = tmp_path / 'original.json'
    target.write_text('original')
    argv = ['builder', '--pins', 'unused', '--output', str(target)]
    for name in ('source-audit', 'observed-rows', 'source-edges', 'source-nodes', 'name-catalogue'):
        argv += ['--' + name, 'unused']
    monkeypatch.setattr(sys, 'argv', argv)
    with pytest.raises(FileExistsError, match='OUTPUT_EXISTS_NO_OVERWRITE'):
        builder.main()
    assert target.read_text() == 'original'


def test_saved_operational_exports_reproduce_receipt_bytes():
    root = Path(__file__).resolve().parents[2]
    audit = root / 'outputs/embedding_resume_audit_20261103_v1'
    if not (audit / 'db_rows_without_vectors.json').exists():
        pytest.skip('Operational audit exports unavailable')
    paths = {k: audit / v for k, v in {
        'source_audit': 'pdf_source_verification.json',
        'observed_rows': 'db_rows_without_vectors.json',
        'name_catalogue': 'name_catalogue.json',
    }.items()}
    paths.update({k: root / 'outputs/coastal_knowledge' / v for k, v in {
        'source_edges': 'edges.jsonl', 'source_nodes': 'nodes.jsonl',
    }.items()})
    pins = json.loads((root / 'data/source_verification/pdf_mentions_20261103_v1.inputs.json').read_bytes())
    raw = builder.build(paths, pins)
    assert hashlib.sha256(raw).hexdigest() == pins['receipt_sha256']
    assert raw == (root / 'data/source_verification/pdf_mentions_20261103_v1.json').read_bytes()
