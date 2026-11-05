"""Freeze a verified new clone and current code without modifying parent runs."""
import argparse
import copy
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import subprocess
from .binding_snapshot import ROOT, TARGET_CONTAINER, digest, verify_files
from .freeze_comparison_sources import execution_files, verify_parent_for_new_code
from .prepare_priority_sources import DATABASES, export, write, sql,verify_original_target_rows
from .derive_execution_snapshot import safe_child, RELATION_KEYS


def freeze(preparation, database, output):
    prep=Path(preparation).resolve();out=Path(output).resolve()
    if database not in DATABASES or out.exists():raise ValueError('Explicit new clone and fresh destination required')
    if not out.is_relative_to(Path('E:/Marine_GeoLLM_ResearchSnapshots').resolve()):raise ValueError('E snapshot storage required')
    receipt=json.loads(prep.read_text(encoding='utf8'))
    if receipt.get('status')!='PREPARED_DATA_PENDING_ORACLE_AND_CODE_FREEZE':raise ValueError('Verified clone preparation required')
    clone=receipt['clones'][database]
    if not clone.get('parent_database_unchanged_after') or clone.get('status')!='DATA_VERIFIED':raise ValueError('Parent preservation not verified')
    source=Path(receipt['source']['csv']).resolve()
    if (not source.is_relative_to(Path('E:/Marine_GeoLLM_ResearchRuns').resolve())
            or digest(source)!=receipt['source']['sha256']):
        raise ValueError('Prepared original inventory export changed')
    csv.field_size_limit(10_000_000)
    with source.open(encoding='utf8',newline='') as stream:
        original_verification=verify_original_target_rows(list(csv.DictReader(stream)))
    parent_path=Path(clone['parent_manifest']);parent=json.loads(parent_path.read_text(encoding='utf8'))
    if digest(parent_path)!=clone['parent_sha256']:raise ValueError('Parent manifest changed')
    fresh=set(execution_files())
    lineage=ROOT/'outputs/rq_complete_20261104_v1/data/new20_source_lineage.csv'
    fresh.add(lineage)
    fresh.update((ROOT/'research/marine_geollm_scie/protocol').glob('priority_*'))
    changes=verify_parent_for_new_code(parent,parent_path.parent,fresh)
    pins={item['path']:copy.deepcopy(item) for item in parent['files']}
    for p in sorted(fresh):
        key=p.relative_to(ROOT).as_posix();pins[key]={'path':key,'sha256':digest(p),'role':'PRIORITY_NEW_EXECUTION_SOURCE'}
    result=copy.deepcopy(parent)
    result.update(status='VERIFYING',db_identity={'container':TARGET_CONTAINER,'database':database},files=list(pins.values()),
                  relations=copy.deepcopy(clone['relations']),loaded_verification=[],
                  original_source_inventory_verification=original_verification)
    if len(result['relations'])!=6 or {r['relation'] for r in result['relations']}!=set(RELATION_KEYS):raise ValueError('Exactly six relations required')
    result['execution_freeze']={'created_at':datetime.now(timezone.utc).isoformat(),'git_sha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'parent_manifest_path':str(parent_path),'parent_manifest_sha256':digest(parent_path),'explicit_execution_source_changes':changes,
        'preparation_receipt':str(prep),'preparation_receipt_sha256':digest(prep),'data_rebaselined':True,
        'data_change':'Original source286 full Obstruction and port-area inventories appended; no parent object replaced',
        'production_database_writes':False,'parent_database_writes':False,'old_run_outputs_reusable':False,'requires_full_eight_method_rerun':True}
    # New19 lineage refers to the same source286. Legacy also needs this original
    # source identity available to native validation, checked separately below.
    out.mkdir(parents=True)
    shutil.copyfile(prep,out/'preparation_receipt.json')
    def save():write(out/'snapshot_manifest.json',result)
    save()
    try:
        for record in result['relations']:
            destination=safe_child(out,record['csv_path'])
            actual=export(database,record,destination)
            if actual!=record['sha256']:raise ValueError('Actual clone data changed since preparation: '+record['relation'])
            result['loaded_verification'].append({'relation':record['relation'],'sha256':actual,'rows':record['rows'],'actual_db_roundtrip_verified':True})
            save()
        actual_lineage=out/'source_lineage.csv'
        sql(database,"BEGIN TRANSACTION READ ONLY; COPY (SELECT dataset_id,dataset_name,source_sha256 FROM public.s101_dataset ORDER BY dataset_id) TO STDOUT WITH CSV HEADER; COMMIT;",destination=actual_lineage)
        if digest(actual_lineage)!=digest(lineage):raise ValueError('Original source286 lineage differs')
        result['source_lineage']={'relation':'public.s101_dataset','path':lineage.relative_to(ROOT).as_posix(),'sha256':digest(lineage),'rows':1,'actual_db_verified':True}
        if digest(prep)!=result['execution_freeze']['preparation_receipt_sha256']:raise ValueError('Preparation receipt changed')
        if verify_parent_for_new_code(parent,parent_path.parent,fresh)!=changes:raise ValueError('Execution source changed during freeze')
        verify_files(result,out);result['status']='LOADED_VERIFIED';save()
    except BaseException as exc:
        result.update(status='FREEZE_FAILED',error_type=type(exc).__name__,error=str(exc));save();raise
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--preparation',required=True);p.add_argument('--database',choices=sorted(DATABASES),required=True);p.add_argument('--output',required=True)
    a=p.parse_args();print(freeze(a.preparation,a.database,a.output)['status'])
