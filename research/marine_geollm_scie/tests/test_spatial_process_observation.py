"""Offline harmless child processes; no model, API, SQL or network calls."""
import asyncio
from contextlib import contextmanager
import os
import subprocess
import sys
import pytest

from research.marine_geollm_scie.runners.spatial_execution_observer import SpatialExecutionObserver
from research.marine_geollm_scie.runners.reliability_telemetry import ReliabilityObserver


@contextmanager
def profiled(cls=SpatialExecutionObserver):
    observer=cls('offline-process-test')
    old=sys.getprofile()
    try:
        sys.setprofile(observer.profile)
        yield observer
    finally:
        sys.setprofile(old)
        observer.complete=True


def assert_unknown(observer):
    result=observer.result()
    assert result['observation_complete'] is False
    assert result['execution_attempted'] is None
    assert result['execution_succeeded'] is None
    assert result['sql_executed'] is None
    assert result['instrumentation_issues']==['SUBPROCESS_OUTSIDE_OBSERVATION']
    events=[e for e in observer.events if e['kind']=='process_launch_attempted']
    assert events and all(e['observation']=='ATTEMPT_ONLY_NOT_PROOF_OF_SPAWN_OR_GIS' for e in events)
    assert all('args' not in e and 'env' not in e for e in events)


@pytest.mark.parametrize('constructor',[
    lambda:subprocess.CompletedProcess(['never-launched'],0),
    lambda:subprocess.CalledProcessError(1,['never-launched']),
    lambda:subprocess.TimeoutExpired(['never-launched'],1),
    lambda:ProcessLookupError('never-launched'),
])
def test_result_and_exception_objects_are_not_launches(constructor):
    with profiled() as observer: constructor()
    assert observer.result()['observation_complete'] is True
    assert observer.result()['execution_attempted'] is False
    assert observer.instrumentation_issues==[]


@pytest.mark.parametrize('cls',[SpatialExecutionObserver,ReliabilityObserver])
def test_real_popen_remains_unknown(cls):
    with profiled(cls) as observer:
        with subprocess.Popen([sys.executable,'-c','pass'],stdout=subprocess.PIPE,stderr=subprocess.PIPE) as child:
            assert child.wait(timeout=15)==0
    assert_unknown(observer)


def test_failed_popen_is_still_an_attempt(tmp_path):
    with profiled() as observer:
        with pytest.raises(OSError): subprocess.Popen([str(tmp_path/'does-not-exist-executable')])
    assert_unknown(observer)


def test_popen_subclass_cannot_hide_launch():
    class Child(subprocess.Popen): pass
    with profiled() as observer:
        with Child([sys.executable,'-c','pass']) as child: assert child.wait(timeout=15)==0
    assert_unknown(observer)


@pytest.mark.parametrize('shell',[False,True])
def test_async_launch_attempts_remain_unknown(shell):
    async def run():
        if shell:
            child=await asyncio.create_subprocess_shell('exit 0')
        else:
            child=await asyncio.create_subprocess_exec(sys.executable,'-c','pass')
        assert await asyncio.wait_for(child.wait(),15)==0
    with profiled() as observer: asyncio.run(run())
    assert_unknown(observer)
    assert any(e.get('origin','').startswith('asyncio.subprocess.') for e in observer.events)


def test_failed_async_launch_remains_unknown(tmp_path):
    async def run():
        with pytest.raises(OSError):
            await asyncio.create_subprocess_exec(str(tmp_path/'missing-async-executable'))
    with profiled() as observer: asyncio.run(run())
    assert_unknown(observer)


def test_os_system_c_call_cannot_hide_launch():
    with profiled() as observer: assert os.system('exit 0')==0
    assert_unknown(observer)
    assert any(e.get('origin') in {'nt.system','posix.system','os.system'} for e in observer.events)


def test_missing_execv_is_still_an_attempt(tmp_path):
    missing=str(tmp_path/'never-existing-exec-target')
    with profiled() as observer:
        with pytest.raises(OSError): os.execv(missing,[missing])
    assert_unknown(observer)


def test_spawnv_launch_remains_unknown():
    with profiled() as observer:
        assert os.spawnv(os.P_WAIT,sys.executable,[sys.executable,'-c','pass'])==0
    assert_unknown(observer)


@pytest.mark.skipif(not hasattr(os,'posix_spawn'),reason='POSIX-only entrypoint')
def test_native_posix_spawn_attempt():
    with profiled() as observer:
        pid=os.posix_spawn(sys.executable,[sys.executable,'-c','pass'],os.environ.copy())
        assert os.waitpid(pid,0)[1]==0
    assert_unknown(observer)


def test_args_and_environment_not_copied_into_receipt():
    secret='DO_NOT_RETAIN_FAKE_SECRET'
    with profiled() as observer:
        subprocess.run([sys.executable,'-c','pass',secret],env={**os.environ,'FAKE_TOKEN':secret},check=True)
    assert_unknown(observer)
    assert secret not in str(observer.events)


def test_process_upstream_stack_is_bounded_and_symbol_only():
    def dependency_metadata_probe():
        private_local='DO_NOT_RECORD_LOCAL_VALUE'
        assert private_local
        return subprocess.run([sys.executable,'-c','pass'],check=True)
    def caller(depth):
        if depth: return caller(depth-1)
        return dependency_metadata_probe()
    with profiled() as observer: caller(25)
    events=[e for e in observer.events if e['kind']=='process_launch_attempted']
    assert events and any(e['caller_stack_truncated'] for e in events)
    assert any(any(f['function']=='dependency_metadata_probe' for f in e['caller_stack']) for e in events)
    for event in events:
        assert 1 <= len(event['caller_stack']) <= 16
        assert all(set(frame)=={'module','function','line'} for frame in event['caller_stack'])
    assert 'DO_NOT_RECORD_LOCAL_VALUE' not in str(events)
    assert_unknown(observer)
