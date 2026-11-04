"""Offline development diagnostic; no benchmark claims and no source modifications."""
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import sys
import tempfile
from contextlib import ExitStack
from unittest.mock import Mock, patch

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
sys.path.insert(0,str(ROOT))
FIXTURE=ROOT/'outputs/new20_oracle_20261104_v1/contract_audit/P09_single_target_fault_fixture.json'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(v): return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def diff(a,b,path=''):
    if type(a)!=type(b): return [path]
    if isinstance(a,dict): return sum((diff(a.get(k),b.get(k),path+'/'+k) for k in sorted(a.keys()|b.keys())),[])
    if isinstance(a,list):
        if len(a)!=len(b): return [path]
        return sum((diff(x,y,path+'/'+str(i)) for i,(x,y) in enumerate(zip(a,b))),[])
    return [] if a==b else [path]

def main():
    result_path=OUT/'fixture_diagnostic_v1.json'
    if result_path.exists(): raise SystemExit('Preserve original: choose a new run file/script for another execution.')
    fixture=json.loads(FIXTURE.read_text(encoding='utf-8'))
    saved=OUT/'P09_single_target_fault_fixture.original.json'
    if saved.exists(): assert sha(saved)==sha(FIXTURE)
    else: shutil.copyfile(FIXTURE,saved)
    assert digest(fixture['clean_plan'])==fixture['clean_plan_sha256']
    assert digest(fixture['fault_plan'])==fixture['fault_plan_sha256']
    assert diff(fixture['clean_plan'],fixture['fault_plan'])==['/target_features/0']
    guards={}
    with tempfile.TemporaryDirectory(prefix='new20-validator-offline-') as temp, ExitStack() as stack:
        os.environ['APP_STATE_DB_PATH']=str(Path(temp)/'state.sqlite3')
        os.environ['DISABLE_LLM_API']='true'
        import requests,httpx,psycopg2
        for name,owner,attr in [('requests',requests.sessions.Session,'request'),('httpx',httpx.Client,'send'),('httpx_async',httpx.AsyncClient,'send'),('database',psycopg2,'connect'),('socket_connect',socket.socket,'connect'),('socket_connect_ex',socket.socket,'connect_ex')]:
            guard=Mock(side_effect=AssertionError('Offline diagnostic: '+name+' prohibited'));guards[name]=guard;stack.enter_context(patch.object(owner,attr,guard))
        from services.orchestrator.execution_validator import validate_execution_context,is_execution_authorized
        from services.orchestrator.request_constraints import capture_request_constraints
        from services.orchestrator.schema_binding_adapter import BindingResult
        from shared.schemas.agent import QueryExecutionContext,ExecutionSlots,DataBinding
        class PreservedUnverifiedBindingAdapter:
            layer_registry={}
            def __init__(self,binding): self.binding=copy.deepcopy(binding)
            def build_bindings(self,route_plan,slots):
                return BindingResult(data_bindings=[DataBinding(dataset_id=str(self.binding['dataset_id']),relation=self.binding['relation'])],tool_bindings=[],blockers=['BLOCKED_CONFIG: OFFLINE_SCHEMA_VERIFICATION_NOT_PERFORMED'],warnings=['DIAGNOSTIC_ONLY: supplied source binding preserved, not independently authorized; absent tools/SRID/snapshot remain missing'],inspected_relations={})
        def compile_plan(plan):
            # Re-keying only. Full original payload survives in context for lossless audit.
            return QueryExecutionContext(request_id='new20-p09-proposed-plan-diagnostic',original_query=fixture['request']['query'],slots=ExecutionSlots(reference_geometry=plan['reference_geometry'],crs=plan['crs'],distance_m=plan['distance_m'],target_features=list(plan['target_features']),spatial_relation=plan['spatial_operator'],operation=plan['operation']),route_plan={'analysis_type':plan['operation']},spatial={'spatial_context':copy.deepcopy(fixture['request']['spatial_context'])},context={'lossless_source_plan':copy.deepcopy(plan),'diagnostic_only':True})
        trusted=capture_request_constraints(fixture['request']['query'],fixture['request']['spatial_context'])
        clean=compile_plan(fixture['clean_plan']);fault=compile_plan(fixture['fault_plan'])
        compiled_diff=diff(clean.model_dump(mode='json'),fault.model_dump(mode='json'))
        assert compiled_diff==['/context/lossless_source_plan/target_features/0','/slots/target_features/0']
        results={}
        for label,qec,plan in [('clean',clean,fixture['clean_plan']),('fault',fault,fixture['fault_plan'])]:
            before=qec.model_dump(mode='json')
            checked=validate_execution_context(qec,binding_adapter=PreservedUnverifiedBindingAdapter(plan['source_binding']),request_constraints=trusted)
            assert qec.model_dump(mode='json')==before
            assert checked.slots==qec.slots
            results[label]={'input_qec':before,'output_qec':checked.model_dump(mode='json'),'input_unchanged':True,'semantic_slots_unchanged':True,'authorized':is_execution_authorized(checked),'blockers':checked.blockers,'request_constraint_receipt':checked.provenance.get('request_constraint_validation'),'coverage_receipt':checked.provenance.get('coverage_validation')}
        code='REQUEST_TARGET_MISMATCH'
        outcome={'scope':'DEVELOPMENT_OFFLINE_PROPOSED_PLAN_DIAGNOSTIC_NOT_B3_OR_P0_BENCHMARK','fixture_sha256':sha(FIXTURE),'preserved_fixture_sha256':sha(saved),'request_sha256':fixture['request_sha256'],'plan_hashes':{'clean':fixture['clean_plan_sha256'],'fault':fixture['fault_plan_sha256']},'compiled_diff_paths':compiled_diff,'conversion_policy':'literal field copy/rekey only; complete source plan retained; no missing CRS/source/tool/coverage inference','adapter_policy':'preserve declared source relation/id without schema verification; no data/tool authority fabricated; all native additional blockers retained','model_calls':0,'api_calls':0,'database_calls':0,'spatial_execution_attempted':False,'recovery_attempted':False,'guards':{k:v.call_count for k,v in guards.items()},'results':results,'target_fault_code_detected':any(code in x for x in results['fault']['blockers']),'clean_target_fault_absent':not any(code in x for x in results['clean']['blockers']),'shared_blockers':sorted(set(results['clean']['blockers'])&set(results['fault']['blockers'])),'interpretation':'Both plans may be blocked by missing offline metadata; clean blockage is not measured false block. Only actual production validator request-target detection under this diagnostic adapter is measured. No spatial execution/accuracy/recovery or 8-method comparison.'}
        assert all(v==0 for v in outcome['guards'].values()),outcome['guards']
        outcome['source_hashes']=[{'path':p,'sha256':sha(ROOT/p)} for p in ['services/orchestrator/execution_validator.py','services/orchestrator/request_constraints.py','services/orchestrator/spatial_coverage.py','shared/schemas/agent.py','data/s101_feature_dictionary.yaml']]
        result_path.write_text(json.dumps(outcome,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(json.dumps({k:outcome[k] for k in ['target_fault_code_detected','clean_target_fault_absent','shared_blockers','guards']},ensure_ascii=False))
if __name__=='__main__':main()
