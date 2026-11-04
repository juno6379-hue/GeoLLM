"""Read-only independent review of spatial-agent artifacts; no DB or executor calls."""
import json,hashlib
from pathlib import Path
s=Path('outputs/new20_oracle_20261104_v1/spatial');o=Path('outputs/new20_oracle_20261104_v1/evidence')
read=lambda name:json.loads((s/name).read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
db=read('db_snapshot_receipt.json');g=read('original_and_gis_check_v2.json');ident=read('original_foid_policy.json')
sql=read('identity_policy_receipt.json');queries=read('queries.json')
scripts={name:(s/name).read_text(encoding='utf8') for name in ['collect_readonly_oracle.py','collect_identity_policy.py','original_and_gis_crosscheck.py','derive_original_identity.py']}
dist=[x for p in g['crosschecks'] for x in p['rows']]
all_margins=[abs(x['distance_m']-r) for p in db['reference_points'] for x in p['distances_all_source_objects'] for r in [1000,3000,5000]]
checks={
 'database_readonly_repeatable_read':db['transaction']['readonly']=='on' and db['transaction']['isolation']=='repeatable read',
 'sql_queries_preserved':queries==db['query_log'] and bool(queries),
 'input_receipt_hash_bound':g['input_receipt_sha256']==sha(s/'db_snapshot_receipt.json'),
 'source_identity_consistent':g['original_source_sha256']==ident['source_sha256']==db['dataset_lineage'][0]['source_sha256'],
 'source_domain_not_implicitly_user_authorized':db['dataset_binding']['status']=='PROPOSED_EXTERNAL_BENCHMARK_CONDITION_HUMAN_PENDING' and db['dataset_binding']['request_modified'] is False,
 'real_world_completeness_not_promoted':db['real_world_completeness']=='UNKNOWN',
 'original_geometry_unique_topological_match':len(g['original_vs_db_geometry'])==76 and all(m['geometry_equal'] and len(m['matches_original_record_ids'])==1 for m in g['original_vs_db_geometry']),
 'complete_original_identity_not_filled_from_missing_DB':ident['raw_complete_FOID_count']==75 and ident['database_incomplete_FOID_count']==75 and not ident['duplicate_original_FOID_groups'],
 'dedup_effect_valid_for_observed_sample':ident['sql_and_original_dedup_equal'] and sql['matches_first_snapshot_contents'],
 'full_geometry_sql_geodesic':all('ST_Centroid' not in q['sql'] for q in queries) and 'geometry::geography' in scripts['collect_readonly_oracle.py'],
 'executor_answer_not_imported':not any(token in text for text in scripts.values() for token in ['from services.', 'import services.', 'production_rows', 'observations.jsonl', 'requests.post', '/api/']),
 'distance_pairs150_all_within_005m':len(dist)==150 and all(x['absolute_difference_m']<=0.05 for x in dist),
 'threshold_margins_exceed_sampling_bound':min(all_margins)>12.5,
 'polygon_candidates_not_filled_into_requests':all(c['selection_status']=='CANDIDATE_ONLY_NOT_SELECTED_IN_REQUEST' for c in db['candidate_relations'])}
report={'scope':'INDEPENDENT_READ_ONLY_SPATIAL_ARTIFACT_REVIEW_NOT_HUMAN_GOLD','technical_status':'PASS_WITH_LIMITATIONS' if all(checks.values()) else 'REVIEW_FAILED',
 'checks':checks,'witnesses':[{'path':str(p).replace('\\','/'),'sha256':sha(p)} for p in [s/'db_snapshot_receipt.json',s/'queries.json',s/'queries.sql',s/'identity_policy_receipt.json',s/'original_and_gis_check_v2.json',s/'original_foid_policy.json']]+[{'path':str(s/name).replace('\\','/'),'sha256':sha(s/name)} for name in scripts],
 'metrics':{'source_objects':75,'original_geometries_with_coverage':76,'distance_comparisons':len(dist),'maximum_observed_distance_difference_m':max(x['absolute_difference_m'] for x in dist),'numerical_agreement_tolerance_m':0.05,'polygon_sample_upper_bound_m':12.5,'minimum_query_threshold_margin_m':min(all_margins)},
 'limitations':['Shapely.equals establishes topological geometry equality, not byte-identical WKB or identical vertex ordering; geometry_exact_match wording must use this scope.',
 '25m edge densification bounds nearest-sample error by12.5m; measured agreement<=0.05m is a separate sample result, not a global mathematical accuracy guarantee.',
 'Current methods directly query the operational projection view and compare original ENC geometry. They do not copy executor responses, but are not an independent survey of the real world.',
 'Raw75 original FOIDs are unique; exact dedup has no observed effect. No cross-source real-world facility merging is established.',
 'External dataset286 and reference polygons require contract approval; source coverage does not imply full requested region or real-world completeness.',
 'Review pins current scripts and immutable data artifacts. Historical producer script hash was not embedded in every older receipt.',
 'No new API/DB/model call was made for this cross-review; human adjudication remains pending.']}
target=o/'cross_spatial_review.json'
with target.open('x',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print(json.dumps({'status':report['technical_status'],'checks':checks,'metrics':report['metrics']},ensure_ascii=False))
