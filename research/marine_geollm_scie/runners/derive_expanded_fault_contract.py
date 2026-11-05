"""Revalidate immutable 69 development cases against an explicitly new snapshot.

Independent SQL/GIS Oracle and native plan validation are separate evidence.
Changed object truth blocks derivation; this module never edits existing GOLD.
"""
import argparse
import base64
import copy
import hashlib
import json
import math
from pathlib import Path
import subprocess

from .expanded_fault_contract import VERSION
from .expanded_fault_runner import load_contract
from .study_identity import database_for_profile
from .binding_snapshot import ROOT, verify_files
from .matched_branches import plan_hash, save_new

DERIVATION = 'expanded69_immutable_cases_new_snapshot_oracle_v1'
DISTANCE_TOLERANCE_M = 0.0001
ORACLE_SQL = """WITH request AS (
 SELECT convert_from(decode('__PARAMETERS__','base64'),'UTF8')::jsonb AS value
), measured AS (
 SELECT f.feature_instance_id::text AS source_id,
 ST_AsGeoJSON(f.geometry)::jsonb AS geometry,
 encode(sha256(ST_AsEWKB(f.geometry)),'hex') AS geometry_sha256,
 f.attributes,
 ST_Distance(f.geometry::geography,
     ST_GeomFromText(request.value->>'reference_geometry',4326)::geography) AS distance_m,
 (request.value->>'radius_m')::double precision AS radius_m
 FROM projection.s101_feature_current f CROSS JOIN request
 WHERE f.feature_type_name='Wreck' AND f.geometry IS NOT NULL
   AND ST_IsValid(f.geometry) AND NOT ST_IsEmpty(f.geometry)
)
SELECT coalesce(jsonb_agg(jsonb_build_object('source_id',source_id,'geometry',geometry,
 'geometry_sha256',geometry_sha256,'attributes',attributes,'distance_m',distance_m)
 ORDER BY source_id),'[]'::jsonb)::text FROM measured WHERE distance_m<=radius_m"""


def safe_path(value):
    p=Path(value).resolve()
    if 'holdout' in str(p).lower():raise ValueError('Holdout forbidden before read')
    return p


def sha(p):return hashlib.sha256(safe_path(p).read_bytes()).hexdigest()
def read(p):return json.loads(safe_path(p).read_text(encoding='utf8'))


def independent_oracle(database,record,parameters):
    """Direct SELECT-only psql transaction; no V2Executor query construction."""
    from ..baselines.v2_runtime import _snapshot_guard
    geometry=parameters.get('reference_geometry');radius=parameters.get('radius_m')
    if not isinstance(geometry,str) or type(radius) not in (int,float) or not math.isfinite(radius) or radius<=0:
        raise ValueError('Invalid immutable Oracle parameters')
    encoded=base64.b64encode(json.dumps(parameters,ensure_ascii=False).encode()).decode('ascii')
    query=ORACLE_SQL.replace('__PARAMETERS__',encoded)
    statement="BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY; SET LOCAL statement_timeout='30000ms'; "+_snapshot_guard(record)+query+'; ROLLBACK;'
    command=['docker','exec','-i','marine-scie-pilot-db','psql','-X','-qAt','-v','ON_ERROR_STOP=1','-U','postgres','-d',database]
    result=subprocess.run(command,input=statement,capture_output=True,text=True,encoding='utf8',timeout=45)
    if result.returncode:raise RuntimeError('INDEPENDENT_ORACLE_SQL_FAILED')
    rows=json.loads(result.stdout.strip())
    return rows,dict(database=database,container='marine-scie-pilot-db',readonly=True,
        isolation='REPEATABLE READ',statement_sha256=hashlib.sha256(statement.encode()).hexdigest(),
        sql_template_sha256=hashlib.sha256(ORACLE_SQL.encode()).hexdigest(),
        source_guard_sha256=record['sha256'],source_rows=record['rows'],process_returncode=result.returncode,
        executor_used=False,model_calls=0)


