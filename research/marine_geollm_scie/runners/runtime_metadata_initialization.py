"""Research-only OS metadata setup; original OpenAI SDK function/cache retained.

Only a bounded ``uname -p`` invocation is permitted during setup. This does not
allow any process inside a case's execution observer or certify child GIS.
"""
import hashlib
import importlib
import inspect
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import threading
import time

_ACTIVE_GUARD = None
_AUDIT_INSTALLED = False
_LOCK = threading.Lock()
_PROCESS_TIMEOUT = 5


class MetadataInitializationError(RuntimeError):
    pass


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _audit(event, args):
    guard = _ACTIVE_GUARD
    if guard is None:
        return
    if event == 'subprocess.Popen':
        if not guard.inside_approved_popen:
            guard.reject('UNAPPROVED_PROCESS_ENTRY', event)
    elif event.startswith(('socket.', 'http.client.', 'urllib.')):
        guard.reject('NETWORK_ATTEMPT', event)
    elif event.startswith('sqlite3.'):
        guard.reject('DATABASE_ATTEMPT', event)
    elif event in {'os.system', 'os.exec', 'os.spawn', 'os.posix_spawn', 'os.fork', 'os.forkpty', 'pty.spawn'}:
        if not (guard.inside_approved_popen and event in {'os.posix_spawn', 'os.fork'}):
            guard.reject('UNAPPROVED_PROCESS_ENTRY', event)


