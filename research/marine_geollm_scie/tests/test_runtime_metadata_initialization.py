import importlib
import json
import os
import platform
from pathlib import Path
import socket
import subprocess
import sys
import threading
import types

import pytest
from research.marine_geollm_scie.runners import runtime_metadata_initialization as metadata
from research.marine_geollm_scie.runners.spatial_execution_observer import SpatialExecutionObserver


@pytest.fixture(autouse=True)
def research_env(monkeypatch):
    monkeypatch.setenv('SCIE_MODEL_GRAPH','1')


def receipt(out):
    return json.loads((out/'runtime_metadata_initialization.json').read_text(encoding='utf8'))


def test_actual_original_sdk_function_and_return_are_preserved(tmp_path):
    sdk=importlib.import_module('openai._base_client')
    original=sdk.get_platform
    old_popen=subprocess.Popen
    old_run=subprocess.run
    result=metadata.initialize_runtime_metadata(tmp_path,image_id='sha256:'+'a'*64)
    assert result['status']=='INITIALIZED'
    assert result['calls'][0]['return_value']==result['calls'][1]['return_value']==str(original())
    assert sdk.get_platform is original
    assert subprocess.Popen is old_popen and subprocess.run is old_run
    assert sys.getprofile() is None and threading.getprofile() is None
    assert result['observed_model_api_attempts']==result['observed_database_attempts']==result['observed_network_attempts']==0
    assert len(result['sources'])==3 and result['image_provenance_status']=='PROVIDED_BY_LAUNCHER'
    assert result['task_or_gold_read'] is False and result['guard_restored'] is True


def test_warm_repeat_has_no_process_and_preserves_cache(tmp_path):
    first=metadata.initialize_runtime_metadata(tmp_path/'first')
    second=metadata.initialize_runtime_metadata(tmp_path/'second')
    assert second['process_attempts']==[]
    assert first['calls'][0]['return_value']==second['calls'][0]['return_value']


def test_receipt_cannot_overwrite_previous_run(tmp_path):
    metadata.initialize_runtime_metadata(tmp_path)
    before=(tmp_path/'runtime_metadata_initialization.json').read_bytes()
    with pytest.raises(FileExistsError):metadata.initialize_runtime_metadata(tmp_path)
    assert (tmp_path/'runtime_metadata_initialization.json').read_bytes()==before


def test_research_guard_failure_is_preserved(tmp_path,monkeypatch):
    monkeypatch.delenv('SCIE_MODEL_GRAPH')
    with pytest.raises(metadata.MetadataInitializationError):metadata.initialize_runtime_metadata(tmp_path)
    assert receipt(tmp_path)['status']=='FAILED_PRESERVED'


def test_network_attempt_cannot_be_swallowed_by_sdk(tmp_path,monkeypatch):
    # get_platform catches Exception and returns Unknown; violation must still fail setup.
    monkeypatch.setattr(platform,'platform',lambda:socket.create_connection(('127.0.0.1',9),timeout=.1))
    with pytest.raises(metadata.MetadataInitializationError):metadata.initialize_runtime_metadata(tmp_path)
    r=receipt(tmp_path)
    assert r['observed_network_attempts']>=1 and r['status']=='FAILED_PRESERVED'
    assert r['guard_restored'] is True
    assert sys.getprofile() is None and metadata._ACTIVE_GUARD is None


def test_unexpected_command_never_reaches_popen(tmp_path,monkeypatch):
    marker=tmp_path/'MUST_NOT_EXIST'
    monkeypatch.setattr(platform,'platform',lambda:subprocess.run([sys.executable,'-c',f'open({str(marker)!r},"w").close()']))
    with pytest.raises(metadata.MetadataInitializationError):metadata.initialize_runtime_metadata(tmp_path)
    assert not marker.exists()
    assert any(v['kind']=='UNAPPROVED_COMMAND' for v in receipt(tmp_path)['unexpected_side_effects'])


