"""Add only independently pinned source286 provenance to new research clones."""
import csv
import json
from pathlib import Path
import subprocess
from .binding_snapshot import ROOT,TARGET_CONTAINER,digest
from .prepare_priority_sources import DATABASES,sql,write


def prepare(output):
    out=Path(output)
    if out.exists():raise FileExistsError('New lineage receipt required')
    source=ROOT/'outputs/rq_complete_20261104_v1/data/new20_source_lineage.csv'
    with source.open(encoding='utf8',newline='') as stream: rows=list(csv.DictReader(stream))
    proof=json.loads((ROOT/'data/source_inventory/s101_busan_west_20261105/port_area_inventory.json').read_text(encoding='utf8'))['source_proof']
    if len(rows)!=1 or rows[0]!={'dataset_id':'286','dataset_name':proof['dataset_name'],'source_sha256':proof['source_sha256']}:
        raise ValueError('Original source lineage does not match native proof')
    subprocess.run(['docker','cp',str(source),TARGET_CONTAINER+':/tmp/priority_source_lineage.csv'],capture_output=True,check=True,timeout=60)
    for db in DATABASES:
        sql(db,"""BEGIN;
CREATE TABLE IF NOT EXISTS public.s101_dataset(dataset_id bigint PRIMARY KEY,dataset_name text,source_sha256 text);
CREATE TEMP TABLE incoming_lineage(dataset_id bigint,dataset_name text,source_sha256 text);
COPY incoming_lineage FROM '/tmp/priority_source_lineage.csv' CSV HEADER;
DO $$ BEGIN IF EXISTS(SELECT 1 FROM incoming_lineage i JOIN public.s101_dataset t USING(dataset_id) WHERE to_jsonb(i) IS DISTINCT FROM to_jsonb(t)) THEN RAISE EXCEPTION 'Existing lineage conflict'; END IF; END $$;
INSERT INTO public.s101_dataset SELECT i.* FROM incoming_lineage i WHERE NOT EXISTS(SELECT 1 FROM public.s101_dataset t WHERE t.dataset_id=i.dataset_id);
COMMIT;""")
    write(out,{'status':'PREPARED','databases':list(DATABASES),'source_path':str(source),'source_sha256':digest(source),'source_rows':rows,'production_writes':False,'parent_writes':False})


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();prepare(a.output)
