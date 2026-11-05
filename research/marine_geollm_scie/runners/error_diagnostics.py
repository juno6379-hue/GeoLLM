"""Bounded exception provenance without messages, arguments, locals or credentials."""
from pathlib import Path
from collections import deque
import traceback


def safe_path(value, root):
    if not isinstance(value, (str, bytes, Path)):
        return None
    if isinstance(value, bytes):
        value = value.decode('utf8', errors='replace')
    if any(marker in str(value).lower() for marker in ('://', '?', '#', '\n', '\r',
                                                       'password=', 'token=', 'secret=', 'authorization=')):
        return '<redacted-nonlocal-path>'
    path = Path(value)
    try:
        return path.resolve().relative_to(Path(root).resolve()).as_posix()[:512]
    except (ValueError, OSError):
        # No user directories, URL/DSN strings or full external filesystem paths.
        return '<external>/' + path.name[:160]


def exception_diagnostic(exc, *, root, max_frames=16):
    if type(max_frames) is not int or not 1 <= max_frames <= 64:
        raise ValueError('Bounded frame count between 1 and 64 required')
    # walk_tb only accesses code metadata; extract_tb also reads source lines.
    frames = deque(traceback.walk_tb(exc.__traceback__), maxlen=max_frames)
    result = {
        'version': 'research_exception_provenance_v1',
        'diagnostic_complete': True,
        'error_type': type(exc).__name__,
        'errno': exc.errno if isinstance(exc, OSError) and type(exc.errno) is int else None,
        'winerror': getattr(exc, 'winerror', None) if isinstance(exc, OSError) else None,
        'filename': safe_path(getattr(exc, 'filename', None), root),
        'filename2': safe_path(getattr(exc, 'filename2', None), root),
        'frames': [{'file': safe_path(frame.f_code.co_filename, root), 'line': lineno,
                    'function': frame.f_code.co_name[:160]} for frame, lineno in frames],
        'message_retained': False,
        'locals_retained': False,
        'source_lines_retained': False,
    }
    if type(result['winerror']) is not int:
        result['winerror'] = None
    return result


def record_graph_error(row, exc, *, root):
    """Diagnostics must never replace or suppress the observed graph failure."""
    row.update(status='GRAPH_ERROR', error_type=type(exc).__name__)
    try:
        row['error_diagnostic'] = exception_diagnostic(exc, root=root)
    except Exception as diagnostic_error:
        row['error_diagnostic'] = {
            'version': 'research_exception_provenance_v1',
            'diagnostic_complete': False,
            'error_type': type(exc).__name__,
            'diagnostic_error_type': type(diagnostic_error).__name__,
            'message_retained': False, 'locals_retained': False,
            'source_lines_retained': False,
        }
