"""Independent operational SQL extraction. No GeoLLM executor imports or calls."""
import hashlib,json,os,datetime
from pathlib import Path
import psycopg2
from psycopg2.extras import RealDictCursor

ROOT=Path('/app') if Path('/app').exists() else Path(__file__).resolve().parents[3]
OUT=ROOT/'outputs/new20_oracle_20261104_v1/spatial'
PROPOSALS=ROOT/'outputs/operational_four_repairs_20261104_v1/new_contract_design/case_proposals.json'
DATASET_ID=286
RELATION='projection.s101_feature_current'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(value):return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),default=str)
if (OUT/'db_snapshot_receipt.json').exists():raise SystemExit('Refusing to overwrite existing independent extraction')
input_raw=PROPOSALS.read_bytes();cases=json.loads(input_raw)['cases']
spatial=[c for c in cases if c['pair_id'] in ['P01','P02','P03','P04','P05','P06','P08','P09']]
log=[]
def query(cursor,label,statement,parameters=()):
 cursor.execute(statement,parameters);rows=[dict(x) for x in cursor.fetchall()]
 log.append({'label':label,'sql':statement,'parameters':parameters,'row_count':len(rows),'rows_sha256':sha(canonical(rows).encode())})
 return rows

with psycopg2.connect(os.environ['S101_DB_URL'],connect_timeout=5) as connection:
 connection.set_session(readonly=True,isolation_level='REPEATABLE READ')
 with connection.cursor(cursor_factory=RealDictCursor) as cur:
  cur.execute("SET LOCAL statement_timeout='12000ms'")
  cur.execute("SET LOCAL lock_timeout='3000ms'")
  transaction=query(cur,'transaction',"SELECT txid_current_snapshot()::text AS snapshot, transaction_timestamp()::text AS transaction_time, current_setting('transaction_read_only') AS readonly, current_setting('transaction_isolation') AS isolation, PostGIS_Full_Version() AS postgis_version")[0]
  datasets=query(cur,'dataset_lineage','SELECT dataset_id,dataset_name,source_sha256 FROM public.s101_dataset WHERE dataset_id=%s',(DATASET_ID,))
  coverage=query(cur,'original_coverage_rows',f"SELECT feature_instance_id,dataset_id,dataset_version_id,feature_record_id,feature_type_name,ST_SRID(geometry) AS srid,ST_IsValid(geometry) AS valid,ST_IsEmpty(geometry) AS empty,ST_AsGeoJSON(geometry,15)::jsonb AS geometry,encode(ST_AsEWKB(geometry),'hex') AS ewkb_hex,attributes FROM {RELATION} WHERE dataset_id=%s AND feature_type_name='DataCoverage' ORDER BY feature_instance_id",(DATASET_ID,))
  rows=query(cur,'all_source_obstructions',f"SELECT feature_instance_id,dataset_id,dataset_version_id,feature_record_id,feature_type_name,feature_type_code,ST_SRID(geometry) AS srid,ST_IsValid(geometry) AS valid,ST_IsEmpty(geometry) AS empty,GeometryType(geometry) AS geometry_type,ST_AsGeoJSON(geometry,15)::jsonb AS geometry,encode(ST_AsEWKB(geometry),'hex') AS ewkb_hex,attributes FROM {RELATION} WHERE dataset_id=%s AND feature_type_name='Obstruction' ORDER BY feature_instance_id",(DATASET_ID,))
  source_types=query(cur,'source_feature_inventory',f"SELECT feature_type_name,GeometryType(geometry) AS geometry_type,count(*) AS rows FROM {RELATION} WHERE dataset_id=%s GROUP BY feature_type_name,GeometryType(geometry) ORDER BY feature_type_name,geometry_type",(DATASET_ID,))
  polygon_candidates=query(cur,'unselected_polygon_candidates',f"SELECT feature_instance_id,dataset_id,dataset_version_id,feature_record_id,feature_type_name,ST_SRID(geometry) AS srid,ST_IsValid(geometry) AS valid,ST_AsGeoJSON(geometry,15)::jsonb AS geometry,encode(ST_AsEWKB(geometry),'hex') AS ewkb_hex,attributes FROM {RELATION} WHERE dataset_id=%s AND feature_type_name IN ('HarbourAreaAdministrative','AnchorageArea','RestrictedArea','RestrictedAreaNavigational','RestrictedAreaRegulatory') ORDER BY feature_type_name,feature_instance_id LIMIT 100",(DATASET_ID,))
  origins={c['request']['spatial_context']['geometry'] for c in spatial if c['request'].get('spatial_context') and c['request']['spatial_context'].get('geometry')}
  points=[]
  for index,wkt in enumerate(sorted(origins)):
   distances=query(cur,f'distances_origin_{index}',f"WITH reference AS (SELECT ST_GeomFromText(%s,4326)::geography AS geom) SELECT f.feature_instance_id,ST_Distance(f.geometry::geography,r.geom,true) AS distance_m FROM {RELATION} f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name='Obstruction' AND f.geometry IS NOT NULL ORDER BY distance_m,f.feature_instance_id",(wkt,DATASET_ID))
   relations=query(cur,f'coverage_origin_{index}',f"WITH reference AS (SELECT ST_GeomFromText(%s,4326) AS geom) SELECT f.feature_instance_id,ST_Covers(f.geometry,r.geom) AS reference_covered,ST_Distance(ST_Boundary(f.geometry)::geography,r.geom::geography,true) AS boundary_distance_m,ST_Distance(f.geometry::geography,r.geom::geography,true) AS domain_distance_m FROM {RELATION} f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name='DataCoverage' ORDER BY f.feature_instance_id",(wkt,DATASET_ID))
   radius_results={}
   for radius in (1000,3000,5000):
    found=query(cur,f'dwithin_{index}_{radius}',f"WITH reference AS (SELECT ST_GeomFromText(%s,4326)::geography AS geom) SELECT f.feature_instance_id,ST_Distance(f.geometry::geography,r.geom,true) AS distance_m FROM {RELATION} f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name='Obstruction' AND f.geometry IS NOT NULL AND ST_DWithin(f.geometry::geography,r.geom,%s,true) ORDER BY distance_m,f.feature_instance_id",(wkt,DATASET_ID,radius))
    radius_results[str(radius)]={'rows':found,'count':len(found),'source_bound_only':True}
   points.append({'reference_wkt':wkt,'distances_all_source_objects':distances,'nearest_k3':distances[:3],'coverage':relations,'radius_results':radius_results})
  # Candidate polygon relationships are diagnostic only, never supplied to a case.
  candidate_relations=[]
  for candidate in polygon_candidates:
   ident=candidate['feature_instance_id']
   result=query(cur,f'candidate_relations_{ident}',f"WITH reference AS (SELECT geometry FROM {RELATION} WHERE feature_instance_id=%s AND dataset_id=%s) SELECT f.feature_instance_id,f.feature_type_name,ST_Covers(r.geometry,f.geometry) AS covered_by_reference,ST_Within(f.geometry,r.geometry) AS within_reference,ST_Intersects(f.geometry,r.geometry) AS intersects_reference,ST_Touches(f.geometry,r.geometry) AS touches_reference FROM {RELATION} f CROSS JOIN reference r WHERE f.dataset_id=%s AND f.feature_type_name IN ('Obstruction','Wreck','AnchorageArea','RestrictedArea','RestrictedAreaNavigational','RestrictedAreaRegulatory') ORDER BY f.feature_type_name,f.feature_instance_id",(ident,DATASET_ID,DATASET_ID))
   candidate_relations.append({'reference_feature_id':ident,'rows':result,'selection_status':'CANDIDATE_ONLY_NOT_SELECTED_IN_REQUEST'})

