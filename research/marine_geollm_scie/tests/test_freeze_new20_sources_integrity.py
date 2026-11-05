"""Synthetic local files and mocked Docker COPY; no real DB/source access."""
import hashlib
import json
import socket
from pathlib import Path
from types import SimpleNamespace

import pytest

from research.marine_geollm_scie.runners import freeze_new20_sources as freeze
from research.marine_geollm_scie.runners import binding_snapshot


def sha(raw): return hashlib.sha256(raw).hexdigest()


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def forbidden(*args, **kwargs):raise AssertionError('External IO forbidden')
    monkeypatch.setattr(socket.socket,'connect',forbidden)


def fixture(tmp_path,monkeypatch,*,lineage_rows=1,projection_rows=77):
    monkeypatch.setattr(freeze,'ROOT',tmp_path)
    monkeypatch.setattr(binding_snapshot,'ROOT',tmp_path)
    parent_dir=tmp_path/'parent';parent_dir.mkdir()
    data=tmp_path/'outputs/rq_complete_20261104_v1/data';data.mkdir(parents=True)
    sidecar=tmp_path/'outputs/graph/kg_nodes_v2.jsonl';sidecar.parent.mkdir(parents=True);sidecar.write_bytes(b'{"id":"original"}\n')
    runtime=tmp_path/'runtime.py';runtime.write_bytes(b'print("fixed")\n')
    monkeypatch.setattr(freeze,'execution_files',lambda:[runtime])
    records=[];db_payload={}
    for relation in freeze.RELATION_KEYS:
        name=relation.replace('.','__')+'.csv'
        raw=b'id,value\n1,unchanged\n';(parent_dir/name).write_bytes(raw)
        records.append({'relation':relation,'csv_path':name,'sha256':sha(raw),'rows':1})
        db_payload[relation]=raw
    projection=b'id,value\n'+b''.join(f'{i},source\n'.encode() for i in range(projection_rows))
    db_payload['projection.s101_feature_current']=projection
    load={'database':'scie_new20_v1','source_csv_sha256':sha(projection),'coverage':{'kind':'FINITE_SOURCE'}}
    (data/'new20_load_receipt.json').write_text(json.dumps(load))
    lineage=b'dataset_id,dataset_name,source_sha256\n'+b''.join(f'{286+i},source,original-hash\n'.encode() for i in range(lineage_rows))
    lineage_path=data/'new20_source_lineage.csv';lineage_path.write_bytes(lineage)
    original={'status':'LOADED_VERIFIED','db_identity':{'container':'marine-scie-pilot-db','database':'scie_model_v3'},
              'relations':records,'files':[{'path':sidecar.relative_to(tmp_path).as_posix(),'sha256':sha(sidecar.read_bytes()),'role':'PARENT_KG'},
                                            {'path':'runtime.py','sha256':sha(runtime.read_bytes()),'role':'PARENT_CODE'}]}
    parent=parent_dir/'snapshot_manifest.json';parent.write_text(json.dumps(original))
    calls=[];hook={'callback':None}
    def copy_out(command,**kwargs):
        calls.append(command)
        assert command[command.index('-d')+1]=='scie_new20_v1'
        assert 'READ ONLY' in command[-1] and 'COPY (SELECT * FROM ' in command[-1]
        relation=next(r for r in db_payload if 'FROM '+r+' ORDER BY' in command[-1])
        kwargs['stdout'].write(db_payload[relation])
        if hook['callback']:hook['callback'](relation)
        return SimpleNamespace(returncode=0)
    def lineage_out(command,**kwargs):
        calls.append(command)
        assert 'BEGIN TRANSACTION READ ONLY' in command[-1]
        return lineage
    monkeypatch.setattr(freeze.subprocess,'run',copy_out)
    monkeypatch.setattr(freeze.subprocess,'check_output',lineage_out)
    return parent,sidecar,runtime,calls,hook,db_payload,lineage_path


def test_parent_kg_pins_survive_and_both_actual_counts_verified(tmp_path,monkeypatch):
    parent,sidecar,runtime,calls,hook,payload,lineage=fixture(tmp_path,monkeypatch)
    before=parent.read_bytes()
    result=freeze.freeze(tmp_path/'new',parent)
    pins={row['path']:row for row in result['files']}
    assert result['status']=='LOADED_VERIFIED'
    assert pins['outputs/graph/kg_nodes_v2.jsonl']['role']=='PARENT_KG'
    assert pins['runtime.py']['role']=='PARENT_CODE'
    assert result['source_lineage']['rows']==1 and result['source_lineage']['actual_db_verified']
    assert next(r for r in result['relations'] if r['relation'].startswith('projection.'))['rows']==77
    assert result['derivation']['parent_manifest_sha256']==sha(before)
    assert parent.read_bytes()==before and len(calls)==7


def test_parent_source_change_cannot_be_refrozen(tmp_path,monkeypatch):
    parent,sidecar,runtime,calls,hook,payload,lineage=fixture(tmp_path,monkeypatch)
    runtime.write_bytes(b'changed before new freeze')
    with pytest.raises(ValueError,match='Mounted source file changed'):
        freeze.freeze(tmp_path/'new',parent)
    assert calls==[]


@pytest.mark.parametrize('target',['parent_manifest','parent_kg','runtime'])
def test_mutation_during_copy_is_preserved_failure(tmp_path,monkeypatch,target):
    parent,sidecar,runtime,calls,hook,payload,lineage=fixture(tmp_path,monkeypatch)
    chosen={'parent_manifest':parent,'parent_kg':sidecar,'runtime':runtime}[target]
    def mutate(relation):
        chosen.write_bytes(chosen.read_bytes()+b'\n');hook['callback']=None
    hook['callback']=mutate
    with pytest.raises(ValueError):freeze.freeze(tmp_path/'new',parent)
    result=json.loads((tmp_path/'new/snapshot_manifest.json').read_text())
    assert result['status']=='FREEZE_FAILED'
    assert len(list((tmp_path/'new').glob('*.csv')))==6


def test_actual_lineage_hash_mismatch_stops(tmp_path,monkeypatch):
    parent,sidecar,runtime,calls,hook,payload,lineage=fixture(tmp_path,monkeypatch)
    monkeypatch.setattr(freeze.subprocess,'check_output',lambda *args,**kwargs:b'wrong csv\n')
    with pytest.raises(ValueError,match='Original source lineage changed'):
        freeze.freeze(tmp_path/'new',parent)


@pytest.mark.parametrize('lineage_rows,projection_rows,reason',[(2,77,'one-row'),(1,76,'77 rows')])
def test_declared_count_is_not_substitute_for_actual_csv_count(tmp_path,monkeypatch,lineage_rows,projection_rows,reason):
    parent,*_=fixture(tmp_path,monkeypatch,lineage_rows=lineage_rows,projection_rows=projection_rows)
    with pytest.raises(ValueError,match=reason):freeze.freeze(tmp_path/'new',parent)
