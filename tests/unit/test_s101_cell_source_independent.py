"""Independent operational audit: no API, model calls, or real DB writes."""
import copy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml
from shapely.geometry import box

from shared.schemas.agent import DataBinding, ExecutionSlots, PlanStatus, QueryExecutionContext
from services.orchestrator import s101_radius_execution as radius

ROOT = Path(__file__).resolve().parents[2]
CELL = 'S101_cell_101KR005G3A44_Obstruction'


class Cursor:
    def __init__(self, mapping):
        self.mapping = mapping
        self.calls = []
        self.last = ''

    def __enter__(self): return self
    def __exit__(self, *args): pass
    def execute(self, statement, params=None):
        self.last = str(statement)
        self.calls.append((self.last, params))
    def fetchall(self): return self.mapping
    def fetchone(self):
        return ('1:2:', 'now') if 'txid_current_snapshot' in self.last else (0, {}, [], {})


class Connection:
    def __init__(self, cursor): self._cursor = cursor
    def __enter__(self): return self
    def __exit__(self, *args): pass
    def set_session(self, **kwargs):
        assert kwargs == {'readonly': True, 'isolation_level': 'REPEATABLE READ'}
    def cursor(self): return self._cursor


def fetch_fixture(monkeypatch, mapping):
    registry = yaml.safe_load((ROOT/'data/spatial_layer_registry.yaml').read_text(encoding='utf8'))
    templates = yaml.safe_load((ROOT/'data/query_template_registry.yaml').read_text(encoding='utf8'))
    layer = registry['layers'][CELL]
    template = templates['templates']['feature_search_by_radius']
    cursor = Cursor(mapping)
    binding = DataBinding(dataset_id=CELL, relation=layer['physical_table'], geometry_column='geometry', srid=4326)
    columns = [layer[k] for k in ['id_column','code_column','name_column','geometry_column','attributes_column']]
    columns += ['dataset_id','dataset_version_id']
    qec = QueryExecutionContext(request_id='independent-code-guard', readiness=PlanStatus.EXECUTION_READY,
        data_bindings=[binding], slots=ExecutionSlots(target_features=['Obstruction'], nftc_codes=[102]),
        route_plan={'radius_layer_id':CELL,'radius_template_id':'feature_search_by_radius'},
        provenance={'schema_binding':{'inspected_relations':{layer['physical_table']:{'columns':[{'name':n} for n in columns]}}}})
    adapter = SimpleNamespace(layer_registry=registry, template_registry=templates)
    monkeypatch.setenv('S101_DB_URL', 'fixture-never-connected')
    monkeypatch.setattr(radius.psycopg2, 'connect', lambda *a, **kw: Connection(cursor))
    monkeypatch.setattr(radius, 'SchemaBindingAdapter', lambda **kwargs: adapter)
    monkeypatch.setattr(radius, 'validate_execution_context', lambda qec, **kw: qec)
    params={'target_features':['Obstruction'],'feature_codes':[102], 'feature_code_map':{'Obstruction':[102]}}
    return qec, layer, template, params, cursor


@pytest.mark.parametrize('mapping',[[], [('Obstruction',999)], [('Obstruction',102),('Obstruction',999)]])
def test_wrong_or_missing_cell_code_cannot_be_reported_as_zero_results(monkeypatch, mapping):
    qec, layer, template, params, cursor = fetch_fixture(monkeypatch, mapping)
    with pytest.raises(radius.RadiusProblem) as exc:
        radius._fetch_result(qec, layer, template, params)
    assert exc.value.code == 'FEATURE_CODE_CONFLICT'
    assert not any('WITH location AS' in sql for sql, _ in cursor.calls)


def test_code_mapping_checks_same_source_cell_as_spatial_select(monkeypatch):
    qec, layer, template, params, cursor = fetch_fixture(monkeypatch, [('Obstruction',102)])
    radius._fetch_result(qec, layer, template, params)
    code_sql, code_params = next((sql, params) for sql, params in cursor.calls if 'SELECT DISTINCT' in sql)
    assert 'dataset_id' in code_sql and 'Literal(286)' in code_sql
    # Expected codes cannot be a WHERE predicate: that hides conflicting rows.
    assert code_params == (['Obstruction'],)


def test_alternative_permitted_codes_need_not_all_exist_in_a_cell(monkeypatch):
    qec, layer, template, params, cursor = fetch_fixture(monkeypatch, [('Obstruction',102)])
    # Future catalogues/aliases may permit multiple physical encodings. The
    # observed cell needs a valid mapping, not every allowed encoding at once.
    params['feature_codes'] = [102, 202]
    params['feature_code_map'] = {'Obstruction':[102, 202]}
    result = radius._fetch_result(qec, layer, template, params)
    assert result[0] == 0
    assert any('WITH location AS' in sql for sql, _ in cursor.calls)


def test_one_requested_feature_missing_mapping_cannot_execute(monkeypatch):
    qec, layer, template, params, cursor = fetch_fixture(monkeypatch, [('Obstruction',102)])
    params.update(target_features=['Obstruction','Wreck'], feature_codes=[102,101],
                  feature_code_map={'Obstruction':[102], 'Wreck':[101]})
    with pytest.raises(radius.RadiusProblem) as exc:
        radius._fetch_result(qec, layer, template, params)
    assert exc.value.code == 'FEATURE_CODE_CONFLICT'
    assert not any('WITH location AS' in sql for sql, _ in cursor.calls)


def test_cell_inventory_pins_physical_code_not_only_semantic_name():
    registry = yaml.safe_load((ROOT/'data/spatial_layer_registry.yaml').read_text(encoding='utf8'))
    contract = registry['layers'][CELL]['corpus_contract']
    manifest = json.loads((ROOT/contract['source_asset']).read_text(encoding='utf8'))
    assert all(row.get('feature_type_code') == 102 for row in manifest['rows'])


def test_missing_original_candidate_does_not_shadow_intact_covering_source(tmp_path):
    from services.orchestrator.s101_source_selection import select_registered_radius_source
    registry = yaml.safe_load((ROOT/'data/spatial_layer_registry.yaml').read_text(encoding='utf8'))
    original_layer = registry['layers'][CELL]
    manifest = json.loads((ROOT/original_layer['corpus_contract']['source_asset']).read_text(encoding='utf8'))
    source_path = Path(manifest['source_proof']['source_asset'])
    (tmp_path/source_path).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path/source_path).write_bytes((ROOT/source_path).read_bytes())
    layers = {}
    for name in ['a_missing_original', 'z_intact_original']:
        layer = copy.deepcopy(original_layer); source = copy.deepcopy(manifest)
        source['dataset_id'] = name
        if name == 'a_missing_original':
            source['source_proof']['source_asset'] = 'data/source_inventory/missing.000'
        asset = tmp_path/'data/source_inventory'/f'{name}.json'
        asset.write_text(json.dumps(source), encoding='utf8')
        layer['corpus_contract']['source_asset'] = asset.relative_to(tmp_path).as_posix()
        layer['corpus_contract']['source_sha256'] = hashlib.sha256(asset.read_bytes()).hexdigest()
        layers[name] = layer
    result = select_registered_radius_source(layers, box(128.90,35.01,128.94,35.05), ['Obstruction'], root=tmp_path)
    assert result[0] == 'z_intact_original'
