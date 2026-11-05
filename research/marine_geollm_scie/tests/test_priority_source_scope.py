import copy
import csv
import hashlib

import pytest
from shapely import wkb
from shapely.geometry import box

from research.marine_geollm_scie.runners.graph_source_scope import (
    finite_source_manifest,
    native_source_member,
    priority_complete_source_manifests,
)


def fixture(tmp_path, *, legacy=False, port=True):
    geometry = box(128, 34, 130, 36)
    binary = wkb.dumps(geometry, srid=4326)
    rows = [dict(feature_instance_id='1', dataset_id='286', feature_type_name='DataCoverage', geometry=binary.hex()),
            dict(feature_instance_id='2', dataset_id='286', feature_type_name='Obstruction', geometry=binary.hex())]
    if port:
        rows += [dict(feature_instance_id='3', dataset_id='286', feature_type_name='AnchorageArea', geometry=binary.hex())]
    if legacy:
        rows += [dict(feature_instance_id='4', dataset_id='286', feature_type_name='Wreck', geometry=binary.hex()),
                 dict(feature_instance_id='5', dataset_id='17', feature_type_name='Wreck', geometry=binary.hex())]
    path = tmp_path / 'source.csv'
    with path.open('w', encoding='utf8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    scope = {'selection': 'FINITE_SOURCE_RECORDS', 'source_dataset_ids': [286],
             'target_features': ['Obstruction', 'AnchorageArea'] if port else ['Obstruction'],
             'selected_only_ids': [], 'bbox_epsg4326': None,
             'source_geometry_wkt': geometry.wkt,
             'source_geometry_ewkb_sha256': hashlib.sha256(binary).hexdigest(),
             'source_geometry_feature_id': '1'}
    record = {'relation': 'projection.s101_feature_current', 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
              'rows': len(rows), 'coverage': scope}
    if legacy:
        record['priority_complete_sources'] = [scope]
        record['coverage'] = {'selection': 'BOUNDED_SUBSET', 'bbox_epsg4326': [128.9, 34.9, 129.3, 35.3]}
    return record, path


def contract(targets, ids=None):
    return {'kind': 's101_cell_inventory_v3', 'source_dataset_ids': ids or [286], 'target_features': targets}


def test_native_contracts_are_nonempty_subsets_not_new_authority(tmp_path):
    record, path = fixture(tmp_path)
    manifest = finite_source_manifest(record, path)
    assert native_source_member(contract(['Obstruction']), [manifest]) == manifest
    assert native_source_member(contract(['AnchorageArea']), [manifest]) == manifest
    for targets in ([], ['Wreck'], ['Obstruction', 'Wreck'], ['Obstruction', 'Obstruction']):
        assert native_source_member(contract(targets), [manifest]) is None
    assert native_source_member(contract(['Obstruction'], [9]), [manifest]) is None


def test_old_obstruction_only_source_never_admits_new_port_target(tmp_path):
    record, path = fixture(tmp_path, port=False)
    manifest = finite_source_manifest(record, path)
    assert native_source_member(contract(['AnchorageArea']), [manifest]) is None
    assert native_source_member(contract(['Obstruction']), [manifest]) == manifest


def test_legacy_keeps_complete_declared_subset_separate_from_other_bbox_rows(tmp_path):
    record, path = fixture(tmp_path, legacy=True)
    before = copy.deepcopy(record)
    assert finite_source_manifest(record, path) is None
    manifests = priority_complete_source_manifests(record, path)
    assert native_source_member(contract(['Obstruction']), manifests)
    assert native_source_member(contract(['AnchorageArea']), manifests)
    assert native_source_member(contract(['Wreck']), manifests) is None
    assert manifests[0]['target_row_count'] == 2
    assert manifests[0]['real_world_completeness'] == 'UNKNOWN'
    assert not manifests[0]['selected_only_spatial_coverage_granted']
    assert record == before


@pytest.mark.parametrize('mutation', ['hash', 'missing_target', 'geometry', 'duplicate', 'selected', 'parent'])
def test_unproved_complete_source_cannot_be_declared(tmp_path, mutation):
    record, path = fixture(tmp_path, legacy=True)
    scope = record['priority_complete_sources'][0]
    if mutation == 'hash':record['sha256'] = '0' * 64
    elif mutation == 'missing_target':scope['target_features'].append('RestrictedArea')
    elif mutation == 'geometry':scope['source_geometry_ewkb_sha256'] = '0' * 64
    elif mutation == 'duplicate':record['priority_complete_sources'].append(copy.deepcopy(scope))
    elif mutation == 'selected':scope['selected_only_ids'] = ['5']
    elif mutation == 'parent':record['coverage']['selection'] = 'UNVERIFIED'
    with pytest.raises(ValueError):priority_complete_source_manifests(record, path)


