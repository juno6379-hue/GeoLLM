"""Synthetic fixtures only: no real DB, model, GOLD, or holdout reads."""
import copy
import json
import socket
from pathlib import Path

import pytest

from research.marine_geollm_scie.runners import study_identity as identity
from research.marine_geollm_scie.runners import launch_model_graph as launch
from research.marine_geollm_scie.runners import discovery_status_isolation as discovery
from research.marine_geollm_scie.runners import model_graph_session as session
from research.marine_geollm_scie.baselines.execution_dsl import ResearchDatabase


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError('External operation forbidden')
    monkeypatch.setattr(socket.socket, 'connect', forbidden)
    monkeypatch.setattr(launch.subprocess, 'run', forbidden)
    monkeypatch.setattr(launch.subprocess, 'check_output', forbidden)


def legacy_fixture(tmp_path, monkeypatch):
    root=tmp_path/'workspace';external=tmp_path/'external_runs'
    path=root/'research/marine_geollm_scie/benchmark/query_cases_v1.jsonl'
    path.parent.mkdir(parents=True)
    cases=[{'case_id':f'CASE{i}','query':f'Synthetic request {i}','spatial_context':{}} for i in range(18)]
    path.write_text(''.join(json.dumps(c)+'\n' for c in cases),encoding='utf8')
    benchmark=external/'new_run/profiles/common_inputs.jsonl';benchmark.parent.mkdir(parents=True)
    profile={'research_database':'scie_priority_legacy_v1','reference_geometries':{'source_reference':{'crs':'EPSG:4326'}},'coverage':{'source':'finite'}}
    supplied=copy.deepcopy(cases)
    for case in supplied:
        case['spatial_context'].update(reference_geometries=profile['reference_geometries'],source_coverage=profile['coverage'])
    benchmark.write_text(''.join(json.dumps(c)+'\n' for c in supplied),encoding='utf8')
    profile.update(benchmark_inputs_path=str(benchmark),benchmark_inputs_sha256=launch.sha(benchmark))
    monkeypatch.setattr(launch,'ROOT',root)
    monkeypatch.setattr(launch,'EXTERNAL_RUN_ROOT',external)
    monkeypatch.setattr(discovery,'EXTERNAL_RUN_ROOT',external)
    return root,external,benchmark,profile,supplied


def test_exact_external_input_mount_is_a_single_readonly_file(tmp_path,monkeypatch):
    root,external,path,profile,cases=legacy_fixture(tmp_path,monkeypatch)
    actual,count=launch.validated_benchmark(profile,path)
    assert actual==path and count==18
    assert launch.validated_benchmark(profile)==(path,18)
    assert launch.benchmark_mount_args(actual)==['--mount',f'type=bind,source={path},target=/benchmark.jsonl,readonly']


@pytest.mark.parametrize('change',['missing_path','missing_sha','wrong_sha','wrong_path','outside_root','wrong_filename'])
def test_external_input_needs_exact_location_and_byte_pin(tmp_path,monkeypatch,change):
    root,external,path,profile,cases=legacy_fixture(tmp_path,monkeypatch)
    if change=='missing_path':profile.pop('benchmark_inputs_path')
    elif change=='missing_sha':profile.pop('benchmark_inputs_sha256')
    elif change=='wrong_sha':profile['benchmark_inputs_sha256']='0'*64
    elif change=='wrong_path':profile['benchmark_inputs_path']=str(path.parent/'other.jsonl')
    else:
        changed=(tmp_path/'outside/common_inputs.jsonl' if change=='outside_root' else path.parent/'arbitrary.jsonl')
        changed.parent.mkdir(exist_ok=True);changed.write_bytes(path.read_bytes());path=changed
        profile['benchmark_inputs_path']=str(path);profile['benchmark_inputs_sha256']=launch.sha(path)
    with pytest.raises(ValueError):launch.validated_benchmark(profile,path)


@pytest.mark.parametrize('change',['answer','per_case_geometry','query','order','missing'])
def test_even_repinned_legacy_external_requests_cannot_inject_answers_or_context(tmp_path,monkeypatch,change):
    root,external,path,profile,cases=legacy_fixture(tmp_path,monkeypatch)
    if change=='answer':cases[0]['spatial_gold']=['injected answer']
    elif change=='per_case_geometry':cases[0]['spatial_context']['geometry']={'type':'Point','coordinates':[1,2]}
    elif change=='query':cases[0]['query']='changed'
    elif change=='order':cases.reverse()
    else:cases.pop()
    path.write_text(''.join(json.dumps(c)+'\n' for c in cases),encoding='utf8')
    profile['benchmark_inputs_sha256']=launch.sha(path)
    with pytest.raises(ValueError):launch.validated_benchmark(profile,path)


