import json,hashlib,struct
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2]
if (OUT/'original_foid_policy_v2.json').exists():raise SystemExit('Preserve prior derivation')
g=json.loads((OUT/'original_and_gis_check_v2.json').read_text(encoding='utf-8'))
db=json.loads((OUT/'db_snapshot_receipt.json').read_text(encoding='utf-8'))
identity=json.loads((OUT/'identity_policy_receipt.json').read_text(encoding='utf-8'))
raw=(ROOT/g['original_source_path']).read_bytes();ddr=raw[:int(raw[:5])]
descriptor=b'AGEN!FIDN!FIDS\x1f(b12,b14,b12)';assert descriptor in ddr
original={r['record_id']:r for r in g['original_features']}
row_by_id={r['feature_instance_id']:r for r in db['source_rows']}
identity_by_id={r['feature_instance_id']:r for r in identity['rows']}
mapped=[]
for match in g['original_vs_db_geometry']:
 ident=match['feature_instance_id']
 if ident not in row_by_id:continue
 assert len(match['matches_original_record_ids'])==1
 record=original[match['matches_original_record_ids'][0]]
 payload=bytes.fromhex(record['foid_field_hex']);assert len(payload)==8
 agency,fidn,fids=struct.unpack('<HIH',payload)
 assert identity_by_id[ident]['foid_fidn']==fidn
 mapped.append({'feature_instance_id':ident,'original_FRID':record['record_id'],'original_FOID':{'AGEN':agency,'FIDN':fidn,'FIDS':fids},'original_foid_hex':record['foid_field_hex'],'geometry_ewkb_sha256':row_by_id[ident]['geometry_ewkb_sha256'],'attributes_sha256':hashlib.sha256(json.dumps(row_by_id[ident]['attributes'],sort_keys=True).encode()).hexdigest(),'geometry_topological_equal':True,'geometry_comparison_method':'Shapely.equals; vertex ordering/duplicate vertices and EWKB byte equivalence are not asserted','database_FIDN_match':True})
groups={}
for r in mapped:
 key=tuple(r['original_FOID'][k] for k in ('AGEN','FIDN','FIDS'))
 groups.setdefault(str(key),[]).append(r)
duplicates=[{'FOID':key,'ids':[r['feature_instance_id'] for r in group],'exact_geometry_and_attributes':len({(r['geometry_ewkb_sha256'],r['attributes_sha256']) for r in group})==1} for key,group in groups.items() if len(group)>1]
assert len(mapped)==75
result={'source_sha256':g['original_source_sha256'],'source_path':g['original_source_path'],'ddr_descriptor':descriptor.decode('ascii'),'ddr_byte_offset':ddr.index(descriptor),'decoder':'little-endian uint16,uint32,uint16 according to original DDR FOID descriptor','matched_rows':mapped,'raw_complete_FOID_count':len(mapped),'database_incomplete_FOID_count':sum(any(r[k] is None for k in ('foid_agen','foid_fidn','foid_fids')) for r in identity['rows']),'duplicate_original_FOID_groups':duplicates,'deduplication_effect':'NONE_ALL_ORIGINAL_FOID_UNIQUE' if not duplicates else 'REVIEW_REQUIRED','facility_merge_performed':False,'policy_approval':'HUMAN_PENDING','nearest3_dedup_order':identity['nearest3_after_exact_dedup'],'sql_and_original_dedup_equal':not duplicates,'lineage_limit':'DB feature_record_id is an internal row identifier, not original FRID. Mapping uses independently decoded original geometry with topological equality (one-to-one) and raw FIDN matching.'}
(OUT/'original_foid_policy_v2.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:result[k] for k in ('raw_complete_FOID_count','database_incomplete_FOID_count','duplicate_original_FOID_groups','deduplication_effect','sql_and_original_dedup_equal')}))