for item in rows+coverage+polygon_candidates:item['row_sha256']=sha(canonical(item).encode());item['geometry_ewkb_sha256']=sha(bytes.fromhex(item['ewkb_hex']))
receipt={'scope':'NEW_OPERATIONAL_CASES_INDEPENDENT_SQL_NOT_EXECUTOR_OR_RESEARCH','transaction':transaction,'input_path':PROPOSALS.relative_to(ROOT).as_posix(),'input_sha256':sha(input_raw),'dataset_binding':{'dataset_id':DATASET_ID,'relation':RELATION,'status':'PROPOSED_EXTERNAL_BENCHMARK_CONDITION_HUMAN_PENDING','request_modified':False},'dataset_lineage':datasets,'source_rows':rows,'coverage_rows':coverage,'source_types':source_types,'reference_points':points,'polygon_candidates':polygon_candidates,'candidate_relations':candidate_relations,'real_world_completeness':'UNKNOWN','query_log':log}
(OUT/'db_snapshot_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
(OUT/'queries.json').write_text(json.dumps(log,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
(OUT/'queries.sql').write_text('\n\n'.join('-- '+r['label']+'\n-- parameters: '+canonical(r['parameters'])+'\n'+r['sql']+';' for r in log),encoding='utf-8')
print(json.dumps({'source_rows':len(rows),'coverage_rows':len(coverage),'polygon_candidates':len(polygon_candidates),'readonly':transaction['readonly'],'isolation':transaction['isolation'],'queries':len(log)},ensure_ascii=False))
