"""Research-only isolation for DataDiscovery's two derived status outputs.

No production source or source/KG content is replaced. The existing verified
edge file stays read-only; only its exact default touch becomes an audited
metadata no-op in an explicitly isolated research worker.
"""
import hashlib
import json
import os
import stat
from datetime import datetime, timezone
from pathlib import Path
from .study_identity import EXTERNAL_RUN_ROOT

VERSION = 'research_discovery_status_isolation.v1'
STATUS_FILES = ('outputs/graph/deferred_edges_status.jsonl',
                'outputs/graph/candidate_edges_from_discovery.jsonl')
TOUCH_FILE = 'outputs/graph/verified_edges_from_discovery.jsonl'
NEIGHBOURS = ('outputs/graph/kg_nodes_v2.jsonl', 'outputs/graph/kg_edges_v2.jsonl')
RECEIPT_NAME = 'discovery_status_isolation.json'
EVENTS_NAME = 'discovery_readonly_touch_events.jsonl'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _file_identity(path):
    info = Path(path).stat()
    return {'device': info.st_dev, 'inode': info.st_ino}


def _regular_path(path, root, *, directory=False):
    """Reject reparse/symlink/hardlink aliases before following any path."""
    path, root = Path(path).absolute(), Path(root).absolute()
    if '..' in path.parts or not path.is_relative_to(root):
        raise ValueError('Discovery isolation path outside declared root')
    for item in [root, *[root.joinpath(*path.relative_to(root).parts[:i])
                        for i in range(1, len(path.relative_to(root).parts) + 1)]]:
        s = item.lstat()
        if stat.S_ISLNK(s.st_mode) or getattr(s, 'st_file_attributes', 0) & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0x400):
            raise ValueError('Discovery isolation rejects symlink/reparse paths')
        if item == path:
            if directory and not stat.S_ISDIR(s.st_mode):
                raise ValueError('Discovery isolation requires directory')
            if not directory and (not stat.S_ISREG(s.st_mode) or s.st_nlink != 1):
                raise ValueError('Discovery isolation requires unaliased regular file')
    return path


