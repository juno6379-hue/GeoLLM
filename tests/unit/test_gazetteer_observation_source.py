"""Gazetteer display source checks retain full-CSV identity requirements."""
import csv
import hashlib
import io
from pathlib import Path

import pytest

from services.orchestrator.execution_observation import _source_surfaces
from services.orchestrator.gazetteer_corpus import SOURCE_ASSET, SOURCE_SHA256, SOURCE_COPY


def fixture():
    raw=(Path(__file__).resolve().parents[2]/SOURCE_COPY).read_bytes()
    row=next(row for row in csv.DictReader(io.StringIO(raw.decode('cp949'))) if row.get('공간정보') and row.get('지명명'))
    row.update(source_id=hashlib.sha256(f"marine_gazetteer_mof|{row['공간정보일련번호']}|{row['지명명']}".encode()).hexdigest()[:24],
        source='serving.marine_gazetteer_current',dataset_id='marine_gazetteer',layer_id='marine_gazetteer_mof',
        query_execution_id='fixture-execution',result_id='result:fixture-execution',
        provenance={'source_asset':SOURCE_ASSET,'source_sha256':SOURCE_SHA256,'native_srid':5179,'encoding':'cp949'})
    source={'status':'VERIFIED','dataset_id':'marine_gazetteer','relation':'serving.marine_gazetteer_current',
            'source_asset':SOURCE_ASSET,'source_sha256':SOURCE_SHA256,
            'verification':'full_csv_membership_attributes_provenance_postgis_geometry'}
    qec={'data_bindings':[{'dataset_id':'marine_gazetteer','relation':'serving.marine_gazetteer_current'}],
         'provenance':{'coverage_validation':{'sources':[source]}}}
    structured={'source_layers':[{'layer_id':'marine_gazetteer','physical_table':'serving.marine_gazetteer_current'}],
                'verified_sources':[source], 'features':[row],
                'query_execution_id':'fixture-execution','result_id':'result:fixture-execution'}
    return structured,qec,row,source


def test_verified_csv_identity_supports_source_rows_without_inventing_s101_dataset_ids():
    structured,qec,_,_=fixture()
    assert _source_surfaces(structured,{},qec)=='VERIFIED_NATIVE_BINDING'


@pytest.mark.parametrize('mutation',['source_id','csv_name','hash','source_asset','srid','encoding','execution_id','verification','relation'])
def test_gazetteer_source_mismatch_cannot_display_verified_counts(mutation):
    structured,qec,row,source=fixture()
    if mutation=='source_id':row['source_id']='injected'
    elif mutation=='csv_name':row['지명명']='altered'
    elif mutation=='hash':row['provenance']['source_sha256']='0'*64
    elif mutation=='source_asset':row['provenance']['source_asset']='untrusted.csv'
    elif mutation=='srid':row['provenance']['native_srid']=4326
    elif mutation=='encoding':row['provenance']['encoding']='utf8'
    elif mutation=='execution_id':row['query_execution_id']='stale'
    elif mutation=='verification':source['verification']='model_claim'
    elif mutation=='relation':row['source']='untrusted.relation'
    assert _source_surfaces(structured,{},qec)!='VERIFIED_NATIVE_BINDING'
