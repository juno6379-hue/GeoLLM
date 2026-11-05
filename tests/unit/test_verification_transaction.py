"""PostgreSQL error-state simulation: no actual database or model calls."""
from types import SimpleNamespace

import pytest

from services.orchestrator.verification_transaction import verification_cursor, verification_failure
from services.orchestrator.schema_binding_adapter import SchemaBindingAdapter, BindingResult


class QueryCanceled(RuntimeError):
    pgcode = '57014'


class InFailedSqlTransaction(RuntimeError):
    pgcode = '25P02'


class InsufficientPrivilege(RuntimeError):
    pgcode = '42501'


class Connection:
    def __init__(self, *, autocommit=False, status=2, exists=True, failure=None):
        self.autocommit = autocommit
        self.status = 0 if autocommit else status
        self.exists = exists
        self.failure = failure
        self.events = []
        self.outer_rollbacks = 0
        self.cleanup_failure = False

    def get_transaction_status(self):
        return self.status

    def cursor(self, **kwargs):
        return Cursor(self)

    def rollback(self):
        self.outer_rollbacks += 1
        self.status = 0

    def set_session(self, **kwargs):
        self.session = kwargs

    def __enter__(self):
        return self

    def __exit__(self, kind, exc, tb):
        if kind:
            self.rollback()


class Cursor:
    def __init__(self, conn):
        self.conn = conn
        self.last = ''

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, sql, params=None):
        self.last = sql
        self.conn.events.append(sql)
        if sql.startswith('ROLLBACK TO'):
            if self.conn.cleanup_failure:
                raise ConnectionError('SECRET cleanup connection')
            self.conn.status = 2
            return
        if self.conn.status == 3:
            raise InFailedSqlTransaction('SECRET failed transaction')
        if sql.startswith('SAVEPOINT'):
            self.conn.status = 2
        if self.conn.failure and 'to_regclass' in sql:
            self.fail(self.conn.failure)

    def fail(self, error=QueryCanceled):
        if not self.conn.autocommit:
            self.conn.status = 3
        raise error('SECRET credentials and SQL source')

    def fetchone(self):
        if 'has_table_privilege' in self.last:
            return (True,)
        return ('source.table' if self.conn.exists else None,)

    def fetchall(self):
        return [('geometry', 'geometry'), ('code', 'int')]


def adapter(conn):
    result = SchemaBindingAdapter.__new__(SchemaBindingAdapter)
    result.connection = conn
    return result


BINDING = SimpleNamespace(dataset_id='source286', relation='projection.s101_feature_current')
CONTRACT = {'kind': 's101_cell_inventory_v3'}


@pytest.mark.parametrize('error', [QueryCanceled, InsufficientPrivilege])
def test_borrowed_failure_is_local_and_next_target_is_not_poisoned(monkeypatch, error):
    conn = Connection()
    bound = adapter(conn)
    monkeypatch.setattr('services.orchestrator.s101_corpus.verify_s101_corpus',
        lambda cursor, *a: cursor.fail(error))
    receipt = bound.verify_corpus_identity(BINDING, CONTRACT)
    assert receipt['status'] == 'UNVERIFIED'
    assert receipt['exception_type'] == error.__name__ and receipt['sqlstate'] == error.pgcode
    assert receipt['failure_stage'] == 'SOURCE_CORPUS_IDENTITY'
    assert 'SECRET' not in str(receipt)
    assert conn.status == 2 and conn.outer_rollbacks == 0
    assert any(sql.startswith('ROLLBACK TO SAVEPOINT') for sql in conn.events)
    inspected = bound._inspect_relation('source.table')
    assert inspected['exists'] is True


