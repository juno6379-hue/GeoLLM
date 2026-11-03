"""Verified lexical mentions for revised PDF chunks, never spatial identity."""
import copy,hashlib,json
from functools import lru_cache
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
RECEIPT_RELATIVE='data/source_verification/pdf_mentions_20261103_v1.json'
RECEIPT_SHA256='fcae5f84876d72548a672c53ffdcdf8b0c06f387e6d69a32cc599f89bae69706'

@lru_cache(maxsize=2)
def _load(path,size,mtime):
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=RECEIPT_SHA256:raise ValueError('RECEIPT_HASH_MISMATCH')
    data=json.loads(raw)
    if data.get('version')!='pdf_revision_place_mentions.v1':raise ValueError('RECEIPT_SCHEMA_MISMATCH')
    grouped={}
    for link in data['links']:grouped.setdefault(link['subject_id'],[]).append(link)
    return grouped

@lru_cache(maxsize=64)
def _file_sha(path,size,mtime):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def validate_link(document,link,source_hash):
    meta=document.get('metadata') or {};p=link.get('provenance') or {};content=document.get('content')
    if not isinstance(content,str) or link.get('predicate')!='mentionsPlaceName':return False
    if link.get('authority')!='retrieval_only' or link.get('coordinate_authority') is not False:return False
    if link.get('subject_id')!=document.get('chunk_id') or meta.get('retrieval_status')!='ACTIVE':return False
    if p.get('old_chunk_id')!=meta.get('original_chunk_id') or p.get('old_chunk_id') not in meta.get('supersedes_chunk_ids',[]):return False
    if any(p.get(k)!=document.get(k) for k in ('source_file','source_sha256','page_no')):return False
    if source_hash!=p.get('source_sha256') or p.get('source_locators')!=meta.get('source_locators'):return False
    if hashlib.sha256(content.encode()).hexdigest()!=p.get('content_sha256') or p.get('content_sha256')!=meta.get('content_sha256'):return False
    start,end=p.get('chunk_char_start'),p.get('chunk_char_end');base=meta.get('source_char_start')
    if any(type(v) is not int for v in (start,end,base)) or not 0<=start<end<=len(content):return False
    if p.get('source_char_start')!=base+start or p.get('source_char_end')!=base+end:return False
    name=link.get('label');reference=p.get('name_reference') or {}
    return (bool(name) and content[start:end]==p.get('exact_quote')==name and reference.get('name')==name and
            reference.get('scope')=='LEXICAL_NAME_ONLY_NOT_OBJECT_IDENTITY' and bool(reference.get('source_id')))

def links_for_documents(documents):
    candidates=[d for d in documents if str(d.get('chunk_id','')).startswith('pdf_span_v1_')]
    if not candidates:return {'status':'NOT_APPLICABLE','links':[],'rejected':[]}
    path=ROOT/RECEIPT_RELATIVE
    try:
        stat=path.stat();index=_load(str(path),stat.st_size,stat.st_mtime_ns)
    except (OSError,ValueError,KeyError,TypeError):return {'status':'UNAVAILABLE','links':[],'rejected':['RECEIPT_UNAVAILABLE_OR_INVALID']}
    links=[];rejected=[]
    for doc in candidates:
        matching=index.get(doc['chunk_id'],[])
        if not matching:continue
        # No source file read for an unrelated/old research chunk.
        try:
            source=(ROOT/doc['source_file']).resolve()
            if not source.is_relative_to(ROOT.resolve()):raise ValueError('SOURCE_PATH_ESCAPE')
            stat=source.stat();digest=_file_sha(str(source),stat.st_size,stat.st_mtime_ns)
            for link in matching:
                if validate_link(doc,link,digest):links.append(copy.deepcopy(link))
                else:rejected.append({'chunk_id':doc['chunk_id'],'reason':'CURRENT_DOCUMENT_WITNESS_MISMATCH'})
        except (OSError,ValueError,KeyError,TypeError):rejected.append({'chunk_id':doc['chunk_id'],'reason':'SOURCE_UNAVAILABLE_OR_INVALID'})
    return {'status':'VERIFIED' if not rejected else 'PARTIAL','links':links,'rejected':rejected,
            'receipt_sha256':RECEIPT_SHA256,'coordinate_authority':False}
