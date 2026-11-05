"""New research clones with original source286 inventories; never update parents.

Exports all six parent relations before cloning and proves their unchanged bytes.
The operational source is read in a single read-only transaction. Existing rows
must be identical; only absent original records may be inserted into new clones.
"""
import argparse
import copy
import csv
import hashlib
import json
from pathlib import Path
import subprocess
from .binding_snapshot import ROOT, TARGET_CONTAINER, digest
from .derive_execution_snapshot import RELATION_KEYS, safe_child

TARGETS = ['AnchorageArea', 'HarbourAreaAdministrative', 'Obstruction', 'RestrictedArea']
DATABASES = {'scie_priority_legacy_v1': 'scie_model_v3', 'scie_priority_new19_v1': 'scie_new20_v1'}


def verify_original_target_rows(rows):
    """Bind live additions to already verified original ENC inventories."""
    from shapely import wkb
    import yaml
    from services.orchestrator.s101_source_coverage import reconstruct_coverage
    registry=yaml.safe_load((ROOT/'data/spatial_layer_registry.yaml').read_text(encoding='utf8'))['layers']
    assets=('data/source_inventory/s101_busan_west_20261103/obstruction_inventory.json',
            'data/source_inventory/s101_busan_west_20261105/port_area_inventory.json')
    actual={str(row['feature_instance_id']):row for row in rows}
    if len(actual)!=len(rows):raise ValueError('Duplicate original source ID')
    expected={};pins=[];scope=None;coverage_id=None
    for relative in assets:
        path=ROOT/relative;manifest=json.loads(path.read_text(encoding='utf8'))
        registration=next((v['corpus_contract'] for v in registry.values()
            if (v.get('corpus_contract') or {}).get('source_asset')==relative),None)
        if registration is None or registration.get('source_sha256')!=digest(path):
            raise ValueError('Original inventory is not the pinned server source')
        proof=manifest['source_proof'];original=safe_child(ROOT,proof['source_asset'])
        if digest(original)!=proof['source_sha256']:
            raise ValueError('Original ENC source changed')
        decoded,_=reconstruct_coverage(original.read_bytes(),proof['feature_record_id'])
        if scope is not None and (not scope.equals(decoded) or coverage_id!=str(proof['coverage_feature_instance_id'])):
            raise ValueError('Original inventories declare different source coverage')
        scope=decoded;coverage_id=str(proof['coverage_feature_instance_id'])
        pins.extend([{'path':relative,'sha256':digest(path)},
                     {'path':proof['source_asset'],'sha256':digest(original)}])
        for row in manifest['rows']:
            ident=str(row['feature_instance_id'])
            if ident in expected:raise ValueError('Original inventory overlap')
            expected[ident]=row
    source_targets={ident:row for ident,row in actual.items()
                    if row['dataset_id']=='286' and row['feature_type_name'] in TARGETS}
    if set(source_targets)!=set(expected):raise ValueError('Source target IDs differ from original inventories')
    for ident,row in source_targets.items():
        original=expected[ident]
        for field in ('dataset_id','dataset_version_id','feature_type_name','feature_type_code'):
            if str(row[field])!=str(original[field]):raise ValueError('Original inventory field changed: '+ident+':'+field)
        attributes=json.loads(row['attributes'])
        if attributes!=original['attributes']:
            raise ValueError('Original pinned attributes changed: '+ident)
        if bytes.fromhex(row['geometry'].removeprefix('\\x'))!=bytes.fromhex(original['geometry_identity'].removeprefix('\\x')):
            raise ValueError('Original pinned EWKB changed: '+ident)
    coverage=actual.get(coverage_id)
    if (coverage is None or coverage['dataset_id']!='286' or coverage['feature_type_name']!='DataCoverage'
            or not scope.equals(wkb.loads(bytes.fromhex(coverage['geometry'].removeprefix('\\x'))))):
        raise ValueError('Original DataCoverage differs from source export')
    return {'status':'VERIFIED_ORIGINAL_INVENTORIES','target_rows':len(expected),'coverage_id':coverage_id,
        'original_assets':pins,'attributes':'Matches previously pinned live attributes; not independent full original ATTR decoding',
        'selected_external_object':'Not covered by these original cell inventories; existing parent-row equality and independent Oracle required'}


