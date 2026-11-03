"""The operational adapter receipt is frozen without importing the adapter."""
import hashlib
import pytest
from research.marine_geollm_scie.runners.freeze_comparison_sources import runtime_assets


def fixture_tree(root, *, relative='data/source_verification/mentions.json', expected=None):
    receipt = root/'data/source_verification/mentions.json'
    receipt.parent.mkdir(parents=True)
    receipt.write_text('{"links":[]}', encoding='utf-8')
    expected = expected if expected is not None else hashlib.sha256(receipt.read_bytes()).hexdigest()
    consumer = root/'services/orchestrator/revision_mentions.py'
    consumer.parent.mkdir(parents=True)
    consumer.write_text(f'RECEIPT_RELATIVE = {relative!r}\nRECEIPT_SHA256 = {expected!r}\n'
                        'raise AssertionError("freeze must not import this module")\n',encoding='utf-8')
    return receipt, consumer


def test_only_declared_receipt_is_frozen_without_import(tmp_path):
    receipt, _ = fixture_tree(tmp_path)
    (receipt.parent/'unrelated.json').write_text('{}', encoding='utf-8')
    assert runtime_assets(tmp_path) == {receipt}


@pytest.mark.parametrize('mode', ['missing','changed','bad_hash','outside','missing_identity','duplicate_identity'])
def test_unverifiable_receipt_blocks_freeze(tmp_path, mode):
    receipt, consumer = fixture_tree(tmp_path)
    if mode == 'missing':
        receipt.unlink()
    elif mode == 'changed':
        receipt.write_text('{"links":[1]}',encoding='utf-8')
    elif mode == 'bad_hash':
        consumer.write_text("RECEIPT_RELATIVE='data/source_verification/mentions.json'\nRECEIPT_SHA256='bad'",encoding='utf-8')
    elif mode == 'outside':
        external = tmp_path/'other.json'
        external.write_bytes(receipt.read_bytes())
        consumer.write_text(f'RECEIPT_RELATIVE={str(external)!r}\nRECEIPT_SHA256={hashlib.sha256(external.read_bytes()).hexdigest()!r}',encoding='utf-8')
    elif mode == 'missing_identity':
        consumer.write_text('RECEIPT_RELATIVE=compute()\n',encoding='utf-8')
    else:
        with consumer.open('a',encoding='utf-8') as stream:
            stream.write("RECEIPT_SHA256='"+'0'*64+"'\n")
    with pytest.raises(ValueError):
        runtime_assets(tmp_path)