def test_shell_even_uname_is_forbidden(tmp_path,monkeypatch):
    monkeypatch.setattr(platform,'platform',lambda:subprocess.run('uname -p',shell=True))
    with pytest.raises(metadata.MetadataInitializationError):metadata.initialize_runtime_metadata(tmp_path)
    assert any(v['kind']=='UNAPPROVED_COMMAND' for v in receipt(tmp_path)['unexpected_side_effects'])


@pytest.mark.parametrize('extra',[
    {'preexec_fn':lambda:None}, {'pass_fds':(1,)}, {'start_new_session':True},
    {'env':{}}, {'cwd':'.'}, {'executable':'uname'}, {'shell':False},
])
def test_uname_does_not_allow_other_execution_options(tmp_path,monkeypatch,extra):
    monkeypatch.setattr(platform,'platform',lambda:subprocess.check_output(
        ['uname','-p'],stderr=subprocess.DEVNULL,text=True,encoding='utf8',**extra))
    with pytest.raises(metadata.MetadataInitializationError):metadata.initialize_runtime_metadata(tmp_path)
    assert any(v['kind']=='UNAPPROVED_COMMAND' for v in receipt(tmp_path)['unexpected_side_effects'])


def test_original_popen_alias_cannot_bypass_guard(tmp_path,monkeypatch):
    old_popen=subprocess.Popen
    monkeypatch.setattr(platform,'platform',lambda:old_popen([sys.executable,'-c','pass']))
    with pytest.raises(metadata.MetadataInitializationError):metadata.initialize_runtime_metadata(tmp_path)
    assert any(v['kind']=='UNAPPROVED_PROCESS_ENTRY' for v in receipt(tmp_path)['unexpected_side_effects'])


@pytest.mark.parametrize('module_name,func,expected',[
    ('psycopg2','connect','observed_database_attempts'),
    ('openai.resources.responses.responses','create','observed_model_api_attempts'),
])
def test_db_and_model_entry_are_rejected_before_body(tmp_path,monkeypatch,module_name,func,expected):
    module=types.ModuleType(module_name)
    exec(f'def {func}():\n    raise AssertionError("BODY_MUST_NOT_RUN")',module.__dict__)
    monkeypatch.setattr(platform,'platform',getattr(module,func))
    with pytest.raises(metadata.MetadataInitializationError):metadata.initialize_runtime_metadata(tmp_path)
    assert receipt(tmp_path)[expected]==1


def test_case_subprocess_still_unknown_after_startup(tmp_path):
    metadata.initialize_runtime_metadata(tmp_path)
    observer=SpatialExecutionObserver('after-startup')
    try:
        sys.setprofile(observer.profile)
        subprocess.run([sys.executable,'-c','pass'],check=True)
    finally:sys.setprofile(None)
    observer.complete=True
    assert observer.result()['observation_complete'] is False
    assert observer.result()['execution_succeeded'] is None


def test_failed_setup_restores_original_functions(tmp_path,monkeypatch):
    original_popen=subprocess.Popen
    original_run=subprocess.run
    with monkeypatch.context() as patch:
        patch.setattr(platform,'platform',lambda:os.system('exit 0'))
        with pytest.raises(metadata.MetadataInitializationError):metadata.initialize_runtime_metadata(tmp_path/'failure')
    assert subprocess.Popen is original_popen and subprocess.run is original_run
    assert metadata._ACTIVE_GUARD is None and sys.getprofile() is None
    assert metadata.initialize_runtime_metadata(tmp_path/'retry')['status']=='INITIALIZED'


def test_arbitrary_other_platform_value_is_hash_only(tmp_path,monkeypatch):
    monkeypatch.setattr(platform,'system',lambda:'CustomOS')
    monkeypatch.setattr(platform,'platform',lambda:'DO_NOT_RETAIN_ARBITRARY_HOST_METADATA')
    result=metadata.initialize_runtime_metadata(tmp_path)
    assert all(c['return_value'] is None and len(c['return_value_sha256'])==64 for c in result['calls'])
    assert 'do_not_retain' not in json.dumps(result).lower()
