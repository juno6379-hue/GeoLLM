import traceback
import pytest
from scripts.operational_source_connection import connect_operational_source,OperationalSourceConnectionError

SECRET='never_print_this_password'

class Connection:
    def __init__(self,database='gbhd_s101'):
        self.database=database;self.closed=False;self.statements=[];self.session=None
    def set_session(self,**kwargs):self.session=kwargs
    def cursor(self):return self
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def execute(self,sql):self.statements.append(sql)
    def fetchone(self):return (self.database,)
    def close(self):self.closed=True

def setup(monkeypatch,connector):
    import psycopg2
    monkeypatch.setenv('S101_DB_URL',f'postgresql://postgres:{SECRET}@127.0.0.1:5433/gbhd_s101')
    monkeypatch.setattr(psycopg2,'connect',connector)

@pytest.mark.parametrize('readonly',[True,False])
def test_verified_identity_precedes_caller_write(monkeypatch,readonly):
    connection=Connection();setup(monkeypatch,lambda *a,**k:connection)
    assert connect_operational_source(readonly) is connection
    assert connection.session=={'readonly':readonly,'isolation_level':'SERIALIZABLE'}
    assert connection.statements[0]=='SELECT current_database()'
    assert all('INSERT' not in s and 'UPDATE' not in s for s in connection.statements)

def test_wrong_returned_database_closes_connection(monkeypatch):
    connection=Connection('research');setup(monkeypatch,lambda *a,**k:connection)
    with pytest.raises(OperationalSourceConnectionError,match='IDENTITY_MISMATCH'):connect_operational_source(False)
    assert connection.closed and connection.statements==['SELECT current_database()']

def test_wrong_config_database_is_rejected_before_connect(monkeypatch):
    setup(monkeypatch,lambda *a,**k:pytest.fail('must not connect'))
    monkeypatch.setenv('S101_DB_URL',f'postgresql://postgres:{SECRET}@localhost:5433/scie_model_v3')
    with pytest.raises(OperationalSourceConnectionError,match='IDENTITY_MISMATCH'):connect_operational_source()

@pytest.mark.parametrize('legacy',[True,False])
def test_authentication_errors_never_leak_secret_or_exception_chain(monkeypatch,legacy):
    def failure(*args,**kwargs):
        if legacy:
            raw=('치명적오류: password 인증 실패 '+SECRET).encode('cp949')
            raise UnicodeDecodeError('utf-8',raw,0,1,'invalid start byte')
        raise RuntimeError('driver DSN password='+SECRET)
    setup(monkeypatch,failure)
    with pytest.raises(OperationalSourceConnectionError) as caught:connect_operational_source()
    text=''.join(traceback.format_exception(caught.type,caught.value,caught.tb))
    assert SECRET not in text and SECRET not in str(caught.value)
    assert caught.value.__context__ is None and caught.value.__cause__ is None
    assert '127.0.0.1:5433/gbhd_s101' in text
    if legacy:assert 'AUTHENTICATION_FAILED' in text

def test_common_revision_worker_connector_delegates_without_repair(monkeypatch):
    from scripts import repair_csv_document_revision as worker
    connection=Connection();setup(monkeypatch,lambda *a,**k:connection)
    assert worker.connect() is connection