def independent_distance(reference,geometry):
    """Fixed Oracle GIS check: points, or robust small-polygon interior only.

    Geodesically subdivided polygon rings are projected to local AEQD. A 5 cm
    boundary margin is required; exterior/boundary polygon cases fail closed
    instead of substituting centroid or unverified approximate distance.
    """
    from pyproj import Geod,CRS,Transformer
    from shapely.geometry import Polygon,Point
    geod=Geod(ellps='WGS84')
    if geometry.get('type')=='Point' and len(geometry.get('coordinates',[]))==2:
        lon,lat=geometry['coordinates']
        return geod.inv(reference.x,reference.y,lon,lat)[2]
    if geometry.get('type')!='Polygon':raise ValueError('Unsupported independent geometry')
    rings=geometry.get('coordinates') or []
    coordinates=[point for ring in rings for point in ring]
    if (not coordinates or any(len(point)!=2 for point in coordinates)
            or max(point[0] for point in coordinates)-min(point[0] for point in coordinates)>1
            or max(point[1] for point in coordinates)-min(point[1] for point in coordinates)>1):
        raise ValueError('Polygon outside declared small-geometry check')
    transform=Transformer.from_crs('EPSG:4326',CRS.from_proj4(
        f'+proj=aeqd +lat_0={reference.y} +lon_0={reference.x} +datum=WGS84 +units=m'),always_xy=True)
    projected=[]
    for ring in rings:
        if len(ring)<4 or ring[0]!=ring[-1]:raise ValueError('Polygon ring not closed')
        expanded=[]
        for start,end in zip(ring,ring[1:]):
            length=geod.inv(*start,*end)[2]
            if not math.isfinite(length) or length>10000:raise ValueError('Polygon edge outside check bounds')
            count=max(0,math.ceil(length)-1)
            expanded.append(start)
            if count:expanded.extend(geod.npts(*start,*end,count))
        expanded.append(ring[-1]);projected.append([transform.transform(*point) for point in expanded])
    polygon=Polygon(projected[0],projected[1:]);origin=Point(0,0)
    if not polygon.is_valid or not polygon.contains(origin) or polygon.boundary.distance(origin)<=0.05:
        raise ValueError('Polygon non-interior/near-boundary distance requires a separate GIS Oracle')
    return 0.0


def compare_oracle(old, current, parameters):
    """Preserve object identity, original geometry and attributes; recompute distance."""
    from shapely import wkt
    before={str(row['source_id']):row for row in old['rows']}
    after={str(row['source_id']):row for row in current}
    issues=[]
    if len(before)!=len(old['rows']) or len(after)!=len(current):issues.append('DUPLICATE_OBJECT_IDS')
    if not before or not after:issues.append('NONEMPTY_ORACLE_REQUIRED')
    if set(before)!=set(after):issues.append('OBJECT_SET_CHANGED')
    if sorted(before)!=sorted(map(str,old['object_ids'])):issues.append('OLD_ORACLE_ID_INCONSISTENCY')
    max_delta=0.0;max_gis_delta=0.0
    reference=wkt.loads(parameters['reference_geometry'])
    if reference.geom_type!='Point' or not reference.is_valid or reference.is_empty:
        raise ValueError('Independent fixed Oracle requires a valid point reference')
    for identity in sorted(set(before)&set(after)):
        a,b=before[identity],after[identity]
        for field in ('geometry_sha256','geometry','attributes'):
            if a.get(field)!=b.get(field):issues.append(field.upper()+'_CHANGED:'+identity)
        if type(b.get('distance_m')) not in (float,int) or not math.isfinite(b['distance_m']):
            issues.append('DISTANCE_UNMEASURED:'+identity);continue
        delta=abs(a['distance_m']-b['distance_m']);max_delta=max(max_delta,delta)
        if delta>DISTANCE_TOLERANCE_M:issues.append('DISTANCE_CHANGED:'+identity)
        try:distance=independent_distance(reference,b.get('geometry') or {})
        except ValueError:
            issues.append('INDEPENDENT_GIS_DISTANCE_UNVERIFIED:'+identity);continue
        delta=abs(distance-b['distance_m']);max_gis_delta=max(max_gis_delta,delta)
        if not math.isfinite(distance) or delta>DISTANCE_TOLERANCE_M:issues.append('INDEPENDENT_GIS_DISTANCE_MISMATCH:'+identity)
        if distance>parameters['radius_m']+DISTANCE_TOLERANCE_M:issues.append('OUTSIDE_INDEPENDENT_RADIUS:'+identity)
    return dict(passed=not issues,issues=issues,old_object_ids=sorted(before),new_object_ids=sorted(after),
        distance_tolerance_m=DISTANCE_TOLERANCE_M,max_old_new_distance_delta_m=max_delta,
        max_postgis_pyproj_distance_delta_m=max_gis_delta,
        oracle_scope='SOURCE_BOUND_FIXED_WRECK_SETS_NOT_REAL_WORLD_COMPLETENESS',
        independent_geometry_check='pyproj.Geod point distance; 1m geodesic polygon segments/local AEQD strict interior with 5cm margin; not executor result')


