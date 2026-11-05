"""Isolate read-only verification failures without owning the caller transaction."""
from contextlib import contextmanager
from uuid import uuid4

from psycopg2.extensions import (
    TRANSACTION_STATUS_IDLE, TRANSACTION_STATUS_INTRANS, TRANSACTION_STATUS_INERROR,
)


class VerificationTransactionUnavailable(RuntimeError):
    def __init__(self, reason):
        self.reason_code = reason
        super().__init__(reason)


def verification_failure(exc, *, stage):
    """Stable diagnostics only; never retain private exception/connection text."""
    return {'status': 'UNVERIFIED', 'reason': getattr(exc, 'reason_code', type(exc).__name__),
            'exception_type': type(exc).__name__, 'sqlstate': getattr(exc, 'pgcode', None),
            'failure_stage': stage, 'failure_kind': 'RUNTIME_VERIFICATION_FAILURE',
            **({'savepoint_cleanup_error_type': exc.verification_cleanup_error_type}
               if hasattr(exc, 'verification_cleanup_error_type') else {})}


@contextmanager
def verification_cursor(connection, **cursor_kwargs):
    """Borrow a cursor and roll back only this verification's savepoint on error.

    An already failed transaction belongs to the caller: never recover it here.
    Autocommit statements do not leave a failed transaction and cannot use a
    savepoint. Owned connections still belong inside their caller's with block.
    No success path commits, releases the connection, or rolls back caller work.
    """
    status = connection.get_transaction_status()
    if status == TRANSACTION_STATUS_INERROR:
        raise VerificationTransactionUnavailable('TRANSACTION_ALREADY_ABORTED')
    if type(status) is not int or status not in (TRANSACTION_STATUS_IDLE, TRANSACTION_STATUS_INTRANS):
        raise VerificationTransactionUnavailable('TRANSACTION_STATE_UNAVAILABLE')
    autocommit = connection.autocommit
    if type(autocommit) is not bool:
        raise VerificationTransactionUnavailable('TRANSACTION_MODE_UNAVAILABLE')
    if autocommit and status != TRANSACTION_STATUS_IDLE:
        raise VerificationTransactionUnavailable('AUTOCOMMIT_TRANSACTION_STATE_CONFLICT')
    with connection.cursor(**cursor_kwargs) as cursor:
        if autocommit:
            yield cursor
            return
        # UUID-derived identifier contains no user input and cannot collide with
        # either caller or nested native/research verification savepoints.
        name = 'geollm_verify_' + uuid4().hex
        cursor.execute('SAVEPOINT ' + name)
        try:
            yield cursor
            cursor.execute('RELEASE SAVEPOINT ' + name)
        except BaseException as exc:
            try:
                cursor.execute('ROLLBACK TO SAVEPOINT ' + name)
                cursor.execute('RELEASE SAVEPOINT ' + name)
            except Exception as cleanup:
                # Keep the initial SQL exception, even when a dead connection
                # prevents cleanup. No whole-transaction fallback is allowed.
                exc.verification_cleanup_error_type = type(cleanup).__name__
            raise
