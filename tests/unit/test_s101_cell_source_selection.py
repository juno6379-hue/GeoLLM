import copy
import hashlib
import json
from pathlib import Path

import pytest
import yaml
from shapely.geometry import box

from services.orchestrator.s101_corpus import verify_s101_corpus
from services.orchestrator.s101_source_selection import select_registered_radius_source
from shared.schemas.agent import DataBinding

ROOT=Path(__file__).resolve().parents[2]
REGISTRY=yaml.safe_load((ROOT/'data/spatial_layer_registry.yaml').read_text(encoding='utf8'))['layers']
CELL='S101_cell_101KR005G3A44_Obstruction'
CONTRACT=REGISTRY[CELL]['corpus_contract']
MANIFEST=json.loads((ROOT/CONTRACT['source_asset']).read_text(encoding='utf8'))
BINDING=DataBinding(dataset_id=CELL,relation='projection.s101_feature_current',geometry_column='geometry',srid=4326)


class Cursor:
    def __init__(self):
        self.rows=[dict(r,geometry_valid=True) for r in copy.deepcopy(MANIFEST['rows'])]
        p=MANIFEST['source_proof']
        self.source=[(p['source_sha256'],p['dataset_name'],MANIFEST['source_scope']['geometry_wkt'])]
        self.calls=[]
    def execute(self,sql,params=None):
        self.calls.append((sql,params));self.target='geometry_valid' in sql
        self.description=[(k,) for k in self.rows[0]]
    def fetchall(self):return self.rows if self.target else self.source


def test_cell_inventory_verifies_full_target_membership_in_exact_cell():
    cursor=Cursor();r=verify_s101_corpus(cursor,BINDING,CONTRACT)
    assert r['status']=='VERIFIED' and r['row_count']==75
    assert r['source_dataset_ids']==[286] and r['absence_certified'] is False
    assert cursor.calls[-1][1]==(['Obstruction'],[286])
    assert 'AND dataset_id=ANY(%s)' in cursor.calls[-1][0]


@pytest.mark.parametrize('mutation',['scope','other_cell','missing','extra','geometry','source','target'])
def test_source_cell_tampering_cannot_authorize(mutation):
    contract=copy.deepcopy(CONTRACT);cursor=Cursor()
    if mutation=='scope':contract['source_dataset_ids']=[292]
    elif mutation=='other_cell':cursor.rows[0]['dataset_id']='292'
    elif mutation=='missing':cursor.rows.pop()
    elif mutation=='extra':cursor.rows.append(dict(cursor.rows[0],feature_instance_id='9999999'))
    elif mutation=='geometry':cursor.rows[0]['geometry_identity']='altered'
    elif mutation=='source':cursor.source=[('0'*64,cursor.source[0][1],cursor.source[0][2])]
    elif mutation=='target':contract['target_features']=['Wreck']
    assert verify_s101_corpus(cursor,BINDING,contract)['status']=='UNVERIFIED'


def test_selects_by_full_requested_area_and_exact_target_without_place_name():
    selected=select_registered_radius_source(REGISTRY,box(128.88,35.001,128.96,35.055),['Obstruction'])
    assert selected[0]==CELL
    assert select_registered_radius_source(REGISTRY,box(128.88,34.99,128.96,35.055),['Obstruction']) is None
    assert select_registered_radius_source(REGISTRY,box(128.88,35.001,128.96,35.055),['Wreck']) is None
    assert select_registered_radius_source(REGISTRY,box(131.8,37.2,131.9,37.3),['Obstruction']) is None


def test_registration_extends_to_other_regions_without_code_changes(tmp_path, monkeypatch):
    from services.orchestrator import s101_source_coverage
    from shapely import wkt
    # Synthetic original decoder fixture: tests generic selection, not original-file parsing.
    monkeypatch.setattr(s101_source_coverage, 'reconstruct_coverage', lambda raw, fid: (wkt.loads(raw.decode()), {}))
    layers={}
    for name,polygon in [('generic_large','POLYGON((10 10,20 10,20 20,10 20,10 10))'),
                         ('generic_small','POLYGON((14 14,16 14,16 16,14 16,14 14))')]:
        layer=copy.deepcopy(REGISTRY[CELL]);source=copy.deepcopy(MANIFEST)
        source['dataset_id']=name;source['source_scope']['geometry_wkt']=polygon
        asset=tmp_path/f'data/source_inventory/{name}.json';asset.parent.mkdir(parents=True,exist_ok=True)
        original=asset.with_suffix('.000');original.write_bytes(polygon.encode())
        source['source_proof']['source_asset']=original.relative_to(tmp_path).as_posix()
        source['source_proof']['source_sha256']=hashlib.sha256(original.read_bytes()).hexdigest()
        asset.write_text(json.dumps(source));contract=layer['corpus_contract'];contract['source_asset']=asset.relative_to(tmp_path).as_posix()
        contract['source_sha256']=hashlib.sha256(asset.read_bytes()).hexdigest();layers[name]=layer
    choice=select_registered_radius_source(layers,box(14.5,14.5,15.5,15.5),['Obstruction'],root=tmp_path)
    assert choice[0]=='generic_small'
    (tmp_path/'data/source_inventory/generic_small.000').write_bytes(b'changed original')
    assert select_registered_radius_source(layers,box(14.5,14.5,15.5,15.5),['Obstruction'],root=tmp_path)[0]=='generic_large'
    layers['generic_small']['corpus_contract']['source_sha256']='0'*64
    assert select_registered_radius_source(layers,box(14.5,14.5,15.5,15.5),['Obstruction'],root=tmp_path)[0]=='generic_large'


def test_spatial_statement_enforces_server_cell_scope():
    from services.orchestrator.s101_radius_execution import _statement,RadiusProblem
    templates=yaml.safe_load((ROOT/'data/query_template_registry.yaml').read_text(encoding='utf8'))['templates']
    statement=_statement(REGISTRY[CELL],templates['feature_search_by_radius'])
    assert 'WHERE dataset_id = ' in str(statement) and 'Literal(286)' in str(statement)
    bad=copy.deepcopy(REGISTRY[CELL]);bad['corpus_contract']['source_dataset_ids']=['286 OR TRUE']
    with pytest.raises(RadiusProblem):_statement(bad,templates['feature_search_by_radius'])
