import copy
import json
from pathlib import Path

import pytest

from research.marine_geollm_scie.runners import derive_expanded_fault_contract as derive
from research.marine_geollm_scie.runners.expanded_fault_runner import load_contract

PARENT=derive.ROOT/'research/marine_geollm_scie/fixtures/rq2_rq4_expanded_20261103_v3'


@pytest.mark.parametrize('mutation',['ids','geometry','attributes','distance'])
def test_changed_truth_cannot_silently_become_new_gold(mutation):
    _,oracles,_=load_contract(PARENT)
    old=oracles['WRECK_A'];new=copy.deepcopy(old['rows'])
    if mutation=='ids':new[0]['source_id']='other'
    elif mutation=='geometry':new[0]['geometry_sha256']='a'*64
    elif mutation=='attributes':new[0]['attributes']={}
    else:new[0]['distance_m']+=1
    result=derive.compare_oracle(old,new,old['parameters'])
    assert result['passed'] is False and result['issues']


def test_original_three_oracles_independently_match_pyproj():
    _,oracles,_=load_contract(PARENT)
    assert [len(value['rows']) for value in oracles.values()]==[4,5,4]
    for old in oracles.values():
        result=derive.compare_oracle(old,copy.deepcopy(old['rows']),old['parameters'])
        assert result['passed'] is True
        assert result['max_postgis_pyproj_distance_delta_m']<derive.DISTANCE_TOLERANCE_M


def prepared(tmp_path,monkeypatch):
    original,oracles,_=load_contract(PARENT)
    snapshot=tmp_path/'snapshot.json'
    payload={'db_identity':{'container':'marine-scie-pilot-db','database':'scie_priority_legacy_v1'},
        'relations':[{'relation':'projection.s101_feature_current','rows':25357,'sha256':'b'*64}]}
    snapshot.write_text(json.dumps(payload))
    profile={'research_database':'scie_priority_legacy_v1',
        'snapshot_manifest':{'path':str(snapshot),'sha256':derive.sha(snapshot)}}
    profile_path=tmp_path/'profile.json';profile_path.write_text(json.dumps(profile))
    monkeypatch.setattr(derive,'verify_files',lambda *_:None)
    calls=[]
    def oracle(database,record,params):
        calls.append(database)
        old=next(item for item in oracles.values() if item['parameters']==params)
        return copy.deepcopy(old['rows']),{'readonly':True,'test_fixture':True,'database':database}
    monkeypatch.setattr(derive,'independent_oracle',oracle)
    monkeypatch.setattr(derive,'native_clean_checks',lambda *_:[{'passed':True,'scope':'test_fixture'}])
    return profile_path,original,calls


def test_derivation_preserves_all_69_cases_and_uses_new_database(tmp_path,monkeypatch):
    profile,original,calls=prepared(tmp_path,monkeypatch)
    before={p.name:derive.sha(p) for p in PARENT.iterdir() if p.is_file()}
    output=tmp_path/'derived'
    result=derive.derive(profile,PARENT,output)
    assert result['status']=='READY_FOR_FROZEN_MODEL_RUN'
    contract,oracles,_=load_contract(output)
    assert contract['cases']==original['cases'] and len(contract['cases'])==69
    assert contract['snapshot_manifest']!=original['snapshot_manifest']
    assert calls==['scie_priority_legacy_v1']*3
    assert {p.name:derive.sha(p) for p in PARENT.iterdir() if p.is_file()}==before
    assert all(value['old_truth_comparison']['passed'] for value in oracles.values())


def test_native_failure_does_not_invalidate_or_modify_independent_oracle(tmp_path,monkeypatch):
    profile,_,_=prepared(tmp_path,monkeypatch)
    monkeypatch.setattr(derive,'native_clean_checks',lambda *_:[{'passed':False,'scope':'test_fixture'}])
    output=tmp_path/'blocked'
    with pytest.raises(ValueError,match='Native clean'):derive.derive(profile,PARENT,output)
    assert derive.read(output/'manifest.json')['status']=='BLOCKED_NATIVE_CLEAN_CONTROL'
    assert all(value['passed'] for value in derive.read(output/'oracle_comparison.json').values())
    assert not (output/'contract.json').exists()


def test_changed_oracle_blocks_before_native_executor(tmp_path,monkeypatch):
    profile,_,_=prepared(tmp_path,monkeypatch)
    real=derive.independent_oracle
    def changed(*args):
        rows,proof=real(*args);rows.pop();return rows,proof
    monkeypatch.setattr(derive,'independent_oracle',changed)
    def forbidden(*_):raise AssertionError('Native executor must not define changed truth')
    monkeypatch.setattr(derive,'native_clean_checks',forbidden)
    output=tmp_path/'blocked'
    with pytest.raises(ValueError,match='Original Oracle truth'):derive.derive(profile,PARENT,output)
    assert derive.read(output/'manifest.json')['status']=='BLOCKED_ORACLE_CHANGED'
    assert not (output/'contract.json').exists()


def test_holdout_path_rejected_before_read():
    with pytest.raises(ValueError,match='Holdout'):derive.read('no_such_holdout/path')
