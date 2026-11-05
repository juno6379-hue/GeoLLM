"""Offline tests for original-source and pre-model Oracle gates."""
import copy
import hashlib
import json
from pathlib import Path

import pytest
from shapely.geometry import Polygon,Point

from research.marine_geollm_scie.runners import prepare_priority_sources as source
from research.marine_geollm_scie.runners import supervise_priority_k1 as supervisor
from research.marine_geollm_scie.runners.derive_execution_snapshot import RELATION_KEYS


def dump(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value),encoding='utf8')


def source_fixture(tmp_path,monkeypatch):
    import yaml
    from services.orchestrator import s101_source_coverage
    monkeypatch.setattr(source,'ROOT',tmp_path)
    scope=Polygon([(0,0),(2,0),(2,2),(0,2),(0,0)])
    monkeypatch.setattr(s101_source_coverage,'reconstruct_coverage',lambda *a:(scope,{}))
    layers={};actual=[]
    for index,(folder,name,feature) in enumerate([
        ('s101_busan_west_20261103','obstruction_inventory.json','Obstruction'),
        ('s101_busan_west_20261105','port_area_inventory.json','AnchorageArea')],1):
        relative='data/source_inventory/'+folder+'/'+name
        original=tmp_path/'data/source_inventory'/folder/'original.000'
        original.parent.mkdir(parents=True,exist_ok=True);original.write_bytes(b'synthetic original')
        geometry=Point(index,index).wkb_hex
        row={'feature_instance_id':str(index),'dataset_id':'286','dataset_version_id':'286',
             'feature_type_name':feature,'feature_type_code':index,'attributes':{'value':'1'},'geometry_identity':'\\x'+geometry}
        manifest={'source_proof':{'source_asset':original.relative_to(tmp_path).as_posix(),'source_sha256':source.digest(original),
                                 'feature_record_id':29,'coverage_feature_instance_id':99},'rows':[row]}
        path=tmp_path/relative;dump(path,manifest)
        layers[str(index)]={'corpus_contract':{'source_asset':relative,'source_sha256':source.digest(path)}}
        actual.append({**row,'feature_type_code':str(index),'attributes':json.dumps(row['attributes']),'geometry':geometry})
    registry=tmp_path/'data/spatial_layer_registry.yaml';registry.write_text(yaml.safe_dump({'layers':layers}),encoding='utf8')
    actual.append({'feature_instance_id':'99','dataset_id':'286','feature_type_name':'DataCoverage','geometry':scope.wkb_hex})
    return actual


def test_live_source_additions_match_pinned_original_inventories(tmp_path,monkeypatch):
    rows=source_fixture(tmp_path,monkeypatch)
    proof=source.verify_original_target_rows(rows)
    assert proof['status']=='VERIFIED_ORIGINAL_INVENTORIES' and proof['target_rows']==2


@pytest.mark.parametrize('change',['attributes','geometry','type','missing','extra','duplicate','coverage','manifest','original'])
def test_count_or_label_match_cannot_replace_original_identity(tmp_path,monkeypatch,change):
    rows=source_fixture(tmp_path,monkeypatch)
    if change=='attributes':rows[0]['attributes']='{"value":"2"}'
    elif change=='geometry':rows[0]['geometry']=Point(9,9).wkb_hex
    elif change=='type':rows[0]['feature_type_name']='RestrictedArea'
    elif change=='missing':rows.pop(0)
    elif change=='extra':rows.append(dict(rows[0],feature_instance_id='200'))
    elif change=='duplicate':rows.append(dict(rows[0]))
    elif change=='coverage':rows[-1]['geometry']=Point(0,0).wkb_hex
    elif change=='manifest':
        p=tmp_path/'data/source_inventory/s101_busan_west_20261103/obstruction_inventory.json'
        p.write_text(p.read_text()+' ')
    else:(tmp_path/'data/source_inventory/s101_busan_west_20261103/original.000').write_bytes(b'changed')
    with pytest.raises(ValueError):source.verify_original_target_rows(rows)