class _MetadataGuard:
    def __init__(self, receipt):
        self.receipt = receipt
        self.phase = 'first_call'
        self.inside_approved_popen = False
        self.children = []
        self.original_popen = subprocess.Popen
        self.original_run = subprocess.run
        self.previous_profile = None
        self.previous_thread_profile = None
        self.uname = shutil.which('uname')
        if self.uname:
            self.uname = str(Path(self.uname).resolve())
        self.uname_sha = _sha(Path(self.uname).read_bytes()) if self.uname else None

    def reject(self, kind, origin):
        self.receipt['unexpected_side_effects'].append({'kind':kind, 'origin':origin, 'phase':self.phase})
        if 'MODEL_API' in kind:
            self.receipt['observed_model_api_attempts'] += 1
        elif 'DATABASE' in kind:
            self.receipt['observed_database_attempts'] += 1
        elif 'NETWORK' in kind:
            self.receipt['observed_network_attempts'] += 1
        raise MetadataInitializationError(kind + ': ' + origin)

    def profile(self, frame, event, arg):
        if event == 'call':
            module = frame.f_globals.get('__name__', '')
            name = frame.f_code.co_name
            if (module.startswith(('psycopg2', 'psycopg', 'pymysql', 'pyodbc', 'oracledb')) and name in {'connect', 'connect_async'}) or (module.startswith('sqlalchemy') and name in {'create_engine', 'create_async_engine', 'connect'}):
                self.reject('DATABASE_ATTEMPT', module+'.'+name)
            if module.startswith('openai.resources.') and name in {'create', 'retrieve', 'list', 'parse'}:
                self.reject('MODEL_API_ATTEMPT', module+'.'+name)
            if module.startswith(('httpx', 'requests', 'http.client')) and name in {'request', 'send', 'connect'}:
                self.reject('NETWORK_ATTEMPT', module+'.'+name)
        elif event == 'c_call':
            module = getattr(arg, '__module__', '')
            name = getattr(arg, '__name__', '')
            if module == '_thread' and name in {'start_new_thread', 'start_joinable_thread'}:
                self.reject('THREAD_START_ATTEMPT', module+'.'+name)
            if module in {'psycopg2', 'pyodbc', 'sqlite3'} and name == 'connect':
                self.reject('DATABASE_ATTEMPT', module+'.'+name)

    def popen(self, *args, **kwargs):
        command = args[0] if args else kwargs.get('args')
        approved = (isinstance(command, (list, tuple)) and list(command) == ['uname', '-p']
                    and len(args) <= 1
                    and set(kwargs) <= {'args','stdout','stderr','text','encoding'}
                    and kwargs.get('stdout') == subprocess.PIPE
                    and kwargs.get('stderr') == subprocess.DEVNULL
                    and kwargs.get('text') is True and kwargs.get('encoding') == 'utf8'
                    and self.uname is not None
                    and self.phase == 'first_call')
        if not approved:
            self.reject('UNAPPROVED_COMMAND', 'subprocess.Popen')
        # PATH and binary must still identify the executable pinned at setup entry.
        current = shutil.which('uname')
        if not current or str(Path(current).resolve()) != self.uname or _sha(Path(self.uname).read_bytes()) != self.uname_sha:
            self.reject('PROCESS_IDENTITY_CHANGED', 'uname')
        record = {'phase':self.phase, 'argv':['uname','-p'], 'shell':False,
                  'executable':self.uname, 'executable_sha256':self.uname_sha,
                  'attempted':True, 'return_code':None, 'timeout_seconds':_PROCESS_TIMEOUT}
        self.receipt['process_attempts'].append(record)
        started = time.perf_counter()
        self.inside_approved_popen = True
        try:
            child = self.original_popen(*args, **kwargs)
            self.children.append((child, record, started))
            return child
        except BaseException as exc:
            record.update(error_type=type(exc).__name__, latency_ms=(time.perf_counter()-started)*1000)
            self.receipt['unexpected_side_effects'].append({'kind':'APPROVED_PROCESS_FAILED','origin':'uname','phase':self.phase})
            raise
        finally:
            self.inside_approved_popen = False

    def run(self, *args, **kwargs):
        timeout = kwargs.get('timeout')
        kwargs['timeout'] = _PROCESS_TIMEOUT if timeout is None else min(timeout, _PROCESS_TIMEOUT)
        return self.original_run(*args, **kwargs)

    def __enter__(self):
        global _ACTIVE_GUARD, _AUDIT_INSTALLED
        if sys.getprofile() is not None or threading.getprofile() is not None:
            raise MetadataInitializationError('Dedicated unprofiled setup required')
        if threading.active_count() != 1:
            raise MetadataInitializationError('Single-threaded setup required')
        if not _AUDIT_INSTALLED:
            sys.addaudithook(_audit)
            _AUDIT_INSTALLED = True
        _ACTIVE_GUARD = self
        subprocess.Popen = self.popen
        subprocess.run = self.run
        sys.setprofile(self.profile)
        threading.setprofile(self.profile)
        return self

    def __exit__(self, exc_type, exc, tb):
        global _ACTIVE_GUARD
        sys.setprofile(self.previous_profile)
        threading.setprofile(self.previous_thread_profile)
        subprocess.Popen = self.original_popen
        subprocess.run = self.original_run
        _ACTIVE_GUARD = None
        for child, record, started in self.children:
            if child.poll() is None:
                child.kill()
                child.wait(timeout=_PROCESS_TIMEOUT)
                self.receipt['unexpected_side_effects'].append({'kind':'PROCESS_NOT_REAPED_BY_SDK','origin':'uname','phase':record['phase']})
            record.update(return_code=child.returncode, latency_ms=(time.perf_counter()-started)*1000)
            if child.returncode != 0:
                self.receipt['unexpected_side_effects'].append({'kind':'NONZERO_PROCESS_EXIT','origin':'uname','phase':record['phase']})


def _source(module):
    path = Path(inspect.getfile(module))
    return {'module':module.__name__, 'source_sha256':_sha(path.read_bytes())}


