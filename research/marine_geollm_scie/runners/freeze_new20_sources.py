"""Freeze the isolated New20 finite source DB without replacing old snapshots."""
import argparse,copy,csv,io,json,subprocess
from pathlib import Path
from .binding_snapshot import ROOT,digest,verify_files
from .freeze_comparison_sources import execution_files
from .derive_execution_snapshot import RELATION_KEYS,safe_child
def freeze(output,parent):
 out=Path(output).resolve();parent=Path(parent).resolve()
 if out.exists():raise FileExistsError('Fresh New20 snapshot required')
 parent_hash=digest(parent)
 old=json.loads(parent.read_text(encoding='utf8'))
 load_path=ROOT/'outputs/rq_complete_20261104_v1/data/new20_load_receipt.json'
 load=json.loads(load_path.read_text(encoding='utf8'))
 if (old.get('status')!='LOADED_VERIFIED' or old.get('db_identity')!={'container':'marine-scie-pilot-db','database':'scie_model_v3'}
     or load.get('database')!='scie_new20_v1'):
  raise ValueError('Verified parent and explicit New20 research database required')
 relations=old.get('relations',[])
 if (len(relations)!=6 or {r['relation'] for r in relations}!=set(RELATION_KEYS)
     or len({r['csv_path'] for r in relations})!=6):
  raise ValueError('Exactly six unique frozen parent relations required')
 verify_files(old,parent.parent)
 out.mkdir(parents=True)
 manifest=copy.deepcopy(old);manifest.update(status='VERIFYING',db_identity={'container':'marine-scie-pilot-db','database':'scie_new20_v1'},loaded_verification=[],
  derivation={'scope':'NEW20_SEPARATE_FINITE_SOURCE_STUDY','parent_manifest_sha256':parent_hash,'parent_data_unchanged':True,'parent_source_pins_preserved':True,'source_selection':'source286 full Obstruction75 and DataCoverage1; source2 Wreck518587 exact lookup only','old_results_reusable':False,'production_writes':False},projection_snapshot=load)
 files=set(execution_files())
 lineage=ROOT/'outputs/rq_complete_20261104_v1/data/new20_source_lineage.csv'
 files.add(lineage)
 files.add(load_path)
 for directory in ['research/marine_geollm_scie/benchmark/new20_development_20261104_v1']:
  files.update(p for p in (ROOT/directory).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
 files.update((ROOT/'research/marine_geollm_scie/protocol').glob('*ablation*.json'))
 # Do not discard parent KG/evidence/data sidecars, or rebaseline a changed
 # parent asset after observations. The additional study changes data scope,
 # not the implementation/source bytes used by the first cohort.
 pins={}
 for entry in old.get('files',[]):
  key=entry['path']
  if key in pins:raise ValueError('Duplicate parent source pin')
  safe_child(ROOT,key)
  pins[key]=copy.deepcopy(entry)
 for p in sorted(files):
  key=p.relative_to(ROOT).as_posix();actual=digest(p)
  if key in pins and pins[key]['sha256']!=actual:
   raise ValueError('Parent source mutation cannot be re-frozen: '+key)
  if key not in pins:pins[key]={'path':key,'sha256':actual,'role':'NEW_STUDY_FROZEN_SOURCE'}
 manifest['files']=list(pins.values())
 def save():(out/'snapshot_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
 save()
 try:
  for r in manifest['relations']:
   relation=r['relation'];key=RELATION_KEYS[relation];dest=safe_child(out,r['csv_path']);dest.parent.mkdir(parents=True,exist_ok=True)
   statement="BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY; SET LOCAL statement_timeout='180s'; COPY (SELECT * FROM "+relation+' ORDER BY '+key+') TO STDOUT WITH CSV HEADER; COMMIT;'
   with dest.open('xb') as f:subprocess.run(['docker','exec','marine-scie-pilot-db','psql','-X','-q','-v','ON_ERROR_STOP=1','-U','postgres','-d','scie_new20_v1','-c',statement],stdout=f,stderr=subprocess.PIPE,check=True,timeout=240)
   actual=digest(dest)
   if relation=='projection.s101_feature_current':
    if actual!=load['source_csv_sha256']:raise ValueError('Finite S101 CSV differs from original source export')
    with dest.open(encoding='utf8',newline='') as exported:
     actual_rows=sum(1 for _ in csv.DictReader(exported))
    if actual_rows!=77:raise ValueError('Finite S101 source must contain exactly 77 rows')
    r.update(sha256=actual,rows=actual_rows,coverage=load['coverage'])
   elif actual!=r['sha256']:raise ValueError('Non-spatial parent data changed: '+relation)
   manifest['loaded_verification'].append({'relation':relation,'sha256':actual,'rows':r['rows'],'actual_db_roundtrip_verified':True});save()
  statement="BEGIN TRANSACTION READ ONLY; COPY (SELECT dataset_id,dataset_name,source_sha256 FROM public.s101_dataset ORDER BY dataset_id) TO STDOUT WITH CSV HEADER; COMMIT;"
  raw=subprocess.check_output(['docker','exec','marine-scie-pilot-db','psql','-X','-q','-v','ON_ERROR_STOP=1','-U','postgres','-d','scie_new20_v1','-c',statement],timeout=30)
  import hashlib
  if hashlib.sha256(raw).hexdigest()!=digest(lineage):raise ValueError('Original source lineage changed')
  lineage_rows=list(csv.DictReader(io.StringIO(raw.decode('utf8'))))
  if len(lineage_rows)!=1 or lineage_rows[0].get('dataset_id')!='286':
   raise ValueError('Exact one-row source286 lineage required')
  manifest['source_lineage']={'relation':'public.s101_dataset','path':lineage.relative_to(ROOT).as_posix(),'sha256':digest(lineage),'rows':len(lineage_rows),'actual_db_verified':True}
  if digest(parent)!=parent_hash:raise ValueError('Parent manifest changed during New20 freeze')
  verify_files(old,parent.parent)
  verify_files(manifest,out);manifest['status']='LOADED_VERIFIED';save()
 except BaseException as e:
  manifest.update(status='FREEZE_FAILED',error_type=type(e).__name__,error=str(e));save();raise
 return manifest
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--parent',required=True);a=p.parse_args();r=freeze(a.output,a.parent);print(r['status'])