def test_finite_does_not_silently_accept_extra_types(tmp_path):
    record, path = fixture(tmp_path)
    record['coverage']['target_features'] = ['Obstruction']
    with pytest.raises(ValueError, match='TARGET_MEMBERSHIP'):
        finite_source_manifest(record, path)


@pytest.mark.parametrize('native_status,db_hash_ok,expected', [
    ('VERIFIED', True, 'VERIFIED'), ('UNVERIFIED', True, 'UNVERIFIED'),
    ('VERIFIED', False, 'UNVERIFIED')])
@pytest.mark.parametrize('navigation', [False, True])
def test_atomic_db_identity_then_native_proof_required(tmp_path, monkeypatch, native_status, db_hash_ok, expected, navigation):
    """Exercise install's actual wrapper, using no network/database/model."""
    import sys
    from pathlib import Path
    from types import ModuleType, SimpleNamespace
    from research.marine_geollm_scie.runners import graph_source_scope as module
    record, path = fixture(tmp_path)
    record['csv_path'] = path.name
    if navigation:
        record['relation'] = 'serving.navigation_aid_current'
        record['coverage'] = {}
        native = {'kind': 'navigation_aid_csv_identity_v1', 'source_sha256': 'original-csv-hash'}
        key = 'navigation_aid_busan'
    else:
        native = contract(['Obstruction']); key = 'native_obstruction'
    calls = []
    class Cursor:
        def __enter__(self):return self
        def __exit__(self, *args):pass
        def execute(self, sql):self.sql = sql; calls.append(sql)
        def fetchone(self):
            if 'current_setting' in self.sql:return ('on', 'repeatable read')
            return (record['sha256'] if db_hash_ok else 'bad', record['rows'], True)
    class Connection:
        autocommit = False
        def get_transaction_status(self):return 2
        def get_dsn_parameters(self):return {'dbname': 'scie_priority_new19_v1'}
        def cursor(self, **kw):return Cursor()
    class Adapter:
        def __init__(self):
            self.connection = Connection()
            self.layer_registry = {'layers': {key: {'physical_table': record['relation'], 'corpus_contract': native}}}
        def build_bindings(self):return SimpleNamespace(data_bindings=[])
        def verify_corpus_identity(self, binding, passed_contract):
            calls.append('NATIVE_PROOF')
            assert passed_contract == native
            return {'status': native_status, 'source_scope': {'geometry_wkt': box(128,34,130,36).wkt}}
    adapter = Adapter()
    fake = ModuleType('services.orchestrator.schema_binding_adapter')
    fake.SchemaBindingAdapter = Adapter; fake.schema_binding_adapter = adapter
    monkeypatch.setitem(sys.modules, fake.__name__, fake)
    monkeypatch.setenv('SCIE_MODEL_GRAPH', '1')
    old_exists = Path.exists
    monkeypatch.setattr(Path, 'exists', lambda p: True if str(p).replace('\\','/') == '/.dockerenv' else old_exists(p))
    monkeypatch.setattr(module, 'snapshot_identity_sql', lambda r: 'SELECT FROZEN_IDENTITY')
    catalogue = Path(module.__file__).resolve().parents[3]/'data/s101_feature_catalogue_v2_parsed.json'
    snapshot = {'db_identity': {'container': 'marine-scie-pilot-db', 'database': 'scie_priority_new19_v1'},
                'relations': [record], 'files': [{'path': 'data/s101_feature_catalogue_v2_parsed.json', 'sha256': hashlib.sha256(catalogue.read_bytes()).hexdigest()}]}
    module.install(snapshot, tmp_path)
    result = adapter.verify_corpus_identity(SimpleNamespace(relation=record['relation'], dataset_id=key), native)
    assert result['status'] == expected
    assert ('NATIVE_PROOF' in calls) is db_hash_ok
    if db_hash_ok:
        assert calls.index('SELECT FROZEN_IDENTITY') < calls.index('NATIVE_PROOF')
    if expected == 'VERIFIED':
        assert result['real_world_completeness'] == 'UNKNOWN'
        assert result['absence_certified'] is False


