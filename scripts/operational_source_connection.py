"""Explicit operational revision connection, with credential-free failure output."""
import os
from urllib.parse import urlsplit


class OperationalSourceConnectionError(RuntimeError):
    pass


def _target(dsn):
    # Display only endpoint/database, never userinfo or the original DSN.
    try:
        parsed=urlsplit(dsn)
        if parsed.scheme not in ('postgresql','postgres') or not parsed.hostname or not parsed.path.strip('/'):
            raise ValueError()
        return {'host':parsed.hostname,'port':parsed.port or 5432,'database':parsed.path.strip('/')}
    except (TypeError,ValueError):
        raise OperationalSourceConnectionError('OPERATIONAL_DB_CONFIG_INVALID: explicit PostgreSQL host/port/database URL is required.') from None


def connect_operational_source(readonly=True):
    """No endpoint fallback, writes, model calls, or identity inference."""
    import psycopg2
    dsn=os.environ.get('S101_DB_URL')
    target=_target(dsn)
    if target['database']!='gbhd_s101':
        raise OperationalSourceConnectionError('OPERATIONAL_DB_IDENTITY_MISMATCH: expected gbhd_s101; research/other database forbidden.') from None
    connection=None
    failure=None
    try:
        connection=psycopg2.connect(dsn,connect_timeout=5)
        connection.set_session(readonly=readonly,isolation_level='SERIALIZABLE')
        with connection.cursor() as cursor:
            cursor.execute('SELECT current_database()')
            if cursor.fetchone()[0]!='gbhd_s101':
                failure='OPERATIONAL_DB_IDENTITY_MISMATCH'
            else:
                cursor.execute("SELECT set_config('statement_timeout','15000',true)")
                cursor.execute("SELECT set_config('lock_timeout','3000',true)")
        if failure is None:return connection
    except Exception as exc:
        # Some Windows PostgreSQL servers return localized CP949 errors that
        # libpq attempts to decode as UTF-8. Never print that raw byte payload.
        if isinstance(exc,UnicodeDecodeError):
            decoded=exc.object.decode('cp949','replace').lower()
            failure=('OPERATIONAL_DB_AUTHENTICATION_FAILED' if any(x in decoded for x in ('password','authentication','인증'))
                     else 'OPERATIONAL_DB_SERVER_ERROR_ENCODING')
        else:
            failure='OPERATIONAL_DB_CONNECTION_OR_IDENTITY_CHECK_FAILED'
    finally:
        if failure is not None and connection is not None:
            try:connection.close()
            except Exception:pass
    endpoint=f"{target['host']}:{target['port']}/{target['database']}"
    guidance=(f"로컬 {target['port']} 포트의 다른 PostgreSQL 점유 여부와 인증 설정을 확인하세요. "
              if target['host'] in ('localhost','127.0.0.1','::1') else '대상 PostgreSQL의 인증 설정을 확인하세요. ')
    # Raised outside except: no chained driver exception/secret-bearing DSN.
    raise OperationalSourceConnectionError(
        f'{failure}: target={endpoint}. 연결 및 운영 DB 신원을 확인하지 못했습니다. '
        +guidance+
        '운영 컨테이너 내부의 검증된 S101_DB_URL을 사용하고, 접속 대상을 자동 전환하지 마세요. '
        '임베딩 손상으로 판단하거나 재적재하지 마세요.') from None
