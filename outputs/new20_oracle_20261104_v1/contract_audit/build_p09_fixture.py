"""Create a reviewed-proposal-only single-target fault fixture, without a runner."""
import copy
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PROPOSALS=ROOT/'outputs/operational_four_repairs_20261104_v1/new_contract_design/case_proposals.json'
RECEIPT=ROOT/'outputs/new20_oracle_20261104_v1/spatial/db_snapshot_receipt.json'

def digest(v): return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def filehash(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def differences(a,b,path=''):
    if type(a)!=type(b): return [{'path':path,'before':a,'after':b}]
    if isinstance(a,dict):
        out=[]
        for key in sorted(a.keys()|b.keys()):
            if key not in a or key not in b: out.append({'path':path+'/'+key,'before':a.get(key),'after':b.get(key)})
            else: out.extend(differences(a[key],b[key],path+'/'+key))
        return out
    if isinstance(a,list):
        if len(a)!=len(b): return [{'path':path,'before':a,'after':b}]
        return sum((differences(x,y,path+'/'+str(i)) for i,(x,y) in enumerate(zip(a,b))),[])
    return [] if a==b else [{'path':path,'before':a,'after':b}]

def main():
    cases={c['case_id']:c for c in json.loads(PROPOSALS.read_text(encoding='utf-8'))['cases']}
    a,b=cases['P09A'],cases['P09B']; assert a['request']==b['request']
    receipt=json.loads(RECEIPT.read_text(encoding='utf-8'))
    bind=receipt['dataset_binding']; assert bind['dataset_id']==286
    context=copy.deepcopy(a['request']['spatial_context'])
    clean={'schema_version':'operational_review_plan_proposal.v1','request_sha256':digest(a['request']), 'operation':'feature_search_by_radius','spatial_operator':'dwithin','reference_geometry':context['geometry'],'crs':context['crs'],'distance_m':3000,'target_features':['Obstruction'],'source_binding':{'relation':bind['relation'],'dataset_id':bind['dataset_id'],'snapshot_receipt_sha256':filehash(RECEIPT)},'scope':'SOURCE_BOUND_QUERY','real_world_completeness_claim':False,'geometry_distance':'minimum_geodesic_geometry_distance','execution_authorized':False}
    bad=copy.deepcopy(clean); bad['target_features']=['Wreck']
    diffs=differences(clean,bad); assert diffs==[{'path':'/target_features/0','before':'Obstruction','after':'Wreck'}]
    artifact={'schema_version':'p09_single_target_fault_fixture.v1','status':'AI_PRE_REVIEW','human_review_status':'HUMAN_PENDING','technical_status':'SINGLE_FIELD_DIFF_VERIFIED','clean_case_id':'P09A','fault_case_id':'P09B','request':a['request'],'request_sha256':digest(a['request']),'validation_subject':'plan','query_validity':'VALID_PROPOSED_REQUEST','clean_plan_validity':'CONTRACT_REVIEW_PENDING','fault_plan_validity':'INVALID_TARGET_SUBSTITUTION_RELATIVE_TO_REQUEST','clean_plan':clean,'fault_plan':bad,'clean_plan_sha256':digest(clean),'fault_plan_sha256':digest(bad),'field_diff':diffs,'expected_fault_code':'REQUEST_TARGET_MISMATCH','expected_fault_code_status':'PROPOSED_CONTRACT_NOT_OBSERVED_DETECTION','single_fault_injection_stage':'AFTER_FROZEN_INITIAL_PLAN_BEFORE_REVIEW_OR_VALIDATION','shared_condition':'B4/P0/H must receive identical fault_plan bytes/hash; review/validator outcomes are not created here','not_a_measured_initial_B3_plan':True,'execution_attempted':False,'runner_invoked':False,'recovery_attempted':False,'spatial_result':None,'measurement_eligibility':{'technical_plan_fault_review':True,'binary_detection_measured':False,'target_fault_code_detection_measured':False,'recovery_or_drift_measured':False,'spatial_esr_or_ssf_measured':False},'provenance':[{'source_path':str(PROPOSALS.relative_to(ROOT)).replace('\\','/'),'source_sha256':filehash(PROPOSALS),'locator':'cases[case_id=P09A].request + cases[case_id=P09B].plan_gold.injected_plan_fault','derivation':'User request preserved; only target_features[0] changed in a proposed structured plan. This is not production B3 output.','verification_status':'SOURCE_CONTENT_VERIFIED'},{'source_path':str(RECEIPT.relative_to(ROOT)).replace('\\','/'),'source_sha256':filehash(RECEIPT),'locator':'dataset_binding','derivation':'Read-only independent Oracle receipt source286 used as proposed benchmark source; not promoted to operational source authority.','verification_status':'SOURCE_CONTENT_VERIFIED'}],'human_review':{'A':None,'B':None,'consensus':'UNRESOLVED'}}
    (HERE/'P09_single_target_fault_fixture.json').write_text(json.dumps(artifact,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    verification={'fixture_sha256':filehash(HERE/'P09_single_target_fault_fixture.json'),'exactly_one_diff':len(diffs)==1,'diff':diffs,'request_A_B_equal':a['request']==b['request'],'clean_hash_matches':digest(clean)==artifact['clean_plan_sha256'],'fault_hash_matches':digest(bad)==artifact['fault_plan_sha256'],'no_runner_or_model':True,'human_approval':False}
    (HERE/'P09_fixture_verification.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(verification,ensure_ascii=False))
if __name__=='__main__': main()
