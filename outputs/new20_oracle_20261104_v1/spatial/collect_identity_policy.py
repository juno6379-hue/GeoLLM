import os,json,hashlib
from pathlib import Path
import psycopg2
from psycopg2.extras import RealDictCursor
ROOT=Path('/app') if Path('/app').exists() else Path(__file__).resolve().parents[3]
OUT=ROOT/'outputs/new20_oracle_20261104_v1/spatial'
if (OUT/'identity_policy_receipt.json').exists():raise SystemExit('Preserve prior identity receipt')
old=json.loads((OUT/'db_snapshot_receipt.json').read_text(encoding='utf-8'))
sql="""SELECT feature_instance_id,feature_record_id,dataset_id,dataset_version_id,foid_agen,foid_fidn,foid_fids,feature_type_name,attributes,encode(ST_AsEWKB(geometry),'hex') AS ewkb_hex FROM projection.s101_feature_current WHERE dataset_id=%s AND feature_type_name='Obstruction' ORDER BY feature_instance_id"""
nearest_sql="""WITH source_rows AS (
 SELECT f.*, encode(ST_AsEWKB(geometry),'hex') AS ewkb_hex
 FROM projection.s101_feature_current f
 WHERE dataset_id=%s AND feature_type_name='Obstruction' AND geometry IS NOT NULL
), exact_duplicate_policy AS (
 SELECT *,ROW_NUMBER() OVER (
 PARTITION BY dataset_id,foid_agen,foid_fidn,foid_fids,
 CASE WHEN foid_agen IS NULL OR foid_fidn IS NULL OR foid_fids IS NULL THEN feature_instance_id ELSE NULL END,
 feature_type_name,ewkb_hex,attributes::text
 ORDER BY feature_instance_id) AS duplicate_rank FROM source_rows
), reference AS (SELECT ST_GeomFromText(%s,4326)::geography AS geometry)
SELECT f.feature_instance_id,f.feature_record_id,f.foid_agen,f.foid_fidn,f.foid_fids,
 ST_Distance(f.geometry::geography,r.geometry,true) AS distance_m
FROM exact_duplicate_policy f CROSS JOIN reference r WHERE duplicate_rank=1
ORDER BY distance_m,feature_instance_id LIMIT 3"""
with psycopg2.connect(os.environ['S101_DB_URL'],connect_timeout=5) as conn:
 conn.set_session(readonly=True,isolation_level='REPEATABLE READ')
 with conn.cursor(cursor_factory=RealDictCursor) as cur:
  cur.execute("SET LOCAL statement_timeout='12000ms'");cur.execute("SET LOCAL lock_timeout='3000ms'")
  cur.execute("SELECT txid_current_snapshot()::text snapshot,transaction_timestamp()::text transaction_time,current_setting('transaction_read_only') readonly,current_setting('transaction_isolation') isolation")
  transaction=dict(cur.fetchone())
  cur.execute(sql,(286,));rows=[dict(x) for x in cur.fetchall()]
  cur.execute(nearest_sql,(286,'POINT(128.9226361111128 35.02796666666533)'));nearest=[dict(x) for x in cur.fetchall()]
oldrows={r['feature_instance_id']:r for r in old['source_rows']}
fields=['feature_record_id','dataset_id','dataset_version_id','feature_type_name','attributes','ewkb_hex']
unchanged=len(rows)==len(oldrows) and all(all(r[k]==oldrows[r['feature_instance_id']][k] for k in fields) for r in rows)
groups={}
for r in rows:
 identity=tuple(r[k] for k in ('foid_agen','foid_fidn','foid_fids'))
 if None in identity:identity=('UNKNOWN',r['feature_instance_id'])
 groups.setdefault(str(identity),[]).append(r)
duplicates=[{'foid':key,'feature_ids':[r['feature_instance_id'] for r in g],'exact_content_equal':len({json.dumps({k:r[k] for k in ['feature_type_name','attributes','ewkb_hex']},sort_keys=True) for r in g})==1} for key,g in groups.items() if len(g)>1]
payload={'transaction':transaction,'matches_first_snapshot_contents':unchanged,'rows':rows,'duplicate_foid_groups':duplicates,'exact_duplicate_policy':'same dataset + same complete FOID + same feature type + EWKB bytes + attribute JSON; keep smallest feature_instance_id. Missing FOID never merged. No real-world facility merging.','nearest3_after_exact_dedup':nearest,'queries':[{'sql':sql,'parameters':[286]},{'sql':nearest_sql,'parameters':[286,'POINT(128.9226361111128 35.02796666666533)']}], 'human_policy_approval':'PENDING'}
(OUT/'identity_policy_receipt.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'unchanged':unchanged,'rows':len(rows),'duplicate_foid_groups':duplicates,'nearest3':nearest},ensure_ascii=False))
assert unchanged
