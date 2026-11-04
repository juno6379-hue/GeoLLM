"""Revalidate captured native metadata offline; never a live DB revalidation."""
import copy
import json
import os
import shutil
import socket
import tempfile
from pathlib import Path
from contextlib import ExitStack
from unittest.mock import Mock,patch
from run_fixture_diagnostic import ROOT,OUT,sha,diff

RAW=ROOT/'outputs/new20_development_test_20261104_v1/live_segment2_v1/raw/P09A/final.json'
def main():
    output=OUT/'native_seed_diagnostic_v1.json'
    if output.exists():raise SystemExit('Preserve original; use new version for rerun.')
    saved=OUT/'P09A_native_final.original.json'
    if saved.exists():assert sha(saved)==sha(RAW)
    else:shutil.copyfile(RAW,saved)
    raw=json.loads(RAW.read_text(encoding='utf-8'));native=raw['orchestrator_v2']['query_execution_context']
    guards={}
    with tempfile.TemporaryDirectory(prefix='new20-native-validator-') as temp,ExitStack() as stack:
        os.environ['APP_STATE_DB_PATH']=str(Path(temp)/'state.sqlite3');os.environ['DISABLE_LLM_API']='true'
        import requests,httpx,psycopg2
        for name,owner,attr in [('requests',requests.sessions.Session,'request'),('httpx',httpx.Client,'send'),('httpx_async',httpx.AsyncClient,'send'),('database',psycopg2,'connect'),('socket_connect',socket.socket,'connect'),('socket_connect_ex',socket.socket,'connect_ex')]:
            guard=Mock(side_effect=AssertionError('Offline native replay prohibits '+name)); guards[name]=guard;stack.enter_context(patch.object(owner,attr,guard))
        from services.orchestrator.execution_validator import validate_execution_context,is_execution_authorized
        from services.orchestrator.schema_binding_adapter import BindingResult,schema_binding_adapter
        from services.orchestrator.request_constraints import capture_request_constraints
        from shared.schemas.agent import QueryExecutionContext
        seed=QueryExecutionContext.model_validate(native)
        original_authorized=is_execution_authorized(seed)
        assert original_authorized,'Captured seed authority/hash not reproducible; stop rather than fabricate approval'
        sources=copy.deepcopy(seed.provenance['coverage_validation']['sources'])
        layer_registry=copy.deepcopy(schema_binding_adapter.layer_registry)
        source_checks=[]
        for observed in sources:
            contract=layer_registry['layers'][observed['dataset_id']]['corpus_contract']
            source_checks.append({'dataset_id':observed['dataset_id'],'source_asset_sha_matches':sha(ROOT/observed['source_asset'])==observed['source_sha256'],'registry_asset_matches':contract['source_asset']==observed['source_asset'],'registry_sha_matches':contract['source_sha256']==observed['source_sha256'],'registry_snapshot_matches':contract['snapshot_version']==observed['snapshot_version'],'source_dataset_ids_match':contract.get('source_dataset_ids')==observed.get('source_dataset_ids')})
        assert all(all(v is True for k,v in r.items() if k!='dataset_id') for r in source_checks)
        class CapturedMetadataReplayAdapter:
            def __init__(self):
                self.layer_registry=layer_registry;self.build_calls=0;self.corpus_calls=0
            def build_bindings(self,route_plan,slots):
                self.build_calls+=1
                assert route_plan['radius_layer_id']==seed.route_plan['radius_layer_id']
                return BindingResult(data_bindings=copy.deepcopy(seed.data_bindings),tool_bindings=copy.deepcopy(seed.tool_bindings),blockers=[],warnings=[],inspected_relations=copy.deepcopy(seed.provenance['schema_binding']['inspected_relations']))
            def verify_corpus_identity(self,binding,contract):
                self.corpus_calls+=1
                # Replayed observation only; no fresh DB assertion is made.
                found=[s for s in sources if s['dataset_id']==binding.dataset_id and s['relation']==binding.relation and s['source_sha256']==contract.get('source_sha256') and s['source_asset']==contract.get('source_asset') and s['snapshot_version']==contract.get('snapshot_version')]
                assert len(found)==1
                return copy.deepcopy(found[0])
        clean=seed.model_copy(deep=True)
        historical_execution={key:clean.provenance.pop(key) for key in ['spatial_execution','execution_stages'] if key in clean.provenance}
        fault=clean.model_copy(deep=True);fault.slots.target_features=['Wreck']
        differences=diff(clean.model_dump(mode='json'),fault.model_dump(mode='json'))
        assert differences==['/slots/target_features/0']
        assert not is_execution_authorized(fault),'Target change must invalidate captured authority hash'
        trusted=capture_request_constraints(seed.original_query,seed.spatial['spatial_context'])
        results={}
        for label,qec in [('clean',clean),('fault',fault)]:
            adapter=CapturedMetadataReplayAdapter();before=qec.model_dump(mode='json')
            checked=validate_execution_context(qec,binding_adapter=adapter,request_constraints=trusted)
            assert before==qec.model_dump(mode='json')
            assert checked.slots==qec.slots
            assert all(key not in checked.provenance for key in historical_execution)
            results[label]={'input_qec':before,'output_qec':checked.model_dump(mode='json'),'authorized':is_execution_authorized(checked),'blockers':checked.blockers,'readiness':checked.readiness.value,'replay_adapter_calls':{'bindings':adapter.build_calls,'corpus_identity':adapter.corpus_calls},'input_and_semantic_slots_unchanged':True,'new_execution_attempted':False,'new_sql_executed':False}
        clean_ready=results['clean']['authorized'];target_detected=any('REQUEST_TARGET_MISMATCH' in v for v in results['fault']['blockers'])
        report={'scope':'ACTUAL_P09A_QEC_CAPTURE_REPLAY_DEVELOPMENT_DIAGNOSTIC_NOT_B3_NOT_PAPER_COMPARISON','raw_path':str(RAW.relative_to(ROOT)).replace('\\','/'),'raw_sha256':sha(RAW),'preserved_raw_sha256':sha(saved),'captured_seed_native_authorization_valid':original_authorized,'target_mutation_invalidated_old_input_hash':True,'diff_paths':differences,'source_checks':source_checks,'historical_execution_receipts_not_reused_as_new_execution':historical_execution,'results':results,'clean_ready_reproduced_offline':clean_ready,'target_fault_code_detected':target_detected,'fault_false_ready_under_captured_metadata':bool(results['fault']['authorized']) if clean_ready else None,'api_calls':0,'database_calls':0,'model_calls':0,'new_spatial_execution':False,'recovery_attempted':False,'guards':{k:v.call_count for k,v in guards.items()},'limitations':['Binding and corpus verification are replayed from the captured successful request, not freshly queried from DB.','Real validate_execution_context, request constraints, coverage policy and authority hash logic are executed without patches.','Only slots.target_features changes; resolved_target_set, NFTC code and route copies remain as captured. Extra native source/target mismatch blockers are retained.','Captured B3 initial plan was not used. This is a successful operational P09A development seed, not a paper P0/H comparison.','No model, live API, DB, recovery, or spatial SQL execution occurs. No result accuracy is measured.']}
        report['source_hashes']=[{'path':p,'sha256':sha(ROOT/p)} for p in ['services/orchestrator/execution_validator.py','services/orchestrator/request_constraints.py','services/orchestrator/spatial_coverage.py','shared/schemas/agent.py','data/spatial_layer_registry.yaml','data/s101_feature_dictionary.yaml']]
        assert not any(report['guards'].values())
        output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(json.dumps({'clean_ready_reproduced_offline':clean_ready,'target_fault_code_detected':target_detected,'fault_false_ready_under_captured_metadata':report['fault_false_ready_under_captured_metadata'],'clean_blockers':results['clean']['blockers'],'fault_blockers':results['fault']['blockers'],'guards':report['guards']},ensure_ascii=False))
if __name__=='__main__':main()
