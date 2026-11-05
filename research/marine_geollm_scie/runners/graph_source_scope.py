"""Isolated P1 source binding; never installed in the production service.

Only registry source authority is substituted with the same public frozen
research corpus supplied to baselines. Routing, slots and Validator stay intact.
"""
import copy
import csv
import hashlib
import json
import os
from pathlib import Path
from shapely.geometry import box
from .reliability_telemetry import VERSION as TELEMETRY_VERSION
from ..baselines.v2_runtime import snapshot_identity_sql

VERSION = 'p1_frozen_research_source_scope_v1'


def finite_source_manifest(record, path, *, scope_override=None, allow_other_rows=False):
    """Prove finite CSV membership and its actual DataCoverage, not its bbox."""
    scope=scope_override if scope_override is not None else record.get('coverage') or {}
    if scope.get('selection')!='FINITE_SOURCE_RECORDS':return None
    from shapely import wkb, wkt
    ids=scope.get('source_dataset_ids');targets=scope.get('target_features')
    selected=scope.get('selected_only_ids')
    if (record.get('relation')!='projection.s101_feature_current'
            or not isinstance(ids,list) or len(ids)!=1 or type(ids[0]) is not int or ids[0]<=0
            or not isinstance(targets,list) or not targets or len(set(targets))!=len(targets)
            or not isinstance(selected,list) or len(set(selected))!=len(selected)
            or scope.get('bbox_epsg4326') is not None
            or scope.get('real_world_completeness') is True
            or scope.get('real_world_complete') is True):
        raise ValueError('FINITE_SOURCE_CONTRACT_INVALID')
    raw=Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=record['sha256']:raise ValueError('FINITE_SOURCE_HASH_MISMATCH')
    csv.field_size_limit(max(csv.field_size_limit(),10_000_000))
    with Path(path).open(encoding='utf-8',newline='') as stream:rows=list(csv.DictReader(stream))
    if len(rows)!=record['rows'] or len({r['feature_instance_id'] for r in rows})!=len(rows):
        raise ValueError('FINITE_SOURCE_ROWS_INVALID')
    source=[r for r in rows if r['dataset_id']==str(ids[0])]
    other=[r for r in rows if r['dataset_id']!=str(ids[0])]
    if not allow_other_rows and sorted(r['feature_instance_id'] for r in other)!=sorted(selected):
        raise ValueError('FINITE_SELECTED_ONLY_MEMBERSHIP_MISMATCH')
    coverage=[r for r in source if r['feature_type_name']=='DataCoverage']
    target_rows=[r for r in source if r['feature_type_name'] in targets]
    if len(coverage)!=1 or (not allow_other_rows and len(target_rows)+1!=len(source)) or {r['feature_type_name'] for r in target_rows}!=set(targets):
        raise ValueError('FINITE_SOURCE_TARGET_MEMBERSHIP_MISMATCH')
    row=coverage[0];binary=bytes.fromhex(row['geometry']);geometry=wkb.loads(binary)
    declared=wkt.loads(scope['source_geometry_wkt'])
    if (geometry.geom_type not in {'Polygon','MultiPolygon'} or geometry.is_empty or not geometry.is_valid
            or not geometry.equals(declared)
            or hashlib.sha256(binary).hexdigest()!=scope['source_geometry_ewkb_sha256']
            or row['feature_instance_id']!=str(scope['source_geometry_feature_id'])):
        raise ValueError('FINITE_SOURCE_ORIGINAL_COVERAGE_MISMATCH')
    return {'source_dataset_ids':ids,'target_features':targets,'selected_only_ids':selected,
            'source_geometry_wkt':geometry.wkt,'source_geometry_ewkb_sha256':scope['source_geometry_ewkb_sha256'],
            'csv_sha256':record['sha256'],'row_count':len(rows),'target_row_count':len(target_rows),
            'authority_scope':'RESEARCH_FINITE_SOURCE_ONLY','real_world_completeness':'UNKNOWN',
            'selected_only_spatial_coverage_granted':False}