def native_clean_checks(profile,snapshot,cases,oracles):
    """Native checks may fail; they never supply or alter the Oracle truth."""
    from ..baselines.v2_runtime import ObservedDatabase,V2Executor,validator_for
    from .eight_fault_recovery import detect,execution_success,returned_ids
    database=database_for_profile(profile,snapshot)
    executor=V2Executor(ObservedDatabase(database=database,container='marine-scie-pilot-db'),
        catalogue=ROOT/profile['catalogue']['path'],catalogue_sha256=profile['catalogue']['sha256'],
        anchors=profile.get('anchors',[]),coverage=profile['coverage'],
        reference_geometries=profile.get('reference_geometries',{}),snapshot_manifest=profile['snapshot_manifest'])
    results=[]
    for case in cases:
        if case['pair_role']!='clean':continue
        candidate=copy.deepcopy(case['plan']);before=plan_hash(candidate)
        if candidate.get('action')=='clarify':
            # A fixture's explicit nonexecuting action is not evidence of an
            # end-to-end model producing correct clarification.
            results.append(dict(case_id=case['case_id'],passed=True,execution_attempted=False,
                native_validation_performed=False,scope='FIXED_CLARIFICATION_PLAN_ONLY_NOT_MODEL_BEHAVIOR'))
            continue
        detection=detect(candidate,validator_for(executor,query=case['query'],spatial_context=case['spatial_context']),query=case['query'])
        execution=executor.execute(candidate) if detection['invalid'] is False else None
        expected=oracles[case['oracle_base_id']]['object_ids']
        actual=returned_ids(execution) if execution else None
        passed=bool(execution and execution_success(execution) is True and actual==expected)
        if before!=plan_hash(candidate):raise ValueError('Native validation mutated preserved clean plan')
        results.append(dict(case_id=case['case_id'],passed=passed,detection=detection,execution=execution,
            execution_attempted=execution is not None,expected_object_ids=expected,actual_object_ids=actual,
            scope='NATIVE_CLEAN_SOURCE_BOUND_SPATIAL_RETRIEVAL; attribute/evidence answer obligations remain separate'))
    return results


