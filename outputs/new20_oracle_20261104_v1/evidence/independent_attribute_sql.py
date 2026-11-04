"""Independent operational evidence oracle: raw IDs/attributes, no executor imports."""
import os,json,hashlib,datetime
from pathlib import Path
import psycopg2
from psycopg2.extras import RealDictCursor
out=Path('outputs/new20_oracle_20261104_v1/evidence');out.mkdir(parents=True,exist_ok=True)
receipt={'scope':'OPERATIONAL_READ_ONLY_ORACLE_NOT_PAPER_GOLD','collected_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'statements':[],'rows':{},'errors':[]}
with psycopg2.connect(os.environ['S101_DB_URL'],connect_timeout=4) as conn:
    conn.set_session(readonly=True,isolation_level='REPEATABLE READ')
    with conn.cursor(cursor_factory=RealDictCursor) as cur:
        cur.execute("SET LOCAL statement_timeout='4000ms'")
        cur.execute("SHOW transaction_read_only")
        receipt['transaction_read_only']=cur.fetchone()['transaction_read_only']
        for relation in ('projection.s101_feature_current','projection.s101_feature_valid'):
            sql=f'SELECT feature_instance_id, feature_type_name, dataset_version_id, attributes FROM {relation} WHERE feature_instance_id IN (518587,923647) ORDER BY feature_instance_id'
            cur.execute(sql)
            receipt['statements'].append(sql);receipt['rows'][relation]=[dict(r) for r in cur.fetchall()]
receipt['script_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
target=out/'independent_attribute_sql_receipt.json'
with target.open('x',encoding='utf8') as f:json.dump(receipt,f,ensure_ascii=False,indent=2)
print(json.dumps(receipt['rows'],ensure_ascii=False))