def priority_complete_source_manifests(record, path):
    """Explicit complete source additions inside an otherwise bounded snapshot.

    CSV membership alone is insufficient: native verification still checks the
    exact ENC inventory and original source bytes in the execution transaction.
    """
    scopes=record.get('priority_complete_sources') or []
    if not isinstance(scopes,list):raise ValueError('PRIORITY_COMPLETE_SOURCES_INVALID')
    if scopes and (record.get('coverage') or {}).get('selection')!='BOUNDED_SUBSET':
        raise ValueError('PRIORITY_COMPLETE_SOURCE_REQUIRES_BOUNDED_PARENT')
    manifests=[]
    for scope in scopes:
        if not isinstance(scope,dict) or scope.get('selection')!='FINITE_SOURCE_RECORDS' or scope.get('selected_only_ids')!=[]:
            raise ValueError('PRIORITY_COMPLETE_SOURCE_INVALID')
        manifest=finite_source_manifest(record,path,scope_override=scope,allow_other_rows=True)
        if any(m['source_dataset_ids']==manifest['source_dataset_ids'] for m in manifests):
            raise ValueError('PRIORITY_COMPLETE_SOURCE_DUPLICATE')
        manifests.append(manifest)
    return manifests


def native_source_member(contract, manifests):
    """A nonempty target subset is permitted only inside an explicit full source.

    This does not grant approval. original_verify must still prove every member
    of the native inventory, its hash and its actual DataCoverage.
    """
    targets=contract.get('target_features')
    if (contract.get('kind')!='s101_cell_inventory_v3' or not isinstance(targets,list)
            or not targets or any(not isinstance(t,str) or not t for t in targets)
            or len(targets)!=len(set(targets))):return None
    return next((m for m in manifests if contract.get('source_dataset_ids')==m['source_dataset_ids']
                 and set(targets).issubset(m['target_features'])),None)


