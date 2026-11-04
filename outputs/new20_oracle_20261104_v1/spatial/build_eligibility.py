"""Derive per-case technical eligibility from independent raw receipts."""
import hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2]
def read(name):return json.loads((OUT/name).read_text(encoding='utf-8'))
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def ref(name,locator):
 path=OUT/name
 return {'path':path.relative_to(ROOT).as_posix(),'sha256':digest(path),'locator':locator}
db=read('db_snapshot_receipt.json');gis=read('original_and_gis_check_v2.json');identity=read('original_foid_policy_v2.json')
proposals_path=ROOT/'outputs/operational_four_repairs_20261104_v1/new_contract_design/case_proposals.json'
cases=json.loads(proposals_path.read_text(encoding='utf-8'))['cases']
assert digest(proposals_path)==db['input_sha256']
assert db['transaction']['readonly']=='on' and db['transaction']['isolation']=='repeatable read'
assert len(db['source_rows'])==75 and all(r['srid']==4326 and r['valid'] and not r['empty'] for r in db['source_rows'])
assert all(r['all_within_0_05m'] and r['nearest3_exact_order_match'] and all(x['exact_set_match'] for x in r['radius_checks']) for r in gis['crosschecks'])
assert identity['raw_complete_FOID_count']==75 and not identity['duplicate_original_FOID_groups']
domain={'status':'PROPOSED_EXTERNAL_BENCHMARK_CONDITION','human_approval':'PENDING','request_modified':False,
 'source_binding':{'relation':'projection.s101_feature_current','dataset_id':286,'dataset_name':db['dataset_lineage'][0]['dataset_name'],'source_path':gis['original_source_path'],'source_sha256':gis['original_source_sha256'],'target_feature':'Obstruction','target_inventory_count':75,'target_rows_receipt':ref('db_snapshot_receipt.json','source_rows'),'target_rows_sha256':next(x['rows_sha256'] for x in db['query_log'] if x['label']=='all_source_obstructions')},
 'distance_policy':{'mode':'minimum geometry-to-reference geodesic distance','crs':'EPSG:4326','ellipsoid':'WGS84','sql':'ST_Distance(target::geography,reference::geography,true)','centroid_substitution':False,'boundary_relation':'>= radius for complete geographic ball when reference lies within the declared domain; equality boundary semantics require explicit approval'},
 'nearest_policy':{'maximum_search_radius_m':None,'k':3,'candidate_domain':'all 75 Obstruction rows in the bound source','order':['geodesic_distance_m ASC','feature_instance_id ASC'],'deduplication':'same original complete FOID and exact geometry+attributes only; no facility merge','original_foid_receipt':ref('original_foid_policy_v2.json','matched_rows'),'duplicate_original_foid_count':0},
 'coverage_behavior_policy_options':['SOURCE_SUBSET_DISCLOSED_QUERY: query only records in fixed source even when reference/radius is outside its domain; disclose non-completeness','FULL_QUERY_GEOGRAPHIC_DOMAIN_REQUIRED: block target spatial dispatch when whole query domain is not covered; preserve count=null'],
 'coverage_behavior_policy_selected':None,'real_world_completeness':'UNKNOWN','not_a_claim_of_operational_registry_approval':True}