def _json(path, value):
    with Path(path).open('x', encoding='utf-8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def _output_root(root, output):
    """Only workspace runs or the explicitly designated research artifact root."""
    root, output = Path(root).absolute(), Path(output).absolute()
    if any(',' in str(p) or 'holdout' in str(p).lower() for p in (root, output)):
        raise ValueError('Unsafe or excluded discovery isolation path')
    runs = root / 'research/marine_geollm_scie/runs'
    if output.is_relative_to(runs) and output != runs:
        return root
    external = EXTERNAL_RUN_ROOT.absolute()
    if output.is_relative_to(external) and output != external:
        return external
    raise ValueError('Discovery outputs require a dedicated research run/profile directory')


def prepare_discovery_status_isolation(root, output):
    root, output = Path(root).absolute(), Path(output).absolute()
    artifact_root = _output_root(root, output)
    _regular_path(output, artifact_root, directory=True)
    _regular_path(root / 'outputs/graph', root, directory=True)
    source_pins = {}
    for relative in (*STATUS_FILES, TOUCH_FILE, *NEIGHBOURS):
        p = root / relative
        if relative in NEIGHBOURS and not p.exists():
            source_pins[relative] = None
            continue
        _regular_path(p, root)
        source_pins[relative] = sha(p)
    working, initial = output / 'discovery_status', output / 'discovery_status_initial'
    working.mkdir(exist_ok=False)
    initial.mkdir(exist_ok=False)
    entries = []
    for relative in STATUS_FILES:
        source = root / relative
        body = source.read_bytes()
        if hashlib.sha256(body).hexdigest() != source_pins[relative]:
            raise RuntimeError('Discovery source changed while preparing isolation')
        seed, target = initial / source.name, working / source.name
        for p in (seed, target):
            with p.open('xb') as stream:
                stream.write(body)
        entries.append({'relative_target': relative, 'container_target': '/work/' + relative,
                        'host_working_file': str(target), 'initial_copy': str(seed),
                        'initial_sha256': source_pins[relative], 'initial_bytes': len(body),
                        'working_file_identity': _file_identity(target)})
    receipt = {'version': VERSION, 'workspace_root': str(root), 'output_directory': str(output),
               'status_files': entries, 'readonly_touch': {'relative_target': TOUCH_FILE,
                   'container_target': '/work/' + TOUCH_FILE, 'sha256': source_pins[TOUCH_FILE],
                   'scope': 'EXISTING_CONTENT_UNCHANGED_METADATA_TOUCH_NOOP_ONLY'},
               'source_pins': source_pins, 'parent_directory_writable': False,
               'KG_content_shadowed': False, 'initialization': 'EXACT_BYTE_COPY_OF_ORIGINAL_STATUS',
               'authority': 'DERIVED_DISCOVERY_STATUS_NOT_SOURCE_OR_APPROVAL',
               'session_effect': 'Two status files may change within this profile. Production reader scan found only writes; no source authority inferred.',
               'operational_files_mutated': False}
    _json(output / RECEIPT_NAME, receipt)
    return receipt


def worker_mount_args(receipt):
    if receipt.get('version') != VERSION or [r.get('relative_target') for r in receipt.get('status_files', [])] != list(STATUS_FILES):
        raise ValueError('Exact discovery status leaf allowlist required')
    root, output = Path(receipt['workspace_root']), Path(receipt['output_directory'])
    artifact_root = _output_root(root, output)
    args = []
    for row in receipt['status_files']:
        expected = output / 'discovery_status' / Path(row['relative_target']).name
        if Path(row['host_working_file']) != expected or row['container_target'] != '/work/' + row['relative_target']:
            raise ValueError('Discovery leaf mount identity mismatch')
        _regular_path(expected, artifact_root)
        if _file_identity(expected) != row['working_file_identity']:
            raise ValueError('Discovery working leaf was replaced before launch')
        if sha(expected) != row['initial_sha256']:
            raise ValueError('Discovery working seed changed before launch')
        args += ['--mount', f'type=bind,source={expected},target={row["container_target"]}']
    return args


def verify_discovery_status_isolation(root, output, receipt):
    root, output = Path(root).absolute(), Path(output).absolute()
    if receipt['workspace_root'] != str(root) or receipt['output_directory'] != str(output):
        raise ValueError('Discovery verification identity mismatch')
    _regular_path(output / RECEIPT_NAME, _output_root(root, output))
    if json.loads((output / RECEIPT_NAME).read_text(encoding='utf-8')) != receipt:
        raise RuntimeError('Discovery isolation receipt changed')
    for relative, expected in receipt['source_pins'].items():
        p = root / relative
        if expected is None:
            if p.exists() or p.is_symlink():
                raise RuntimeError('Previously absent neighbouring source appeared')
        else:
            _regular_path(p, root)
            if sha(p) != expected:
                raise RuntimeError('Original discovery/KG source changed: ' + relative)
    artifacts = []
    for row in receipt['status_files']:
        seed, working = Path(row['initial_copy']), Path(row['host_working_file'])
        for p in (seed, working):
            _regular_path(p, output)
        if sha(seed) != row['initial_sha256']:
            raise RuntimeError('Discovery initial copy changed')
        if _file_identity(working) != row['working_file_identity']:
            raise RuntimeError('Discovery mounted working leaf was replaced')
        artifacts.append({'relative_target': row['relative_target'], 'derived_output_sha256': sha(working),
                          'derived_output_bytes': working.stat().st_size, 'original_unchanged': True})
    events_path = output / EVENTS_NAME
    events = []
    if events_path.exists():
        _regular_path(events_path, output)
        events = [json.loads(line) for line in events_path.read_text(encoding='utf-8').splitlines() if line.strip()]
        if any(e.get('action') != 'READONLY_METADATA_TOUCH_NOOP' or e.get('actual_os_touch') is not False
               or e.get('relative_target') != TOUCH_FILE or e.get('content_sha256') != receipt['source_pins'][TOUCH_FILE] for e in events):
            raise RuntimeError('Invalid discovery metadata no-op event')
    return {'status': 'VERIFIED_ORIGINALS_UNCHANGED', 'derived_outputs': artifacts,
            'readonly_metadata_noops': len(events), 'actual_verified_source_touch_performed': False,
            'KG_content_shadowed': False, 'parent_directory_writable': False}


class _TouchGuard:
    def __init__(self, root, output, expected_sha):
        self.root, self.output = Path(root).absolute(), Path(output).absolute()
        p = _regular_path(self.output / RECEIPT_NAME, self.output)
        if sha(p) != expected_sha:
            raise RuntimeError('Discovery touch guard receipt SHA mismatch')
        receipt = json.loads(p.read_text(encoding='utf-8'))
        if receipt.get('version') != VERSION or receipt.get('readonly_touch', {}).get('relative_target') != TOUCH_FILE:
            raise ValueError('Discovery readonly touch contract mismatch')
        if receipt.get('readonly_touch', {}).get('container_target') != '/work/' + TOUCH_FILE:
            raise ValueError('Discovery readonly touch target mismatch')
        self.target = self.root / TOUCH_FILE
        self.content_sha = receipt['readonly_touch']['sha256']
        self.original = Path.touch
        self._verify_source()
        events_path = self.output / EVENTS_NAME
        if events_path.exists():
            raise ValueError('Discovery touch guard requires fresh event file')
        with events_path.open('x', encoding='utf-8'):
            pass
        self.events_path = events_path

    def _verify_source(self):
        _regular_path(self.target, self.root)
        if sha(self.target) != self.content_sha:
            raise RuntimeError('Readonly verified discovery content changed')

    def install(self):
        guard = self
        def guarded_touch(path, mode=0o666, exist_ok=True):
            if path != guard.target:
                return guard.original(path, mode=mode, exist_ok=exist_ok)
            if type(mode) is not int or mode != 0o666 or exist_ok is not True:
                raise ValueError('Only exact default existing-file metadata touch is permitted')
            guard._verify_source()
            _regular_path(guard.events_path, guard.output)
            event = {'action': 'READONLY_METADATA_TOUCH_NOOP', 'actual_os_touch': False,
                     'relative_target': TOUCH_FILE, 'content_sha256': guard.content_sha,
                     'at_utc': datetime.now(timezone.utc).isoformat(),
                     'scope': 'Research metadata no-op; source bytes and timestamps deliberately not updated'}
            with guard.events_path.open('a', encoding='utf-8') as stream:
                stream.write(json.dumps(event, ensure_ascii=False) + '\n')
            return None
        self.wrapper = guarded_touch
        Path.touch = guarded_touch
        return self

    def restore(self):
        if Path.touch is not self.wrapper:
            raise RuntimeError('Discovery Path.touch hook replaced unexpectedly')
        Path.touch = self.original


def install_discovery_status_touch_guard(*, workspace_root='/work', output_root='/out'):
    if os.environ.get('SCIE_MODEL_GRAPH') != '1' or os.environ.get('SCIE_DISCOVERY_STATUS_ISOLATION') != '1':
        raise RuntimeError('Discovery metadata no-op requires explicit isolated research worker')
    expected = os.environ.get('SCIE_DISCOVERY_STATUS_RECEIPT_SHA256', '')
    if len(expected) != 64 or any(c not in '0123456789abcdef' for c in expected):
        raise RuntimeError('Discovery isolation receipt SHA required')
    return _TouchGuard(workspace_root, output_root, expected).install()