def test_success_and_identity_mismatch_do_not_rollback_or_commit(monkeypatch):
    conn = Connection()
    for receipt in ({'status': 'VERIFIED'}, {'status': 'UNVERIFIED', 'reason': 'SOURCE_HASH_MISMATCH'}):
        monkeypatch.setattr('services.orchestrator.s101_corpus.verify_s101_corpus', lambda *a: receipt)
        assert adapter(conn).verify_corpus_identity(BINDING, CONTRACT) == receipt
    assert not any('ROLLBACK' in event or 'COMMIT' in event for event in conn.events)
    assert conn.outer_rollbacks == 0


def test_existing_aborted_transaction_is_never_reset_or_reported_missing():
    conn = Connection(status=3)
    bound = adapter(conn)
    receipt = bound.verify_corpus_identity(BINDING, CONTRACT)
    assert receipt['reason'] == 'TRANSACTION_ALREADY_ABORTED'
    info = bound._inspect_relation('source.table')
    assert info['exists'] is None
    result = BindingResult()
    assert bound._inspection_failed(info, result)
    assert 'SOURCE_INSPECTION_FAILED' in result.blockers[0]
    assert 'relation not found' not in str(result.blockers)
    assert conn.events == [] and conn.outer_rollbacks == 0 and conn.status == 3


@pytest.mark.parametrize('exists', [True, False])
def test_schema_presence_and_actual_absence_are_distinct(exists):
    info = adapter(Connection(exists=exists))._inspect_relation('source.table')
    assert info['exists'] is exists
    assert 'failure_kind' not in info


def test_schema_sql_error_is_not_relation_absence_and_next_inspection_recovers():
    conn = Connection(failure=QueryCanceled)
    bound = adapter(conn)
    info = bound._inspect_relation('source.table')
    assert info['exists'] is None and info['sqlstate'] == '57014'
    assert 'SECRET' not in str(info)
    conn.failure = None
    assert bound._inspect_relation('source.table')['exists'] is True
    assert conn.outer_rollbacks == 0


@pytest.mark.parametrize('condition,expected', [('present', None), ('missing', 'relation not found'),
    ('sql_failure', 'SOURCE_INSPECTION_FAILED')])
def test_layer_binding_separates_presence_absence_and_runtime(condition, expected):
    conn = Connection(exists=condition != 'missing', failure=QueryCanceled if condition == 'sql_failure' else None)
    bound = adapter(conn)
    bound.layer_registry = {'version': 'fixture', 'layers': {'fixture': {
        'physical_table': 'source.table', 'geometry_column': 'geometry', 'srid': 4326,
        'execution_status': 'executable'}}}
    result = BindingResult()
    bound._bind_layer('fixture', result)
    if expected is None:
        assert len(result.data_bindings) == 1 and result.blockers == []
    else:
        assert result.data_bindings == [] and expected in str(result.blockers)
    if condition == 'sql_failure':
        assert 'relation not found' not in str(result.blockers)
        assert result.inspected_relations['source.table']['exists'] is None


def test_autocommit_failure_does_not_issue_savepoint_or_rollback(monkeypatch):
    conn = Connection(autocommit=True)
    monkeypatch.setattr('services.orchestrator.s101_corpus.verify_s101_corpus',
        lambda cursor, *a: cursor.fail())
    assert adapter(conn).verify_corpus_identity(BINDING, CONTRACT)['sqlstate'] == '57014'
    assert conn.events == [] and conn.status == 0 and conn.outer_rollbacks == 0


def test_owned_connection_error_uses_owner_context_rollback(monkeypatch):
    conn = Connection()
    monkeypatch.setattr('psycopg2.connect', lambda *a, **kw: conn)
    monkeypatch.setenv('S101_DB_URL', 'fixture-only')
    monkeypatch.setattr('services.orchestrator.s101_corpus.verify_s101_corpus',
        lambda cursor, *a: cursor.fail())
    assert adapter(None).verify_corpus_identity(BINDING, CONTRACT)['sqlstate'] == '57014'
    assert conn.outer_rollbacks == 1 and conn.status == 0
    assert not any(sql.startswith('SAVEPOINT') for sql in conn.events)


