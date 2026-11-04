import json,os,hashlib
from pathlib import Path
import psycopg2
from psycopg2.extras import RealDictCursor
out=Path('outputs/new20_oracle_20261104_v1/evidence/selected_raw_identity.json')
assert not out.exists()
result={'statements':[]}
with psycopg2.connect(os.environ['S101_DB_URL'],connect_timeout=4) as conn:
 conn.set_session(readonly=True,isolation_level='REPEATABLE READ')
 with conn.cursor(cursor_factory=RealDictCursor) as cur:
  cur.execute("SET LOCAL statement_timeout='4000ms'")
  for key,sql in [('datasets','SELECT dataset_id,dataset_name,source_sha256 FROM public.s101_dataset WHERE dataset_id IN (2,286) ORDER BY dataset_id'),
                  ('selected','SELECT feature_instance_id,feature_record_id,dataset_id,dataset_version_id,foid_agen,foid_fidn,foid_fids,feature_type_name,attributes,ST_AsGeoJSON(geometry,15)::jsonb AS geometry FROM projection.s101_feature_current WHERE feature_instance_id IN (518587,923647) ORDER BY feature_instance_id')]:
   cur.execute(sql);result[key]=[dict(r) for r in cur.fetchall()];result['statements'].append(sql)
result['script_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in result.items() if k!='statements'},ensure_ascii=False))