@pytest.mark.parametrize('failure_stage', ['snapshot', 'native', 'preexisting'])
def test_research_identity_failure_isolated_from_next_composite_target(tmp_path, monkeypatch, failure_stage):
    """Real install wrapper + savepoint helper; deterministic PostgreSQL state fake."""
    import sys
    from pathlib import Path
    from types import ModuleType, SimpleNamespace
    from research.marine_geollm_scie.runners import graph_source_scope as module
    record, path = fixture(tmp_path)
    record['csv_path'] = path.name
    native = contract(['Obstruction']); key = 'native_obstruction'
    class QueryCanceled(RuntimeError):
        pgcode = '57014'
    class InFailedSqlTransaction(RuntimeError):
        pgcode = '25P02'
    class Connection:
        autocommit = False
        def __init__(self):
            self.state = 3 if failure_stage == 'preexisting' else 2
            self.events = []; self.failed_once = False
        def get_transaction_status(self):return self.state
        def get_dsn_parameters(self):return {'dbname': 'scie_priority_new19_v1'}
        def cursor(self, **kw):return Cursor(self)
        def rollback(self):raise AssertionError('Borrowed transaction must not be rolled back')
        def commit(self):raise AssertionError('Borrowed transaction must not be committed')
    class Cursor:
        def __init__(self, connection):self.connection = connection
        def __enter__(self):return self
        def __exit__(self, *args):pass
        def execute(self, sql):
            conn = self.connection; conn.events.append(sql); self.sql = sql
            if sql.startswith('ROLLBACK TO SAVEPOINT '):conn.state = 2; return
            if conn.state == 3:raise InFailedSqlTransaction('private connection text')
            trigger = 'SELECT FROZEN_IDENTITY' if failure_stage == 'snapshot' else 'SELECT NATIVE_IDENTITY'
            if sql == trigger and not conn.failed_once:
                conn.failed_once = True; conn.state = 3
                raise QueryCanceled('private connection and SQL text')
        def fetchone(self):
            if 'current_setting' in self.sql:return ('on', 'repeatable read')
            return (record['sha256'], record['rows'], True)
    connection = Connection()
    class Adapter:
        def __init__(self):
            self.connection = connection
            self.layer_registry = {'layers': {key: {'physical_table': record['relation'], 'corpus_contract': native}}}
        def build_bindings(self):return SimpleNamespace(data_bindings=[])
        def verify_corpus_identity(self, binding, passed_contract):
            # A native verifier raising is also inside the research savepoint.
            with self.connection.cursor() as cursor:cursor.execute('SELECT NATIVE_IDENTITY')
            return {'status': 'VERIFIED', 'source_scope': {'geometry_wkt': box(128,34,130,36).wkt}}
    adapter = Adapter()
    fake = ModuleType('services.orchestrator.schema_binding_adapter')
    fake.SchemaBindingAdapter = Adapter; fake.schema_binding_adapter = adapter
    monkeypatch.setitem(sys.modules, fake.__name__, fake)
    monkeypatch.setenv('SCIE_MODEL_GRAPH', '1')
    old_exists = Path.exists
    monkeypatch.setattr(Path, 'exists', lambda p: True if str(p).replace('\\','/') == '/.dockerenv' else old_exists(p))
    monkeypatch.setattr(module, 'snapshot_identity_sql', lambda r: 'SELECT FROZEN_IDENTITY')
    catalogue = Path(module.__file__).resolve().parents[3]/'data/s101_feature_catalogue_v2_parsed.json'
    snapshot = {'db_identity': {'container': 'marine-scie-pilot-db', 'database': 'scie_priority_new19_v1'},
                'relations': [record], 'files': [{'path': 'data/s101_feature_catalogue_v2_parsed.json', 'sha256': hashlib.sha256(catalogue.read_bytes()).hexdigest()}]}
    module.install(snapshot, tmp_path)
    binding = SimpleNamespace(relation=record['relation'], dataset_id=key)
    first = adapter.verify_corpus_identity(binding, native)
    assert first['status'] == 'UNVERIFIED'
    assert 'private' not in str(first)
    if failure_stage == 'preexisting':
        assert first['reason'] == 'TRANSACTION_ALREADY_ABORTED'
        assert connection.events == [] and connection.state == 3
        return
    assert first['reason'] == first['exception_type'] == 'QueryCanceled'
    assert first['sqlstate'] == '57014'
    expected_stage = 'RESEARCH_SNAPSHOT_IDENTITY' if failure_stage == 'snapshot' else 'RESEARCH_NATIVE_CORPUS_IDENTITY'
    assert first['failure_stage'] == expected_stage
    trace = adapter.research_source_checks[-1]
    assert trace['reason'] == 'QueryCanceled' and trace['sqlstate'] == '57014'
    assert trace['failure_stage'] == expected_stage
    assert connection.state == 2
    assert any(event.startswith('ROLLBACK TO SAVEPOINT ') for event in connection.events)
    with connection.cursor() as cursor:cursor.execute('SELECT NEXT_TARGET_METADATA')
    second = adapter.verify_corpus_identity(binding, native)
    assert second['status'] == 'VERIFIED' and connection.state == 2
    assert connection.events.count("SET LOCAL statement_timeout='30000ms'") == 2
    assert second['real_world_completeness'] == 'UNKNOWN'
    assert second['absence_certified'] is False