def oracle_fixture(tmp_path,monkeypatch):
    monkeypatch.setattr(supervisor.engine,'ROOT',tmp_path)
    folder=tmp_path/'oracle';folder.mkdir()
    snapshot=tmp_path/'snapshot.json'
    relations=[{'relation':name,'rows':1,'sha256':hashlib.sha256(name.encode()).hexdigest()} for name in RELATION_KEYS]
    db={'container':'marine-scie-pilot-db','database':'scie_priority_legacy_v1'}
    dump(snapshot,{'db_identity':db,'relations':relations})
    evidence=[]
    for database in ['scie_model_v3','scie_priority_legacy_v1']:
        p=folder/(database+'.json');dump(p,{'transaction':{'database':database,'read_only':'on','isolation':'repeatable read'}})
        evidence.append({'path':p.name,'sha256':supervisor.engine.sha(p)})
    sql=folder/'independent_oracle.sql';sql.write_text('synthetic readonly query')
    evidence.append({'path':sql.name,'sha256':supervisor.engine.sha(sql)})
    original=tmp_path/'development_source.json';original.write_text('{}')
    oracle={'cohort':'legacy18','status':'PASS','inputs_unchanged':True,'identity':{'old_rows_preserved':True},
        'snapshot_binding':{'status':'VERIFIED','manifest_path':str(snapshot),'manifest_sha256':supervisor.engine.sha(snapshot),
            'manifest_unchanged':True,'db_identity':db,
            'relations':[dict(relation=r['relation'],expected_sha256=r['sha256'],actual_sha256=r['sha256'],
                rows=1,actual_rows=1,verified=True) for r in relations]},
        'evidence_pins':evidence,'input_pins':{'development_source.json':supervisor.engine.sha(original)},
        'old_checks':[{'passed':True}],'clone_checks':[{'passed':True}],
        'oracle_sql_sha256':supervisor.engine.sha(sql)}
    path=folder/'validation.json';dump(path,oracle)
    config={'cohorts':{'legacy18':{'snapshot':str(snapshot)}}}
    return path,oracle,config


def test_oracle_gate_pins_snapshot_sql_raw_receipts_and_original_inputs(tmp_path,monkeypatch):
    path,oracle,config=oracle_fixture(tmp_path,monkeypatch)
    cohort,pins=supervisor.validate_oracle_receipt(path,config)
    assert cohort=='legacy18' and len(pins)==5
    assert path in pins


@pytest.mark.parametrize('change',['unbound','snapshot','database','actual_sha','actual_rows','missing_relation',
    'duplicate_relation','empty_checks','failed_check','raw_tamper','wrong_transaction','input_tamper','missing_input','sql_sha'])
def test_pass_label_cannot_bypass_actual_oracle_bindings(tmp_path,monkeypatch,change):
    path,oracle,config=oracle_fixture(tmp_path,monkeypatch)
    binding=oracle['snapshot_binding']
    if change=='unbound':oracle.pop('snapshot_binding')
    elif change=='snapshot':binding['manifest_sha256']='0'*64
    elif change=='database':binding['db_identity']=dict(binding['db_identity'],database='scie_model_v3')
    elif change=='actual_sha':binding['relations'][0]['actual_sha256']='0'*64
    elif change=='actual_rows':binding['relations'][0]['actual_rows']=2
    elif change=='missing_relation':binding['relations'].pop()
    elif change=='duplicate_relation':binding['relations'][-1]=binding['relations'][0]
    elif change=='empty_checks':oracle['clone_checks']=[]
    elif change=='failed_check':oracle['clone_checks'][0]['passed']=False
    elif change in {'raw_tamper','wrong_transaction'}:
        p=path.parent/'scie_priority_legacy_v1.json'
        dump(p,{'transaction':{'database':'scie_priority_legacy_v1','read_only':'off','isolation':'repeatable read'}})
        if change=='wrong_transaction':
            next(pins for pins in oracle['evidence_pins'] if pins['path']==p.name)['sha256']=supervisor.engine.sha(p)
    elif change=='input_tamper':(tmp_path/'development_source.json').write_text('changed')
    elif change=='missing_input':oracle['input_pins']={}
    else:oracle['oracle_sql_sha256']='0'*64
    dump(path,oracle)
    with pytest.raises(ValueError):supervisor.validate_oracle_receipt(path,config)


def test_missing_fault_contract_fails_preflight_before_models(tmp_path,monkeypatch):
    profile=tmp_path/'baseline.json';dump(profile,{})
    config={'cohorts':{'legacy18':{'baseline_profile':str(profile)}},'faults':str(tmp_path/'missing'),'rq3_contract':str(tmp_path/'missing_rq3')}
    with pytest.raises(FileNotFoundError):supervisor.validate_diagnostic_contracts(config)