def install(snapshot, folder):
    if os.environ.get('SCIE_MODEL_GRAPH') != '1' or not Path('/.dockerenv').exists():
        raise RuntimeError('Research worker only')
    from .study_identity import validate_database_identity
    research_database=validate_database_identity(snapshot.get('db_identity'))
    from services.orchestrator.schema_binding_adapter import SchemaBindingAdapter, schema_binding_adapter
    records={r['relation']:r for r in snapshot['relations'] if r['relation'] in {
        'projection.s101_feature_current','serving.marine_gazetteer_current','serving.navigation_aid_current'}}
    catalogue_relative='data/s101_feature_catalogue_v2_parsed.json'
    catalogue_path=Path(__file__).resolve().parents[3]/catalogue_relative
    catalogue_bytes=catalogue_path.read_bytes()
    expected=next((r['sha256'] for r in snapshot['files'] if r['path']==catalogue_relative),None)
    if hashlib.sha256(catalogue_bytes).hexdigest()!=expected:raise ValueError('Frozen FC catalogue required')
    target_features=[feature['code'] for feature in json.loads(catalogue_bytes)['features']]
    folder=Path(folder).resolve()
    finite={};complete={}
    for r in records.values():
        p=(folder/r['csv_path']).resolve()
        if not p.is_relative_to(folder) or hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:
            raise ValueError('Frozen corpus missing or changed')
        snapshot_identity_sql(r)
        manifest=finite_source_manifest(r,p)
        if manifest is not None:finite[r['relation']]=manifest
        complete[r['relation']]=priority_complete_source_manifests(r,p)
    original_init=SchemaBindingAdapter.__init__
    original_verify=SchemaBindingAdapter.verify_corpus_identity
    original_build=SchemaBindingAdapter.build_bindings

    def configure(adapter):
        adapter.layer_registry=copy.deepcopy(adapter.layer_registry)
        for key, layer in adapter.layer_registry.get('layers',{}).items():
            relation=layer.get('physical_table')
            if relation not in records:continue
            r=records[relation]
            previous=layer.get('corpus_contract') or {}
            if relation=='serving.navigation_aid_current':
                # Preserve native CSV314/active-name policy. The wrapper adds
                # frozen research DB identity before delegating to this proof.
                continue
            if relation in finite:
                # Preserve native cell selection, SQL dataset filter, original
                # ENC/inventory proof and executor-registry equality. A selected
                # foreign-source row never grants that source spatial coverage.
                continue
            if native_source_member(previous,complete.get(relation,[])) is not None:continue
            kind='s101_exact_inventory_v1' if relation.startswith('projection.') else 'csv_exact_inventory_v1'
            layer['corpus_contract']={**previous,'kind':kind,'dataset_id':key,
                'source_asset':str(folder/r['csv_path']),'source_sha256':r['sha256'],
                'snapshot_version':'sha256:'+r['sha256'],'default_inventory_listing':True,
                'allowed_operations':['feature_dwithin','feature_search_by_radius','feature_within_area','feature_search_by_area'],
                'authority_scope':'RESEARCH_FROZEN_SOURCE_ONLY'}
            if kind.startswith('s101'):
                # Same frozen FC source vocabulary as the baseline adapter.
                # This lists permissible types, never chooses a request target.
                layer['corpus_contract']['target_features']=target_features
            layer.pop('coverage_contract',None)

    def init(adapter,*args,**kwargs):
        original_init(adapter,*args,**kwargs);configure(adapter)

    def build(adapter,*args,**kwargs):
        result=original_build(adapter,*args,**kwargs)
        for binding in result.data_bindings:
            native_contract=((adapter.layer_registry.get('layers',{}).get(binding.dataset_id) or {}).get('corpus_contract') or {})
            if (binding.relation in records and binding.relation not in finite
                    and binding.relation!='serving.navigation_aid_current'
                    and native_source_member(native_contract,complete.get(binding.relation,[])) is None):
                binding.snapshot_version='sha256:'+records[binding.relation]['sha256']
        return result

    def verify(adapter,binding,contract):
        r=records.get(binding.relation)
        if r is None:return original_verify(adapter,binding,contract)
        finite_manifest=finite.get(binding.relation)
        native_manifest=native_source_member(contract,[finite_manifest] if finite_manifest is not None else complete.get(binding.relation,[]))
        navigation=binding.relation=='serving.navigation_aid_current'
        if finite_manifest is not None:
            if native_manifest is None:
                return {'status':'UNVERIFIED','reason':'FINITE_SOURCE_NOT_A_SPATIAL_MEMBER'}
        elif navigation:
            if contract.get('kind')!='navigation_aid_csv_identity_v1':
                return {'status':'UNVERIFIED','reason':'RESEARCH_NAVIGATION_NATIVE_CONTRACT_REQUIRED'}
        elif native_manifest is None and (contract.get('authority_scope')!='RESEARCH_FROZEN_SOURCE_ONLY' or contract.get('source_sha256')!=r['sha256']):
            return {'status':'UNVERIFIED'}
        from services.orchestrator.verification_transaction import verification_cursor, verification_failure
        failure_stage={'value':'RESEARCH_SNAPSHOT_IDENTITY'}
        def check_unisolated(connection):
            if connection.get_dsn_parameters().get('dbname')!=research_database:
                raise ValueError('Database identity mismatch')
            from psycopg2.extensions import cursor as TupleCursor
            with connection.cursor(cursor_factory=TupleCursor) as cursor:
                cursor.execute("SET LOCAL statement_timeout='30000ms'")
                cursor.execute("SELECT current_setting('transaction_read_only'),current_setting('transaction_isolation')")
                if tuple(cursor.fetchone())!=('on','repeatable read'):raise ValueError('Read-only stable snapshot required')
                cursor.execute(snapshot_identity_sql(r));row=cursor.fetchone()
                if tuple(row)!=(r['sha256'],r['rows'],True):
                    return {'status':'UNVERIFIED','reason':'RESEARCH_SNAPSHOT_IDENTITY_MISMATCH'}
            if native_manifest is not None or navigation:
                # Both source hash and native inventory are checked inside the
                # same read-only repeatable-read execution transaction.
                previous_connection=adapter.connection
                try:
                    adapter.connection=connection
                    failure_stage['value']='RESEARCH_NATIVE_CORPUS_IDENTITY'
                    observed=original_verify(adapter,binding,contract)
                finally:
                    adapter.connection=previous_connection
                if observed.get('status')!='VERIFIED':return observed
                if navigation:
                    return {**observed,'research_database':research_database,
                            'research_snapshot_sha256':r['sha256'],'research_navigation_native_identity':True,
                            'absence_certified':False,'real_world_completeness':'UNKNOWN',
                            'operational_registry_modified':False}
                failure_stage['value']='RESEARCH_NATIVE_COVERAGE_MATCH'
                from shapely import wkt
                if not wkt.loads(observed['source_scope']['geometry_wkt']).equals(wkt.loads(native_manifest['source_geometry_wkt'])):
                    return {'status':'UNVERIFIED','reason':'FINITE_NATIVE_COVERAGE_MISMATCH'}
                return {**observed,'research_finite_source':copy.deepcopy(native_manifest),
                        'research_database':research_database,'absence_certified':False,
                        'real_world_completeness':'UNKNOWN','operational_registry_modified':False}
            receipt={'status':'VERIFIED','dataset_id':binding.dataset_id,'relation':binding.relation,
                'snapshot_version':'sha256:'+r['sha256'],'source_sha256':r['sha256'],
                'source_asset':contract['source_asset'],'row_count':r['rows'],
                'authority_scope':'RESEARCH_FROZEN_SOURCE_ONLY','absence_certified':False,
                'real_world_completeness':'UNKNOWN'}
            if binding.relation.startswith('projection.'):
                scope=r['coverage']
                if scope.get('selection')!='BOUNDED_SUBSET':return {'status':'UNVERIFIED'}
                receipt.update(target_features=contract['target_features'],source_scope={
                    'kind':'RESEARCH_SNAPSHOT_DOMAIN','crs':'EPSG:4326',
                    'source_locator':contract['source_asset']+'#coverage',
                    'source_sha256':r['sha256'],'geometry_wkt':box(*scope['bbox_epsg4326']).wkt})
            return receipt
        def check(connection):
            # The borrowed executor transaction must remain usable if a source
            # verification query fails. Isolate before any SQL, and unwind the
            # savepoint before the outer handler returns a fail-closed receipt.
            with verification_cursor(connection):
                return check_unisolated(connection)
        try:
            if adapter.connection is not None:return check(adapter.connection)
            import psycopg2
            with psycopg2.connect(os.environ['S101_DB_URL'],connect_timeout=3) as connection:
                connection.set_session(readonly=True,isolation_level='REPEATABLE READ')
                return check(connection)
        except Exception as exc:
            return verification_failure(exc,stage=failure_stage['value'])
    def traced_verify(adapter,binding,contract):
        result=verify(adapter,binding,contract)
        adapter.research_source_checks=getattr(adapter,'research_source_checks',[])+[
            {'relation':binding.relation,'status':result.get('status'),'reason':result.get('reason'),
             **{key:result[key] for key in ('exception_type','sqlstate','failure_stage','failure_kind',
                                           'savepoint_cleanup_error_type') if key in result}}]
        return result
    SchemaBindingAdapter.__init__=init
    SchemaBindingAdapter.build_bindings=build
    SchemaBindingAdapter.verify_corpus_identity=traced_verify
    configure(schema_binding_adapter)
    return {'version':VERSION,'telemetry_version':TELEMETRY_VERSION,
            'relations':{k:v['sha256'] for k,v in records.items()},
            'finite_sources':finite,
            'priority_complete_sources':complete,
            'operational_registry_modified':False,'slots_modified':False,'gold_used':False}