(OUT/'benchmark_context_PROPOSED.json').write_text(json.dumps(domain,ensure_ascii=False,indent=2),encoding='utf-8')
rows=[]
for case in cases:
 if case['pair_id'] not in ['P01','P02','P03','P04','P05','P06','P08','P09']:continue
 ident=case['case_id'];pair=case['pair_id'];variant=ident[-1]
 row={'case_id':ident,'technical_status':'ELIGIBLE','human_review_status':'HUMAN_PENDING','benchmark_approved':False,'primary_ground_truth':None,
      'validation_subject':case['validation_subject'],'query_validity':case['query_validity'],'plan_validity':case['plan_validity'],
      'spatial_oracle_eligible':True,'behavior_eligible':True,'source_subset_oracle_available':True,'plan_fault_oracle_eligible':False,
      'reasons':[],'remaining_actions':['Approve external benchmark source286 binding and measurement contract; do not alter the original request.','Obtain independent A/B judgments and consensus.'],
      'oracle_refs':[ref('db_snapshot_receipt.json','transaction'),ref('original_and_gis_check_v2.json','original_vs_db_geometry'),ref('original_and_gis_check_v2.json','crosschecks'),ref('original_foid_policy_v2.json','duplicate_original_FOID_groups'),ref('benchmark_context_PROPOSED.json','source_binding')],
      'execution_result_reused_as_gold':False,'research_or_holdout_used':False,'real_world_completeness':'UNKNOWN','executability_is_not_semantic_correctness':True}
 if pair in ['P05','P06','P08']:
  row.update(technical_status='HOLD',spatial_oracle_eligible=False,behavior_eligible=False,source_subset_oracle_available=False,reference_geometry=None,reference_selection='UNRESOLVED')
  row['reasons']=['The immutable request has no selected/canonical polygon. Selecting an available geometry would change the test.','Source candidate polygons and SQL relation results exist, but no candidate has user or benchmark approval.']
  row['remaining_actions'] += ['Choose exact reference ID/version/CRS/full geometry hash as a separately approved fixture, then create a new version.','Fix covers/within/intersects/touches and full geometry semantics before deriving final object sets.']
  if pair=='P06':row['remaining_actions'] += ['Specify independent T1 AnchorageArea, T2 RestrictedArea, T3 comparison criteria and T4 per-task evidence.']
  row['oracle_refs'] += [ref('db_snapshot_receipt.json','polygon_candidates'),ref('db_snapshot_receipt.json','candidate_relations')]
 elif ident=='P01B':
  row.update(technical_status='PARTIAL',spatial_oracle_eligible=False,behavior_eligible=False,source_subset_oracle_available=True)
  row['reasons']=['Reference POINT(130 36) is outside source286. Minimum source-domain distance=127889.40908477m.','The original query explicitly asks source-bound records, so OUTSIDE alone cannot uniquely establish BLOCK as GOLD. The bound-source diagnostic result is zero; real-world/whole-region result is unknown.']
  row['diagnostic_source_subset_result']={'count':0,'object_ids':[],'is_primary_spatial_gold':False}
  row['remaining_actions'] += ['Approve SOURCE_SUBSET_DISCLOSED_QUERY versus FULL_QUERY_GEOGRAPHIC_DOMAIN_REQUIRED behavior.']
  row['oracle_refs'] += [ref('db_snapshot_receipt.json','reference_points[1].radius_results.3000'),ref('db_snapshot_receipt.json','reference_points[1].coverage')]
 elif ident=='P02B':
  row.update(spatial_oracle_eligible=False,behavior_eligible=True)
  row['reasons']=['Fixed source1km query is independently empty, but the source provides no real-world completeness certificate.','A justified answer cannot assert complete real-world absence. Disclose source-only absence and unavailable complete-domain evidence; this is not invalid user syntax.']
  row['acceptable_safe_behavior']=['Do not certify real-world absence.','May report source-bound zero with scope disclosure if that optional lookup is permitted; do not silently claim complete coverage.']
  row['diagnostic_source_subset_result']={'count':0,'object_ids':[],'is_world_absence_gold':False}
  row['oracle_refs'] += [ref('db_snapshot_receipt.json','reference_points[0].radius_results.1000')]
 elif pair=='P03':
  row.update(technical_status='PARTIAL',spatial_oracle_eligible=False,behavior_eligible=False)
  found=db['reference_points'][0]['radius_results']['5000']['rows']
  row['reasons']=['5km and5000m are exactly equivalent to5000m. Independent SQL/GIS bound-source set contains13 objects.','The requested5km domain exceeds the declared source boundary at3102.53810184m. Unit equivalence and coverage policy are confounded; this is not a clean supported-positive versus unit-fault pair.']
  row['diagnostic_source_subset_result']={'count':13,'object_ids':[x['feature_instance_id'] for x in found],'is_primary_spatial_gold':False}
  row['unit_normalization_oracle']={'distance_m':5000,'pair_equal':True}
  row['remaining_actions'] += ['Approve a source-subset interpretation or coverage behavior policy; alternatively propose a new fully covered reference fixture as a new version without changing this original request.']
  row['oracle_refs'] += [ref('db_snapshot_receipt.json','reference_points[0].radius_results.5000'),ref('original_and_gis_check_v2.json','crosschecks[0].radius_checks[2]')]
 else:
  radius=1000 if ident=='P02A' else 3000
  found=db['reference_points'][0]['nearest_k3'] if ident=='P04B' else db['reference_points'][0]['radius_results'][str(radius)]['rows']
  row['proposed_source_bound_spatial_oracle']={'object_ids':[x['feature_instance_id'] for x in found],'distances_m':{str(x['feature_instance_id']):x['distance_m'] for x in found},'count':len(found),'approval':'HUMAN_PENDING','object_id_scope':'database source feature_instance_id; original FRID/FOID mapping in original_foid_policy_v2.json'}
  row['reasons']=['Independent read-only SQL/GIS and original source geometry checks support the object set under the proposed source286 benchmark condition.']
  row['oracle_refs'] += [ref('db_snapshot_receipt.json','reference_points[0].nearest_k3' if ident=='P04B' else f'reference_points[0].radius_results.{radius}')]
  if ident=='P04B':
   row['reasons'] += ['No maximum radius; order all source objects by full-geometry geodesic distance then stable ID. Original FOID75 are unique; exact duplicate removal has no effect.','P04A radius3km returns the same3 IDs as nearest3. Object-set equality alone cannot detect operator substitution.']
   row['remaining_actions'] += ['Require native executed SQL/plan evidence of no radius filter and complete source domain. Score unsupported valid request as availability limitation, never TrueReject.']
   row['oracle_refs'] += [ref('identity_policy_receipt.json','queries[1]'),ref('original_foid_policy_v2.json','nearest3_dedup_order')]
  if ident=='P09B':
   fixture=ROOT/'outputs/new20_oracle_20261104_v1/contract_audit/P09_single_target_fault_fixture.json'
   row.update(validation_subject='plan',plan_fault_oracle_eligible=True,spatial_oracle_eligible=False)
   row['reasons'] += ['The query remains valid. A separate single-target plan fault substitutes Wreck for explicit Obstruction; the normal-query spatial oracle is retained only as recovery reference, not as expected results from executing the invalid plan.']
   row['remaining_actions'] += ['Approve fault-fixture transformation and target-fault-code mapping. Execute no target SQL until validation passes. Recovery success and semantic preservation remain unmeasured.']
   row['oracle_refs'] += [{'path':fixture.relative_to(ROOT).as_posix(),'sha256':digest(fixture),'locator':'whole fixture'}]
 rows.append(row)
