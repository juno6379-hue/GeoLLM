"""Synthetic development fixtures only: no real GOLD, holdout, DB or models."""
import copy
import json
import socket
from pathlib import Path

import pytest

from research.marine_geollm_scie.runners import study_identity as identity
from research.marine_geollm_scie.runners import eight_method_runner as eight
from research.marine_geollm_scie.runners import launch_model_graph as launch


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError('Offline identity test forbids external calls')
    monkeypatch.setattr(socket.socket,'connect',forbidden)


def fixture_study(tmp_path,monkeypatch,count=19):
    monkeypatch.setattr(identity,'ROOT',tmp_path)
    folder=tmp_path/'research/marine_geollm_scie/benchmark/synthetic_development'
    folder.mkdir(parents=True)
    cases=[{'case_id':f'TEST_{i:02d}','query':f'Query {i}',
            'spatial_context':{'selected_features':[{'feature_instance_id':100+i}]},
            'equivalence_group':f'pair_{i//2}'} for i in range(count)]
    queries=folder/'requests.jsonl'
    queries.write_text(''.join(json.dumps(c)+'\n' for c in cases),encoding='utf-8')
    manifest={'schema_version':'new20_development_measurement/v1','contains_gold_answers':False,
              'files':[{'path':queries.name,'sha256':identity.sha(queries)}],
              'queries_file':queries.name,'case_ids':[c['case_id'] for c in cases],'case_count':count}
    path=folder/'manifest.json';path.write_text(json.dumps(manifest),encoding='utf-8')
    profile={'study_contract':{'path':path.relative_to(tmp_path).as_posix(),'sha256':identity.sha(path)},
             'benchmark_sha256':identity.sha(path),'research_database':'scie_new20_v1'}
    return profile,cases,path,queries


@pytest.mark.parametrize('count',[19,16])
def test_new_case_layers_pin_every_field_order_and_hash(tmp_path,monkeypatch,count):
    profile,cases,path,queries=fixture_study(tmp_path,monkeypatch,count)
    assert identity.study_cases(profile)==cases
    assert identity.validate_case_inputs(profile,cases)==count
    assert identity.expected_case_count(profile)==count
    assert identity.verify_benchmark(profile,path.parent)['case_count']==count
    assert identity.database_for_profile(profile,{'db_identity':{'container':'marine-scie-pilot-db','database':'scie_new20_v1'}})=='scie_new20_v1'


@pytest.mark.parametrize('change',['context','query','order','missing','extra','metadata','bool_for_number','null_context'])
def test_new_requests_reject_all_unpinned_semantic_changes(tmp_path,monkeypatch,change):
    profile,cases,path,queries=fixture_study(tmp_path,monkeypatch)
    changed=copy.deepcopy(cases)
    if change=='context': changed[0]['spatial_context']['selected_features'][0]['feature_instance_id']=999
    elif change=='query': changed[0]['query']+=' '
    elif change=='order': changed[0],changed[1]=changed[1],changed[0]
    elif change=='missing': changed.pop()
    elif change=='extra': changed.append(dict(changed[-1],case_id='EXTRA'))
    elif change=='metadata': changed[0]['equivalence_group']='replacement'
    elif change=='bool_for_number': changed[0]['spatial_context']['selected_features'][0]['feature_instance_id']=True
    elif change=='null_context': changed[0]['spatial_context']=None
    with pytest.raises(ValueError,match='Exact pinned'):
        identity.validate_case_inputs(profile,changed)


def test_json_types_are_not_python_boolean_numeric_equality():
    assert identity.canonical_case_inputs([{'v':True}])!=identity.canonical_case_inputs([{'v':1}])
    with pytest.raises(ValueError):
        identity.canonical_case_inputs([{'v':float('nan')}])


def test_new_manifest_and_source_file_hash_changes_fail(tmp_path,monkeypatch):
    profile,cases,path,queries=fixture_study(tmp_path,monkeypatch)
    queries.write_text(queries.read_text()+'\n',encoding='utf-8')
    with pytest.raises(ValueError,match='Study input changed'): identity.study_cases(profile)
    path.write_text(path.read_text()+'\n',encoding='utf-8')
    with pytest.raises(ValueError,match='Study manifest changed'): identity.study_cases(profile)


def test_legacy18_original_identity_remains_and_context_overlay_is_unchanged():
    original=[{'case_id':f'LEGACY_{i}','query':f'Original {i}'} for i in range(18)]
    supplied=[dict(row,spatial_context={'source_ref':'same frozen common source'}) for row in original]
    assert identity.validate_case_inputs({},supplied,original)==18
    assert identity.expected_case_count({})==18
    assert identity.database_for_profile({})=='scie_model_v3'
    for changed in (supplied[:-1],list(reversed(supplied)),[dict(supplied[0],query='changed')]+supplied[1:]):
        with pytest.raises(ValueError,match='18 queries'):
            identity.validate_case_inputs({},changed,original)


@pytest.mark.parametrize('database',['postgres','geollm','ocean_web','scie_unknown','scie_model_v3/../postgres',''])
def test_database_strict_allowlist(database):
    with pytest.raises(ValueError): identity.database_for_profile({'research_database':database})