def test_holdout_path_rejected_before_bytes_are_read(tmp_path,monkeypatch):
    root,external,path,profile,cases=legacy_fixture(tmp_path,monkeypatch)
    def forbidden(*args,**kwargs):raise AssertionError('No holdout read')
    monkeypatch.setattr(Path,'read_bytes',forbidden)
    monkeypatch.setattr(Path,'read_text',forbidden)
    with pytest.raises(ValueError,match='holdout'):
        launch.validated_benchmark(profile,external/'holdout_DO_NOT_READ/common_inputs.jsonl')


@pytest.mark.parametrize('database',['scie_priority_legacy_v1','scie_priority_new19_v1'])
def test_exact_new_clone_db_names_with_matching_snapshot(database):
    profile={'research_database':database}
    if database.endswith('new19_v1'):profile['study_contract']={'path':'pinned_by_other_gate'}
    snapshot={'db_identity':{'container':'marine-scie-pilot-db','database':database}}
    assert identity.database_for_profile(profile,snapshot)==database
    assert ResearchDatabase(database=database).database==database
    snapshot['db_identity']['database']='scie_model_v3'
    with pytest.raises(ValueError,match='mismatch'):identity.database_for_profile(profile,snapshot)


@pytest.mark.parametrize('database',['scie_priority_other_v1','scie_priority_legacy_v2','postgres','ocean_web'])
def test_new_db_support_is_not_a_wildcard(database):
    with pytest.raises(ValueError):ResearchDatabase(database=database)


def test_clone_study_cohort_contracts_cannot_be_crossed():
    with pytest.raises(ValueError,match='pinned study'):
        identity.database_for_profile({'research_database':'scie_priority_new19_v1'})
    with pytest.raises(ValueError,match='18-case'):
        identity.database_for_profile({'research_database':'scie_priority_legacy_v1','study_contract':{'path':'new-study'}})


@pytest.mark.parametrize('database',['scie_new20_v1','scie_priority_new19_v1'])
def test_additive_finite_source_does_not_silently_expand_old_study(database):
    from research.marine_geollm_scie.runners.prepare_new20_profiles import validate_finite_study_source
    old={'source_dataset_ids':[286],'target_features':['Obstruction'],'selected_only_ids':['518587'],'row_count':77}
    new=dict(old,target_features=['Obstruction','AnchorageArea','RestrictedArea','HarbourAreaAdministrative'],row_count=90)
    accepted,rejected=(old,new) if database=='scie_new20_v1' else (new,old)
    validate_finite_study_source(accepted,database)
    with pytest.raises(ValueError,match='source identity'):validate_finite_study_source(rejected,database)
    for key,value in [('source_dataset_ids',[2]),('selected_only_ids',[]),('row_count',0),('target_features',['Wreck'])]:
        with pytest.raises(ValueError,match='source identity'):
            validate_finite_study_source(dict(accepted,**{key:value}),database)


def test_worker_rechecks_input_bytes_before_any_runtime_initialization(tmp_path,monkeypatch):
    benchmark=tmp_path/'benchmark.jsonl';benchmark.write_text('changed')
    profile=tmp_path/'profile.json';profile.write_text(json.dumps({'benchmark_inputs_sha256':'0'*64}))
    snapshot=tmp_path/'snapshot.json';snapshot.write_text('{}')
    def forbidden(*args,**kwargs):raise AssertionError('Runtime before input verification')
    monkeypatch.setattr(session,'require_profile',forbidden)
    with pytest.raises(ValueError,match='Worker benchmark bytes'):
        session.main(benchmark,tmp_path/'out',profile,snapshot)


def test_external_discovery_only_mounts_two_leaves_and_preserves_sources(tmp_path,monkeypatch):
    root,external,path,profile,cases=legacy_fixture(tmp_path,monkeypatch)
    for relative in (*discovery.STATUS_FILES,discovery.TOUCH_FILE,*discovery.NEIGHBOURS):
        source=root/relative;source.parent.mkdir(parents=True,exist_ok=True);source.write_text('{}\n')
    out=external/'new_run/graph';out.mkdir(parents=True)
    receipt=discovery.prepare_discovery_status_isolation(root,out)
    args=discovery.worker_mount_args(receipt)
    assert len(args)==4 and args[::2]==['--mount','--mount']
    assert all('target=/work/outputs/graph/' in value for value in args[1::2])
    assert discovery.verify_discovery_status_isolation(root,out,receipt)['status']=='VERIFIED_ORIGINALS_UNCHANGED'
    with pytest.raises(ValueError,match='dedicated research'):
        discovery.prepare_discovery_status_isolation(root,tmp_path/'arbitrary')
    with pytest.raises(ValueError,match='dedicated research'):
        discovery.prepare_discovery_status_isolation(root,external)