def write(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf8')


def sql(database, statement, *, destination=None):
    if database not in {*DATABASES, *DATABASES.values(), 'postgres'}:
        raise ValueError('Explicit research database required')
    command = ['docker', 'exec', TARGET_CONTAINER, 'psql', '-X', '-q', '-v', 'ON_ERROR_STOP=1', '-U', 'postgres', '-d', database, '-c', statement]
    if destination:
        with Path(destination).open('xb') as stream:
            subprocess.run(command, stdout=stream, stderr=subprocess.PIPE, check=True, timeout=300)
    else:
        return subprocess.check_output(command, timeout=300).decode('utf8').strip()


def export(database, record, destination):
    relation = record['relation']
    if relation not in RELATION_KEYS:
        raise ValueError('Unknown source relation')
    statement = ("BEGIN TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY; SET LOCAL statement_timeout='180s'; COPY (SELECT * FROM "
                 + relation + ' ORDER BY ' + RELATION_KEYS[relation] + ') TO STDOUT WITH CSV HEADER; COMMIT;')
    Path(destination).parent.mkdir(parents=True, exist_ok=True)
    sql(database, statement, destination=destination)
    return digest(destination)


def source_script(columns):
    # No credentials are transferred to host or printed. Only fixed source rows.
    query = 'SELECT '+','.join('"'+c+'"' for c in columns)+" FROM projection.s101_feature_current WHERE (dataset_id=286 AND feature_type_name IN ('Obstruction','AnchorageArea','RestrictedArea','HarbourAreaAdministrative','DataCoverage')) OR feature_instance_id=518587 ORDER BY feature_instance_id"
    return """import os,sys,psycopg2
with psycopg2.connect(os.environ['S101_DB_URL'],connect_timeout=10) as conn:
 conn.set_session(readonly=True,isolation_level='REPEATABLE READ')
 with conn.cursor() as cur:
  cur.execute("SET LOCAL statement_timeout='120s'")
  cur.execute("SELECT current_setting('transaction_read_only')")
  assert cur.fetchone()[0]=='on'
  cur.copy_expert("COPY ("+QUERY+") TO STDOUT WITH CSV HEADER",sys.stdout)
""".replace('QUERY', repr(query))


def prepare(output, legacy_parent, new_parent):
    out = Path(output).resolve()
    if out.exists():
        raise FileExistsError('Fresh preparation directory required')
    if not out.is_relative_to(Path('E:/Marine_GeoLLM_ResearchRuns').resolve()):
        raise ValueError('User-selected E research storage required')
    parents = {'scie_priority_legacy_v1': Path(legacy_parent).resolve(), 'scie_priority_new19_v1': Path(new_parent).resolve()}
    info = json.loads(subprocess.check_output(['docker', 'inspect', TARGET_CONTAINER]))[0]
    if info['Config'].get('Labels', {}).get('marine.scie.research') != 'true':
        raise ValueError('Research container required')
    out.mkdir(parents=True)
    receipt = {'status': 'PREPARING', 'production_writes': False, 'parent_database_writes': False, 'holdout_used': False, 'clones': {}}
    def save(): write(out/'preparation.json', receipt)
    save()
    try:
        for target, parent_path in parents.items():
            parent = json.loads(parent_path.read_text(encoding='utf8'))
            if parent.get('status') != 'LOADED_VERIFIED' or parent['db_identity'] != {'container': TARGET_CONTAINER, 'database': DATABASES[target]}:
                raise ValueError('Exact verified parent identity required')
            if len(parent['relations']) != 6 or {r['relation'] for r in parent['relations']} != set(RELATION_KEYS):
                raise ValueError('Six distinct parent relations required')
            for record in parent['relations']:
                if digest(safe_child(parent_path.parent, record['csv_path'])) != record['sha256']:
                    raise ValueError('Immutable parent data changed')
                destination = safe_child(out/target/'parent', record['csv_path'])
                if export(DATABASES[target], record, destination) != record['sha256']:
                    raise ValueError('Actual parent DB differs: '+record['relation'])
            # CREATE DATABASE fails if the destination exists; no destructive reuse.
            sql('postgres', 'CREATE DATABASE '+target+' TEMPLATE '+DATABASES[target])
            receipt['clones'][target] = {'parent_database': DATABASES[target], 'parent_manifest': str(parent_path), 'parent_sha256': digest(parent_path), 'parent_six_relations_verified': True, 'status': 'CLONED'}
            save()
        base = json.loads(parents['scie_priority_legacy_v1'].read_text(encoding='utf8'))
        spatial = next(r for r in base['relations'] if r['relation']=='projection.s101_feature_current')
        source = out/'source286_and_selected.csv'
        with source.open('xb') as stream:
            subprocess.run(['docker','exec','-i','geollm_backend','python','-'], input=source_script([c[0] for c in spatial['columns']]).encode('utf8'), stdout=stream, stderr=subprocess.PIPE, check=True, timeout=180)
        csv.field_size_limit(10_000_000)
        with source.open(encoding='utf8', newline='') as stream: rows=list(csv.DictReader(stream))
        from collections import Counter
        expected={(286,'Obstruction'):75,(286,'DataCoverage'):1,(286,'AnchorageArea'):2,(286,'RestrictedArea'):5,(286,'HarbourAreaAdministrative'):6,(2,'Wreck'):1}
        if Counter((int(r['dataset_id']),r['feature_type_name']) for r in rows)!=expected or len({r['feature_instance_id'] for r in rows})!=90:
            raise ValueError('Original inventory membership differs')
        if [r['feature_instance_id'] for r in rows if r['dataset_id']!='286']!=['518587']:
            raise ValueError('Unexpected foreign-source member')
        receipt['original_inventory_verification']=verify_original_target_rows(rows)
        from shapely import wkb
        coverage_row=next(r for r in rows if r['feature_type_name']=='DataCoverage')
        raw=bytes.fromhex(coverage_row['geometry'])
        coverage={'selection':'FINITE_SOURCE_RECORDS','source_dataset_ids':[286],'target_features':TARGETS,'selected_only_ids':['518587'],
                  'source_geometry_wkt':wkb.loads(raw).wkt,'source_geometry_ewkb_sha256':hashlib.sha256(raw).hexdigest(),
                  'source_geometry_feature_id':coverage_row['feature_instance_id'],'real_world_completeness':False}
        receipt['source']={'csv':str(source),'sha256':digest(source),'rows':90,'coverage':coverage,'read_only':True}
        subprocess.run(['docker','cp',str(source),TARGET_CONTAINER+':/tmp/priority_source286.csv'],check=True,timeout=60,capture_output=True)
        for target,parent_path in parents.items():
            parent=json.loads(parent_path.read_text(encoding='utf8'))
            statement="""BEGIN; SET LOCAL statement_timeout='120s';
CREATE TEMP TABLE incoming (LIKE projection.s101_feature_current INCLUDING DEFAULTS);
COPY incoming FROM '/tmp/priority_source286.csv' CSV HEADER;
DO $$ BEGIN IF EXISTS(SELECT 1 FROM incoming i JOIN projection.s101_feature_current t USING(feature_instance_id) WHERE to_jsonb(i) IS DISTINCT FROM to_jsonb(t)) THEN RAISE EXCEPTION 'Existing parent record differs from original source'; END IF; END $$;
INSERT INTO projection.s101_feature_current SELECT i.* FROM incoming i WHERE NOT EXISTS(SELECT 1 FROM projection.s101_feature_current t WHERE t.feature_instance_id=i.feature_instance_id);
COMMIT;"""
            if target=='scie_priority_legacy_v1':
                statement=statement.replace('INSERT INTO projection.s101_feature_current SELECT i.* FROM incoming i WHERE NOT EXISTS',
                    'INSERT INTO projection.s101_feature_current SELECT i.* FROM incoming i WHERE i.dataset_id=286 AND NOT EXISTS')
            sql(target,statement)
            data=[]
            for record in parent['relations']:
                r=copy.deepcopy(record);destination=safe_child(out/target/'data',r['csv_path'])
                actual=export(target,r,destination)
                if r['relation']!='projection.s101_feature_current' and actual!=r['sha256']:
                    raise ValueError('Nonspatial parent changed')
                with destination.open(encoding='utf8',newline='') as stream: count=sum(1 for _ in csv.DictReader(stream))
                r.update(sha256=actual,rows=count)
                if r['relation']=='projection.s101_feature_current':
                    if target=='scie_priority_new19_v1':
                        if actual!=digest(source) or count!=90:raise ValueError('Finite clone is not exact source set')
                        r['coverage']=coverage
                    else:
                        # Existing bounded subset is retained; full source286 is
                        # separately declared and verified, never bbox-completed.
                        r['priority_complete_sources']=[{**coverage,'selected_only_ids':[]}]
                data.append(r)
            receipt['clones'][target].update(status='DATA_VERIFIED',relations=data,data_root=str(out/target/'data'))
            if digest(parent_path)!=receipt['clones'][target]['parent_sha256']:raise ValueError('Parent manifest mutated')
            # Verify old DB after writes to the separate clone, including all data.
            for record in parent['relations']:
                if export(DATABASES[target],record,safe_child(out/target/'parent_after',record['csv_path']))!=record['sha256']:
                    raise ValueError('Original parent DB changed during preparation')
            receipt['clones'][target]['parent_database_unchanged_after']=True
            save()
        receipt['status']='PREPARED_DATA_PENDING_ORACLE_AND_CODE_FREEZE';save()
    except BaseException as exc:
        receipt.update(status='FAILED_PRESERVED',error_type=type(exc).__name__,error=str(exc));save();raise
    return receipt


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);parser.add_argument('--legacy-parent',required=True);parser.add_argument('--new-parent',required=True)
    a=parser.parse_args();print(prepare(a.output,a.legacy_parent,a.new_parent)['status'])