def derive(profile_path,parent_contract,output):
    profile_path,parent_contract,output=map(safe_path,(profile_path,parent_contract,output))
    if output.exists() or output.is_relative_to(parent_contract):raise FileExistsError('Fresh separate contract required')
    original,old_oracles,old_manifest=load_contract(parent_contract)
    if len(original['cases'])!=69 or len({case['case_id'] for case in original['cases']})!=69:
        raise ValueError('Exactly 69 immutable cases required')
    old_snapshot=safe_path(original['snapshot_manifest']['path'])
    if sha(old_snapshot)!=original['snapshot_manifest']['sha256']:raise ValueError('Old snapshot pin changed')
    if len(old_oracles)!=3:raise ValueError('Exactly three preserved Oracle bases required')
    profile=read(profile_path);snapshot_path=safe_path(profile['snapshot_manifest']['path'])
    if sha(snapshot_path)!=profile['snapshot_manifest']['sha256']:raise ValueError('New snapshot pin mismatch')
    snapshot=read(snapshot_path);database=database_for_profile(profile,snapshot)
    verify_files(snapshot,snapshot_path.parent)
    record=next(row for row in snapshot['relations'] if row['relation']=='projection.s101_feature_current')
    files=[profile_path,snapshot_path,old_snapshot,Path(__file__),parent_contract/'manifest.json',
        *[parent_contract/name for name in old_manifest['files']]]
    pins={str(p):sha(p) for p in files}
    output.mkdir(parents=True)
    state=dict(version=DERIVATION,status='VERIFYING_NEW_ORACLE',model_calls=0,database_writes=False,
        original_files_modified=False,holdout_used=False,profile_path=str(profile_path),
        parent_contract_sha256=sha(parent_contract/'manifest.json'),database=database,
        old_projection_rows=read(old_snapshot)['relations'],new_projection_rows=record['rows'])
    # Store only the old projection count, never conflate a larger corpus with changed spatial truth.
    state['old_projection_rows']=next(row['rows'] for row in state['old_projection_rows'] if row['relation']=='projection.s101_feature_current')
    oracles={};comparisons={}
    try:
        for base_id,old in old_oracles.items():
            parameters=copy.deepcopy(old['parameters'])
            current,proof=independent_oracle(database,record,parameters)
            comparison=compare_oracle(old,current,parameters);comparisons[base_id]=comparison
            oracles[base_id]=dict(object_ids=sorted(str(row['source_id']) for row in current),rows=current,
                sql=ORACLE_SQL,parameters=parameters,source_snapshot=profile['snapshot_manifest'],
                source_sha256=record['sha256'],independent_sql_receipt=proof,
                old_truth_comparison=comparison)
        save_new(output/'oracles.json',oracles);save_new(output/'oracle_comparison.json',comparisons)
        if not all(item['passed'] for item in comparisons.values()):
            state['status']='BLOCKED_ORACLE_CHANGED'
            raise ValueError('Original Oracle truth differs; separate approval/version required')
        controls=native_clean_checks(profile,snapshot,original['cases'],oracles)
        save_new(output/'clean_verification.json',controls)
        if not controls or not all(item['passed'] for item in controls):
            state['status']='BLOCKED_NATIVE_CLEAN_CONTROL'
            raise ValueError('Native clean control failed; Oracle remains independently verified')
        contract=copy.deepcopy(original)
        contract['snapshot_manifest']=copy.deepcopy(profile['snapshot_manifest'])
        contract['derivation']=dict(version=DERIVATION,parent_manifest_sha256=sha(parent_contract/'manifest.json'),
            cases_changed=False,old_oracle_truth_changed=False,source_snapshot_changed=True,
            oracle_transport='independent psql READ ONLY; native executor never provides truth')
        if contract['cases']!=original['cases']:raise ValueError('Immutable cases changed')
        save_new(output/'contract.json',contract)
        state['status']='READY_FOR_FROZEN_MODEL_RUN'
    except BaseException as exc:
        if state['status']=='VERIFYING_NEW_ORACLE':state['status']='BLOCKED_DERIVATION_ERROR'
        state.update(error_type=type(exc).__name__,error=str(exc))
        raise
    finally:
        unchanged=all(sha(filename)==digest for filename,digest in pins.items())
        state['source_inputs_unchanged']=unchanged;state['input_hashes']=pins
        if not unchanged:state['status']='BLOCKED_SOURCE_CHANGED'
        save_new(output/'derivation_receipt.json',state)
        manifest=dict(version=VERSION,status=state['status'],model_calls=0,database_writes=False,
            holdout_used=False,cases=69,expected_observations=207,nonempty_bases=len(oracles),
            files={p.name:sha(p) for p in output.iterdir() if p.is_file()})
        save_new(output/'manifest.json',manifest)
        if not unchanged:raise ValueError('Source/input changed during derivation')
    return manifest


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ('profile','parent-contract','output'):parser.add_argument('--'+name,required=True)
    args=parser.parse_args()
    print(json.dumps(derive(args.profile,args.parent_contract,args.output),ensure_ascii=False))
