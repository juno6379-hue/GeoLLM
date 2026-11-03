"""Offline PDF lexical-mention receipt rebuild from explicitly pinned audit exports.
No database, model, network, existing-edge mutation, or overwrite path.
"""
import argparse,collections,hashlib,json
from pathlib import Path

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):return json.loads(path.read_bytes())

def build(paths, pins):
    for key,path in paths.items():
        if sha(path)!=pins[key+'_sha256']:raise ValueError('INPUT_HASH_MISMATCH:'+key)
    names=read(paths['name_catalogue'])
    catalogue={}
    for item in sorted(names,key=lambda x:(x['name'],x['source_id'])):catalogue.setdefault(item['name'],item)
    proof=read(paths['source_audit'])
    if proof.get('completed') is not True or proof['failures'] or proof['checked_chunks']!=2215:raise ValueError('Source span audit not complete')
    verified={r['source_file']:r for r in proof['sources'] if r['failed']==0}
    rows=read(paths['observed_rows']);new={r['metadata']['original_chunk_id']:r for r in rows if r['metadata'].get('retrieval_status')=='ACTIVE'}
    nodes_path=paths['source_nodes'];edges_path=paths['source_edges']
    nodes={n['id']:n for n in map(json.loads,nodes_path.read_text(encoding='utf8').splitlines())}
    links=[];excluded=[];seen=set();candidates=0
    for edge in map(json.loads,edges_path.read_text(encoding='utf8').splitlines()):
        doc=new.get(edge.get('subject_id'))
        if not doc or edge.get('predicate')!='mentionsPlaceName':continue
        candidates+=1;node=nodes.get(edge['object_id'],{});name=node.get('name');meta=doc['metadata'];old=edge.get('provenance',{})
        reason=None
        if name not in catalogue:reason='NAME_NOT_IN_INDEPENDENT_SOURCE_NAME_CATALOGUE'
        elif not name or name not in doc['content']:reason='EXACT_NAME_SPAN_NOT_IN_REVISED_TEXT'
        elif old.get('source_sha256')!=doc['source_sha256'] or old.get('page_no')!=doc['page_no']:reason='ORIGINAL_SOURCE_PAGE_MISMATCH'
        elif verified.get(doc['source_file'],{}).get('source_sha256')!=doc['source_sha256']:reason='SOURCE_AUDIT_MISMATCH'
        elif hashlib.sha256(doc['content'].encode()).hexdigest()!=meta['content_sha256']:reason='CONTENT_HASH_MISMATCH'
        if reason:
            excluded.append({'old_chunk_id':edge['subject_id'],'new_chunk_id':doc['chunk_id'],'object_id':edge['object_id'],'label':name,'reason':reason});continue
        start=doc['content'].index(name);end=start+len(name);key=(doc['chunk_id'],edge['object_id'],start)
        if key in seen:continue
        seen.add(key);reference={**catalogue[name],'scope':'LEXICAL_NAME_ONLY_NOT_OBJECT_IDENTITY'}
        links.append({'subject_id':doc['chunk_id'],'predicate':'mentionsPlaceName','object_id':edge['object_id'],
            'label':name,'authority':'retrieval_only','coordinate_authority':False,'provenance':{
                'old_chunk_id':edge['subject_id'],'source_file':doc['source_file'],'source_sha256':doc['source_sha256'],
                'page_no':doc['page_no'],'source_locators':meta['source_locators'],'content_sha256':meta['content_sha256'],
                'chunk_char_start':start,'chunk_char_end':end,'source_char_start':meta['source_char_start']+start,
                'source_char_end':meta['source_char_start']+end,'exact_quote':doc['content'][start:end],
                'name_reference':reference}})
    receipt={'version':'pdf_revision_place_mentions.v1','source_audit_sha256':sha(paths['source_audit']),
        'observed_rows_sha256':sha(paths['observed_rows']),'source_edges_sha256':sha(edges_path),
        'source_nodes_sha256':sha(nodes_path),'name_catalogue_sha256':sha(paths['name_catalogue']),
        'scope':'SOURCE_BOUND_LITERAL_NAME_MENTION_NOT_REAL_WORLD_OBJECT_IDENTITY','links':links,'excluded':excluded,
        'counts':{'old_candidate_edges':candidates,'accepted_links':len(links),'accepted_chunks':len({r['subject_id'] for r in links}),
            'excluded_edges':len(excluded),'exclusion_reasons':dict(collections.Counter(r['reason'] for r in excluded))}}
    raw=json.dumps(receipt,ensure_ascii=False,indent=2).encode('utf8')
    if hashlib.sha256(raw).hexdigest()!=pins['receipt_sha256']:raise ValueError('RECEIPT_REPRODUCTION_MISMATCH')
    return raw

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pins',required=True,type=Path)
    for key in ('source-audit','observed-rows','source-edges','source-nodes','name-catalogue'):
        parser.add_argument('--'+key,required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    paths={key:getattr(args,key) for key in ('source_audit','observed_rows','source_edges','source_nodes','name_catalogue')}
    if args.output.exists():raise FileExistsError('OUTPUT_EXISTS_NO_OVERWRITE')
    raw=build(paths,read(args.pins))
    with args.output.open('xb') as stream:stream.write(raw)
    print(json.dumps({'output':str(args.output),'sha256':hashlib.sha256(raw).hexdigest()},ensure_ascii=False))

if __name__=='__main__':main()
