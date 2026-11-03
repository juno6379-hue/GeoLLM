"""Catalogue fallbacks must be immutable inputs, not implicit host assets."""
import json
import pytest
from research.marine_geollm_scie.runners import freeze_comparison_sources as freeze
from research.marine_geollm_scie.runners import binding_snapshot


@pytest.mark.parametrize('consumer,asset', [
    ('feature_resolver.py', 's101_catalogue.json'),
    ('public_catalogue_attribute.py', 's101_feature_catalogue_v2_parsed.json'),
    ('catalogue_document.py', 's101_feature_catalogue_v2_parsed.json'),
])
def test_catalogue_consumer_requires_asset(tmp_path, consumer, asset):
    source = tmp_path / 'services/orchestrator' / consumer
    source.parent.mkdir(parents=True)
    source.write_text('# fixture', encoding='utf-8')
    with pytest.raises(ValueError, match='Missing execution catalogue asset'):
        freeze.execution_files(tmp_path)
    target = tmp_path / 'data' / asset
    target.parent.mkdir()
    if asset == 's101_feature_catalogue_v2_parsed.json':
        original = tmp_path / 'original.xml'
        original.write_text('<catalogue/>', encoding='utf-8')
        target.write_text(json.dumps({'metadata': {'source': 'original.xml',
                          'sha256': freeze.digest(original)}}), encoding='utf-8')
    else:
        target.write_text('[]', encoding='utf-8')
    assert target in freeze.execution_files(tmp_path)


def test_fallback_change_after_freeze_is_rejected(tmp_path, monkeypatch):
    source = tmp_path / 'services/orchestrator/feature_resolver.py'
    source.parent.mkdir(parents=True)
    source.write_text('# fixture', encoding='utf-8')
    target = tmp_path / 'data/s101_catalogue.json'
    target.parent.mkdir()
    target.write_text('[{"nftc":159}]', encoding='utf-8')
    files = freeze.execution_files(tmp_path)
    manifest = {'files': [{'path': p.relative_to(tmp_path).as_posix(),
                           'sha256': freeze.digest(p)} for p in files], 'relations': []}
    monkeypatch.setattr(binding_snapshot, 'ROOT', tmp_path)
    binding_snapshot.verify_files(manifest, tmp_path)
    target.write_text('[{"nftc":101}]', encoding='utf-8')
    with pytest.raises(ValueError):
        binding_snapshot.verify_files(manifest, tmp_path)


def catalogue_tree(tmp_path, source='outputs/staging/fc.xml', expected=None):
    consumer = tmp_path/'services/orchestrator/catalogue_document.py'
    consumer.parent.mkdir(parents=True)
    consumer.write_text('# fixture', encoding='utf-8')
    xml = tmp_path/'outputs/staging/fc.xml'
    xml.parent.mkdir(parents=True)
    xml.write_text('<catalogue/>', encoding='utf-8')
    parsed = tmp_path/'data/s101_feature_catalogue_v2_parsed.json'
    parsed.parent.mkdir()
    parsed.write_text(json.dumps({'metadata': {'source':source,
                      'sha256':expected or freeze.digest(xml)}}), encoding='utf-8')
    return xml, parsed


def test_transitive_xml_is_frozen_and_later_mutation_rejected(tmp_path, monkeypatch):
    xml, parsed = catalogue_tree(tmp_path)
    files = freeze.execution_files(tmp_path)
    assert xml in files and parsed in files
    manifest = {'files': [{'path':p.relative_to(tmp_path).as_posix(),
                           'sha256':freeze.digest(p)} for p in files], 'relations':[]}
    monkeypatch.setattr(binding_snapshot, 'ROOT', tmp_path)
    binding_snapshot.verify_files(manifest, tmp_path)
    xml.write_text('<changed/>', encoding='utf-8')
    with pytest.raises(ValueError):
        binding_snapshot.verify_files(manifest, tmp_path)
    with pytest.raises(ValueError, match='differs from parsed metadata digest'):
        freeze.execution_files(tmp_path)


@pytest.mark.parametrize('mode', ['missing', 'mismatch', 'escape', 'empty_hash', 'missing_metadata'])
def test_invalid_transitive_xml_blocks_freeze(tmp_path, mode):
    xml, parsed = catalogue_tree(tmp_path)
    doc = json.loads(parsed.read_text(encoding='utf-8'))
    if mode == 'missing':
        xml.unlink()
    elif mode == 'mismatch':
        doc['metadata']['sha256'] = '0'*64
    elif mode == 'escape':
        outside = tmp_path.parent/(tmp_path.name+'_outside.xml')
        outside.write_text('<catalogue/>', encoding='utf-8')
        doc['metadata']['source'] = str(outside)
    elif mode == 'empty_hash':
        doc['metadata']['sha256'] = ''
    else:
        doc = {}
    parsed.write_text(json.dumps(doc), encoding='utf-8')
    with pytest.raises(ValueError):
        freeze.execution_files(tmp_path)