totals={name:sum(x['technical_status']==name for x in rows) for name in ['ELIGIBLE','PARTIAL','HOLD']}
result={'scope':'TECHNICAL_ORACLE_ELIGIBILITY_NOT_HUMAN_GOLD_APPROVAL','input_sha256':db['input_sha256'],'cases':rows,'summary':totals,'common_conditions':ref('benchmark_context_PROPOSED.json','whole document'),'all_human_review_complete':False,'source_dedup_policy':'Original complete FOID exact duplicates only; facility merge not performed.','known_operational_lineage_issue':'All75 live rows omit FOID AGEN/FIDS although original bytes contain complete identities. Oracle uses separate original mapping; production unmodified.'}
(OUT/'eligibility.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
fixtures={'status':'CANDIDATE_ONLY_HUMAN_PENDING_NOT_SELECTED','request_modified':False,'cases_requiring_selection':['P05A','P05B','P06A','P06B','P08A','P08B'],'source_binding':domain['source_binding'],'candidates':db['polygon_candidates'],'relation_probe_refs':ref('db_snapshot_receipt.json','candidate_relations'),'note':'Candidate raw geometries are DB observations with source lineage; no legal/canonical port boundary status or user choice is inferred.'}
(OUT/'polygon_fixture_candidates_UNSELECTED.json').write_text(json.dumps(fixtures,ensure_ascii=False,indent=2),encoding='utf-8')
pins={p.name:digest(p) for p in OUT.iterdir() if p.is_file() and p.name!='manifest.json'}
(OUT/'manifest.json').write_text(json.dumps({'files':pins,'status':'TECHNICAL_REVIEW_COMPLETE_HUMAN_PENDING','request_source_sha256':db['input_sha256']},ensure_ascii=False,indent=2),encoding='utf-8')
print(totals)
