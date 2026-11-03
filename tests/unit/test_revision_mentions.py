import copy,hashlib,json
from pathlib import Path
import pytest
from services.orchestrator import revision_mentions as module

def fixture():
    text='항해 안내: 부산항 입구.';name='부산항';start=text.index(name);h=hashlib.sha256(text.encode()).hexdigest()
    doc={'chunk_id':'pdf_span_v1_new','source_file':'Dataset/example.pdf','source_sha256':'a'*64,'page_no':3,'content':text,
        'metadata':{'retrieval_status':'ACTIVE','original_chunk_id':'old','supersedes_chunk_ids':['old'],
                    'content_sha256':h,'source_char_start':10,'source_locators':['page:3']}}
    link={'subject_id':doc['chunk_id'],'predicate':'mentionsPlaceName','object_id':'coastal_name:x','label':name,
        'authority':'retrieval_only','coordinate_authority':False,'provenance':{
            'old_chunk_id':'old','source_file':doc['source_file'],'source_sha256':'a'*64,'page_no':3,'source_locators':['page:3'],
            'content_sha256':h,'chunk_char_start':start,'chunk_char_end':start+len(name),
            'source_char_start':10+start,'source_char_end':10+start+len(name),'exact_quote':name,
            'name_reference':{'name':name,'source_id':'source:name','scope':'LEXICAL_NAME_ONLY_NOT_OBJECT_IDENTITY'}}}
    return doc,link

def test_literal_witness_is_only_lexical_not_spatial_authority():
    doc,link=fixture()
    assert module.validate_link(doc,link,'a'*64)
    assert 'geometry' not in link and link['coordinate_authority'] is False

@pytest.mark.parametrize('field',['text','page','sha','span','source_span','old_id','name','authority','status'])
def test_changed_current_document_or_unverified_claim_is_rejected(field):
    doc,link=fixture()
    if field=='text':doc['content']+='changed'
    if field=='page':doc['page_no']=4
    if field=='sha':doc['source_sha256']='b'*64
    if field=='span':link['provenance']['chunk_char_start']=0
    if field=='source_span':link['provenance']['source_char_end']=999
    if field=='old_id':doc['metadata']['supersedes_chunk_ids']=[]
    if field=='name':link['provenance']['name_reference']['name']='지도사항'
    if field=='authority':link['coordinate_authority']=True
    if field=='status':doc['metadata']['retrieval_status']='SUPERSEDED'
    assert not module.validate_link(doc,link,'a'*64)

def test_old_research_document_never_loads_new_receipt_or_source(monkeypatch):
    monkeypatch.setattr(module,'_load',lambda *a:pytest.fail('old research documents must not load runtime receipt'))
    result=module.links_for_documents([{'chunk_id':'old','content':'부산항'}])
    assert result['status']=='NOT_APPLICABLE' and result['links']==[]

def test_receipt_hash_is_mandatory(tmp_path,monkeypatch):
    doc,link=fixture();path=tmp_path/'receipt.json';path.write_text(json.dumps({'version':'pdf_revision_place_mentions.v1','links':[link]}))
    monkeypatch.setattr(module,'RECEIPT_SHA256',hashlib.sha256(path.read_bytes()).hexdigest());module._load.cache_clear()
    stat=path.stat();assert module._load(str(path),stat.st_size,stat.st_mtime_ns)[doc['chunk_id']]==[link]
    path.write_text('{}');stat=path.stat()
    with pytest.raises(ValueError,match='HASH_MISMATCH'):module._load(str(path),stat.st_size,stat.st_mtime_ns)

def test_real_receipt_exact_witnesses_match_current_audited_text():
    # Source receipt is an immutable runtime asset, audit export is optional.
    audit=module.ROOT/'outputs/embedding_resume_audit_20261103_v1/db_rows_without_vectors.json'
    if not audit.is_file():pytest.skip('Operational audit export unavailable')
    docs={r['chunk_id']:r for r in json.loads(audit.read_bytes())}
    path=module.ROOT/module.RECEIPT_RELATIVE
    assert hashlib.sha256(path.read_bytes()).hexdigest()==module.RECEIPT_SHA256
    receipt=json.loads(path.read_bytes())
    assert receipt['counts']['accepted_links']==826
    assert all(module.validate_link(docs[e['subject_id']],e,docs[e['subject_id']]['source_sha256']) for e in receipt['links'])