def initialize_runtime_metadata(out: Path, *, image_id: str | None = None) -> dict:
    """Initialize SDK OS metadata before queries. On failure write receipt and raise."""
    out = Path(out)
    target = out/'runtime_metadata_initialization.json'
    if target.exists():
        raise FileExistsError('Metadata setup receipt already exists')
    out.mkdir(parents=True, exist_ok=True)
    receipt = {'version':'research_os_metadata_initialization_v1',
               'scope':'RESEARCH_PROCESS_STARTUP_OS_METADATA_ONLY', 'status':'STARTED',
               'task_or_gold_read':False, 'process_attempts':[], 'unexpected_side_effects':[],
               'observed_model_api_attempts':0, 'observed_database_attempts':0, 'observed_network_attempts':0,
               'calls':[], 'process_timeout_seconds':_PROCESS_TIMEOUT,
               'counter_scope':'PYTHON_AUDIT_AND_PROFILE_ENTRYPOINT_ATTEMPTS_NOT_NATIVE_IO_CERTIFICATION',
               'image_id':image_id if image_id and re.fullmatch(r'sha256:[0-9a-f]{64}',image_id) else None,
               'image_provenance_status':'PROVIDED_BY_LAUNCHER' if image_id and re.fullmatch(r'sha256:[0-9a-f]{64}',image_id) else 'NOT_PROVIDED',
               'cost_scope':'SEPARATE_STARTUP_COST_INCLUDED_IN_GRAPH_WARMUP_NOT_CASE_LATENCY',
               'limitations':['Python audit/profile guards do not certify arbitrary native-extension bypasses; exact pinned SDK metadata path and isolated worker required.',
                              'No permission is transferred to per-case process observation.']}
    started = time.perf_counter()
    failure = None
    acquired = _LOCK.acquire(blocking=False)
    try:
        if not acquired:
            raise MetadataInitializationError('Concurrent metadata setup forbidden')
        if os.getenv('SCIE_MODEL_GRAPH') != '1':
            raise MetadataInitializationError('Research graph setup only')
        if image_id is not None and receipt['image_id'] is None:
            raise MetadataInitializationError('Invalid launcher image identity')
        receipt['platform_cache_entries_before'] = len(platform._platform_cache)
        with _MetadataGuard(receipt) as guard:
            sdk = importlib.import_module('openai._base_client')
            original = sdk.get_platform
            receipt['sources'] = [_source(sdk), _source(platform), _source(importlib.import_module('distro'))]
            receipt['sdk_function_sha256'] = _sha(inspect.getsource(original).encode('utf8'))
            receipt['sdk_version'] = importlib.import_module('openai').__version__
            values = []
            for phase in ('first_call', 'cache_verification_call'):
                guard.phase = phase
                call_start = time.perf_counter()
                value = original()
                values.append(value)
                public_value = str(value) if str(value) in {'Linux','Windows','MacOS','iOS','Android','FreeBSD','OpenBSD','Unknown'} else None
                receipt['calls'].append({'phase':phase, 'latency_ms':(time.perf_counter()-call_start)*1000,
                                         'return_value':public_value, 'return_value_sha256':_sha(str(value).encode('utf8'))})
                if receipt['unexpected_side_effects']:
                    raise MetadataInitializationError('Metadata setup side effect rejected')
            # OtherPlatform is a fresh SDK value object without __eq__.
            # Compare its original rendered value and type, never replace it.
            if type(values[0]) is not type(values[1]) or str(values[0]) != str(values[1]) or sdk.get_platform is not original:
                raise MetadataInitializationError('Original SDK return/function changed')
        if receipt['unexpected_side_effects']:
            raise MetadataInitializationError('Metadata process incomplete or unsuccessful')
        receipt['platform_cache_entries_after'] = len(platform._platform_cache)
        receipt.update(status='INITIALIZED', cache_reuse_check='SAME_ORIGINAL_RETURN_NO_SECOND_CALL_PROCESS',
                       cache_owner='stdlib.platform; SDK get_platform itself is not cached')
    except BaseException as exc:
        receipt.update(status='FAILED_PRESERVED', error_type=type(exc).__name__)
        failure = exc
    finally:
        receipt['latency_ms'] = (time.perf_counter()-started)*1000
        receipt['guard_restored'] = _ACTIVE_GUARD is None
        if acquired:
            _LOCK.release()
        pending = target.with_suffix('.pending.json')
        pending.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf8')
        os.replace(pending, target)
    if failure is not None:
        raise MetadataInitializationError('Runtime metadata initialization failed; receipt preserved') from failure
    return receipt