def test_cleanup_failure_preserves_original_error_without_outer_rollback():
    conn = Connection()
    conn.cleanup_failure = True
    with pytest.raises(QueryCanceled) as failure:
        with verification_cursor(conn) as cursor:
            cursor.fail()
    receipt = verification_failure(failure.value, stage='TEST')
    assert receipt['exception_type'] == 'QueryCanceled' and receipt['sqlstate'] == '57014'
    assert receipt['savepoint_cleanup_error_type'] == 'ConnectionError'
    assert 'SECRET' not in str(receipt) and conn.outer_rollbacks == 0


def test_nested_savepoints_preserve_outer_verification_and_caller_work():
    conn = Connection()
    with verification_cursor(conn) as outer:
        with pytest.raises(QueryCanceled):
            with verification_cursor(conn) as inner:
                inner.fail()
        outer.execute('SELECT caller_work_preserved')
    saves = [line for line in conn.events if line.startswith('SAVEPOINT')]
    assert len(saves) == len(set(saves)) == 2
    assert conn.status == 2 and conn.outer_rollbacks == 0


@pytest.mark.parametrize('source', ['gazetteer', 'navigation', 's101'])
def test_real_source_verifier_sql_exception_reaches_guard_with_original_sqlstate(monkeypatch, source):
    """Real verifiers/registries, simulated PG error; no real SQL submission."""
    from pathlib import Path
    import yaml
    from psycopg2.errors import QueryCanceled as PostgreSQLQueryCanceled
    from services.orchestrator import navigation_aid_corpus as nav
    if source == 'gazetteer':
        binding = SimpleNamespace(dataset_id='marine_gazetteer', relation='serving.marine_gazetteer_current')
        contract = {'kind': 'csv_exact_inventory_v1'}
    elif source == 'navigation':
        binding = SimpleNamespace(dataset_id=nav.DATASET_ID, relation=nav.RELATION, geometry_column='geometry', srid=4326)
        contract = dict(kind=nav.KIND, source_asset=nav.SOURCE_ASSET,
                        source_sha256=nav.SOURCE_SHA256, target_policy=nav.POLICY)
    else:
        root = Path(__file__).resolve().parents[2]
        layers = yaml.safe_load((root/'data/spatial_layer_registry.yaml').read_text(encoding='utf8'))['layers']
        name = 'S101_cell_101KR005G3A44_Obstruction'
        contract = layers[name]['corpus_contract']
        binding = SimpleNamespace(dataset_id=name, relation='projection.s101_feature_current',
                                  geometry_column='geometry', srid=4326)
    conn = Connection()
    execute = Cursor.execute
    emitted = []
    def fail_source_sql(cursor, sql, params=None):
        if ' FROM ' in ' '.join(sql.upper().split()):
            cursor.conn.events.append(sql)
            cursor.conn.status = 3
            error = PostgreSQLQueryCanceled('SECRET source query timed out')
            # psycopg's pickle-state interface reproduces provider SQLSTATE
            # without a live connection or deriving a code from an error name.
            error.__setstate__({'pgcode': '57014', 'pgerror': 'SECRET timed out'})
            emitted.append(error)
            raise error
        return execute(cursor, sql, params)
    monkeypatch.setattr(Cursor, 'execute', fail_source_sql)
    result = adapter(conn).verify_corpus_identity(binding, contract)
    assert len(emitted) == 1 and type(emitted[0]) is PostgreSQLQueryCanceled
    assert result['exception_type'] == 'QueryCanceled' and result['sqlstate'] == '57014'
    assert result['status'] == 'UNVERIFIED' and 'SECRET' not in str(result)
    assert conn.status == 2 and conn.outer_rollbacks == 0
    monkeypatch.setattr(Cursor, 'execute', execute)
    assert adapter(conn)._inspect_relation('source.table')['exists'] is True