def test_new_database_requires_contract_and_exact_snapshot_identity():
    with pytest.raises(ValueError,match='pinned study'): identity.database_for_profile({'research_database':'scie_new20_v1'})
    with pytest.raises(ValueError,match='identity mismatch'):
        identity.database_for_profile({}, {'db_identity':{'container':'other-host','database':'scie_model_v3'}})


def test_holdout_path_is_rejected_without_reading_any_bytes(tmp_path,monkeypatch):
    monkeypatch.setattr(identity,'ROOT',tmp_path)
    profile={'study_contract':{'path':'research/marine_geollm_scie/benchmark/holdout_DO_NOT_READ/manifest.json','sha256':'0'*64}}
    def forbid_read(*args,**kwargs): raise AssertionError('Holdout must not be read')
    monkeypatch.setattr(Path,'read_bytes',forbid_read)
    monkeypatch.setattr(Path,'read_text',forbid_read)
    with pytest.raises(ValueError,match='Development study'): identity.study_cases(profile)
    with pytest.raises(ValueError,match='holdout'):
        eight.run(tmp_path/'out',tmp_path/'absent_profile',tmp_path/'holdout_DO_NOT_READ')


def test_launcher_rejects_new_context_before_any_docker_command(tmp_path,monkeypatch):
    profile,cases,path,queries=fixture_study(tmp_path,monkeypatch)
    monkeypatch.setattr(launch,'ROOT',tmp_path)
    snapshot=tmp_path/'snapshot.json';snapshot.write_text('{}')
    profile['snapshot_manifest_sha256']=launch.sha(snapshot)
    profile_file=tmp_path/'profile.json';profile_file.write_text(json.dumps(profile))
    changed=copy.deepcopy(cases);changed[0]['spatial_context']={}
    request_file=tmp_path/'altered.jsonl';request_file.write_text(''.join(json.dumps(c)+'\n' for c in changed))
    monkeypatch.setattr(launch,'validate_profile',lambda *args:None)
    monkeypatch.setattr(launch,'verify_files',lambda *args:None)
    def docker_forbidden(*args,**kwargs): raise AssertionError('Docker before input validation')
    monkeypatch.setattr(launch.subprocess,'run',docker_forbidden)
    monkeypatch.setattr(launch.subprocess,'check_output',docker_forbidden)
    with pytest.raises(ValueError,match='Exact pinned'):
        launch.main(tmp_path/'out',snapshot,profile_file,request_file)
    assert not (tmp_path/'out').exists()


def test_eight_runner_rejects_separately_pinned_but_noncanonical_context(tmp_path,monkeypatch):
    profile,cases,path,queries=fixture_study(tmp_path,monkeypatch)
    changed=copy.deepcopy(cases);changed[0]['spatial_context']={'selected_features':[]}
    request_file=tmp_path/'altered.jsonl';request_file.write_text(''.join(json.dumps(c)+'\n' for c in changed))
    # Even a matching secondary profile-input hash must not replace canonical
    # study context. This is the exact bypass caught in independent review.
    profile['execution_identity']={'benchmark_inputs_sha256':eight.digest(request_file)}
    profile_file=tmp_path/'profile.json';profile_file.write_text(json.dumps(profile))
    monkeypatch.setattr(eight,'ensure_identity',lambda *args:None)
    with pytest.raises(ValueError,match='Exact pinned'):
        eight.run(tmp_path/'out',profile_file,path.parent,inputs=request_file)
    assert not (tmp_path/'out').exists()


@pytest.mark.parametrize('change',['context','order'])
def test_imported_p1_must_preserve_new_study_source_requests(tmp_path,monkeypatch,change):
    profile,cases,path,queries=fixture_study(tmp_path,monkeypatch,16)
    profile.update(execution_identity={'benchmark_inputs_sha256':'benchmark'},snapshot_manifest={'sha256':'snapshot'},
                   p1_profile_sha256='profile',model='fake',model_digest='digest',execution_source_hashes={'dummy':'x'})
    out=tmp_path/'p1';out.mkdir()
    manifest={'worker_exit_code':0,'observed_rows':16,'source_unchanged_after':True,
              'benchmark_sha256':'benchmark','snapshot_manifest_sha256':'snapshot','profile_sha256':'profile',
              'model_profile':{'model_digests':{'fake':'digest'}},'source_hashes':{'dummy':'x'}}
    (out/'model_graph_manifest.json').write_text(json.dumps(manifest))
    raw=[{'case_id':c['case_id'],'query':c['query'],'source_case':copy.deepcopy(c)} for c in cases]
    if change=='context': raw[0]['source_case']['spatial_context']={}
    else: raw.reverse()
    raw_file=out/'production_rows.jsonl';raw_file.write_text(''.join(json.dumps(r)+'\n' for r in raw))
    monkeypatch.setattr(eight,'digest',lambda *args:'x')
    with pytest.raises(ValueError,match='Exact pinned'):
        eight.verified_p1(raw_file,profile,cases)
