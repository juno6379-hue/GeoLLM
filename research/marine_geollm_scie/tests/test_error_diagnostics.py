import errno
import json
from pathlib import Path
import pytest

from research.marine_geollm_scie.runners.error_diagnostics import exception_diagnostic, record_graph_error


def test_readonly_failure_records_errno_path_and_frame_without_message(tmp_path):
    target = tmp_path / 'outputs/graph/deferred_edges_status.jsonl'
    try:
        raise OSError(errno.EROFS, 'SECRET_PASSWORD=do-not-retain', str(target))
    except OSError as exc:
        result = exception_diagnostic(exc, root=tmp_path)
    assert result['errno'] == errno.EROFS
    assert result['filename'] == 'outputs/graph/deferred_edges_status.jsonl'
    assert result['frames'][-1]['function'] == 'test_readonly_failure_records_errno_path_and_frame_without_message'
    encoded = json.dumps(result)
    assert 'SECRET_PASSWORD' not in encoded and 'do-not-retain' not in encoded
    assert result['message_retained'] is False
    assert result['locals_retained'] is False
    assert result['source_lines_retained'] is False


def test_non_io_exception_has_no_invented_errno_or_filename(tmp_path):
    try:
        raise ValueError('postgresql://secret:password@host/db')
    except ValueError as exc:
        result = exception_diagnostic(exc, root=tmp_path)
    assert result['error_type'] == 'ValueError'
    assert result['errno'] is None and result['filename'] is None
    assert 'password' not in json.dumps(result)


def test_external_path_is_reduced_and_trace_is_bounded(tmp_path):
    def recurse(n):
        if n:
            recurse(n - 1)
        else:
            raise FileNotFoundError(errno.ENOENT, 'private message', str(tmp_path.parent / 'private-user/file.txt'))
    try:
        recurse(20)
    except FileNotFoundError as exc:
        result = exception_diagnostic(exc, root=tmp_path, max_frames=5)
    assert len(result['frames']) == 5
    assert result['filename'] == '<external>/file.txt'
    assert 'private-user' not in json.dumps(result)


def test_unraised_exception_does_not_fabricate_stack(tmp_path):
    result = exception_diagnostic(RuntimeError('x'), root=tmp_path)
    assert result['frames'] == []


def test_input_exception_is_not_mutated(tmp_path):
    exc = OSError(errno.EACCES, 'message', str(tmp_path / 'blocked'))
    before = (exc.args, exc.filename, exc.errno)
    exception_diagnostic(exc, root=tmp_path)
    assert (exc.args, exc.filename, exc.errno) == before


@pytest.mark.parametrize('filename', ['postgresql://user:password@host/db',
                                     '/work/output?token=secret', '/work/output#secret'])
def test_url_like_filename_is_not_retained(tmp_path, filename):
    result = exception_diagnostic(OSError(errno.EACCES, 'x', filename), root=tmp_path)
    assert result['filename'] == '<redacted-nonlocal-path>'
    assert 'secret' not in json.dumps(result) and 'password' not in json.dumps(result)


@pytest.mark.parametrize('limit', [0, -1, 65, True, None])
def test_invalid_frame_limit_rejected(tmp_path, limit):
    with pytest.raises(ValueError):
        exception_diagnostic(ValueError('x'), root=tmp_path, max_frames=limit)


def test_diagnostic_failure_does_not_hide_graph_failure(tmp_path):
    class BrokenFilenameError(Exception):
        @property
        def filename(self):
            raise RuntimeError('diagnostic secret')
    row = {'case_id': 'retained', 'semantic_correct': None}
    record_graph_error(row, BrokenFilenameError('graph secret'), root=tmp_path)
    assert row['status'] == 'GRAPH_ERROR'
    assert row['error_type'] == 'BrokenFilenameError'
    assert row['case_id'] == 'retained' and row['semantic_correct'] is None
    assert row['error_diagnostic']['diagnostic_complete'] is False
    assert row['error_diagnostic']['diagnostic_error_type'] == 'RuntimeError'
    assert 'secret' not in json.dumps(row)


def test_trace_does_not_extract_source_text(tmp_path, monkeypatch):
    import traceback
    def forbidden(*args, **kwargs):
        raise AssertionError('Source-line extraction is forbidden')
    monkeypatch.setattr(traceback, 'extract_tb', forbidden)
    try:
        raise RuntimeError('x')
    except RuntimeError as exc:
        result = exception_diagnostic(exc, root=tmp_path)
    assert result['frames'] and result['diagnostic_complete'] is True
