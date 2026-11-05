"""Offline regression tests; all remote connection entry points are denied."""
import sys
sys.dont_write_bytecode=True
import copy
import importlib.util
import json
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('ablation_output_measurement',HERE/'measure_ablation.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def case(cid='C'):
    return {'case_id':cid,'query':'selected object definition','spatial_context':None}
def contract(cid='C'):
    return {'case_id':cid,'equivalence_group':'G','evaluation_stratum':'SOURCE_BOUND_DOCUMENT_OR_EXISTING_Q4','machine_checks':[]}
def row(cid='C',profile='full_p1'):
    return {'method':'FULL_GRAPH','case_id':cid,'query':case(cid)['query'],'source_case':case(cid),'repeat':0,
      'configuration_id':profile,'status':'GRAPH_RETURNED','final_state':{'final_dict':{'status':'BLOCKED','error_code':'DATA_OUT_OF_SCOPE','structured_result':{}}},
      'execution_observation':{'observation_complete':True,'events':[]}}
def receipt(profile='full_p1',reached=False):
    events=[];rows=[]
    for hook,(component,role) in m.expected_hook_metadata().items():
        enabled=component!=m.DISABLED[profile]
        bypass=bool(reached and not enabled and role=='intervention')
        if bypass:events.append({'case_id':'C','task_id':'T','hook':hook,'action':'BYPASS'})
        rows.append({'hook':hook,'component':component,'role':role,'enabled':enabled,'bypass_calls':int(bypass),
          'original_body_calls':0,'original_dispatch_calls':0,'status':'REMOVED_AND_REACHED' if bypass else 'NOT_REACHED'})
    return {'configuration_id':profile,'case_id':'C','task_id':'T','module_receipts':rows,'events':events,
      'disabled_component_reached':reached,'instrumentation_complete':True,'leak_free':True,
      'intervention_identifiability':'FULL_REFERENCE' if profile=='full_p1' else 'SCOPED_INTERVENTION_OBSERVED_COUPLING_REQUIRES_REVIEW' if reached else 'NOT_REACHED',
      'recovery_removal_measured':False}
def metric_row(cid='C',cluster='G',value=False,cohort='legacy18'):
    return {'cohort':cohort,'case_id':cid,'input_sha256':'same'+cid,'contract_sha256':'contract'+cid,
      'cluster':cluster,'spatial_eligible':True,'metrics':{'runtime_exception_error':value,'spatial_oracle_error':value}}

class TestMeasurement(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.net=patch.object(socket,'create_connection',side_effect=AssertionError('NETWORK_FORBIDDEN'))
        cls.net.start()
    @classmethod
    def tearDownClass(cls):cls.net.stop()
    def test_preregistered_sha_and_all_pins_unchanged(self):
        cfg,pins=m.frozen_dependencies();self.assertEqual(cfg['expected_total'],222);self.assertGreater(len(pins),10)
    def test_all_frozen_scorers_import_offline(self):
        old,new,normalize=m.frozen_scorers();self.assertTrue(all(callable(f) for f in (old,new,normalize)))
    def test_primary_evqsr_does_not_absorb_unknown(self):
        self.assertIsNone(m.exact_conjunction([False,None,True,False,None]))
        self.assertIs(m.conjunction([False,None,True,False,None]),False)
    def test_evqsr_all_known(self):
        self.assertIs(m.exact_conjunction([True]*5),True);self.assertIs(m.exact_conjunction([True,False]),False)
    def test_blocker_not_runtime_exception(self):self.assertIs(m.runtime_error(row()),False)
    def test_graph_error_runtime(self):self.assertIs(m.runtime_error(dict(row(),status='GRAPH_ERROR',error_type='ValueError')),True)
    def test_sql_failure_runtime(self):
        r=row();r['execution_observation']['events']=[{'kind':'sql_failed'}];self.assertIs(m.runtime_error(r),True)
    def test_incomplete_observer_unknown(self):
        r=row();r['execution_observation']['observation_complete']=False;self.assertIsNone(m.runtime_error(r))
    def test_evidence_not_claim_support(self):
        r=row();s={'checks':{'source_binding':True},'all_applicable_checks_pass':True,'execution_correctness_gap_applicable':False}
        metrics,binding,components=m.classify(r,s,{'output_available':True,'schema_errors':[]},contract(),'legacy18',{})
        self.assertFalse(metrics['evidence_binding_error']);self.assertIsNone(metrics['claim_support_error_AI']);self.assertIsNone(components['evidence_correct'])
    def test_explicit_null_oracle_preserves_observed_source_failure(self):
        c=dict(contract(),spatial_gold=None);before=copy.deepcopy(c)
        score={'checks':{'source_binding':False,'coverage_disclosed':None,'Wreck_source':True}}
        self.assertEqual(m.evidence_checks(score,c,'legacy18'),{'source_binding':False,'coverage_disclosed':None})
        self.assertEqual(c,before)
    def test_null_oracle_does_not_create_empty_result_correctness(self):
        c=dict(contract(),spatial_gold=None)
        score={'checks':{},'execution_correctness_gap_applicable':False}
        metrics,_,components=m.classify(row(),score,{'output_available':True},c,'legacy18',{})
        self.assertIsNone(components['spatial_correct'])
        self.assertIsNone(metrics['spatial_oracle_error'])
    def test_malformed_oracle_not_silently_treated_as_null(self):
        with self.assertRaises(TypeError):m.evidence_checks({'checks':{}},dict(contract(),spatial_gold=42),'legacy18')
    def test_machine_wrong_feature_not_semantic_ai(self):
        metrics,_,_=m.classify(row(),{'checks':{'required_feature_codes':False},'all_applicable_checks_pass':False},{'output_available':True},contract(),'legacy18',{})
        self.assertTrue(metrics['machine_contract_failure']);self.assertIsNone(metrics['semantic_error_AI'])
    def test_missing_output_schema_unknown(self):
        metrics,_,_=m.classify(row(),{}, {'output_available':False},contract(),'legacy18',{})
        self.assertIsNone(metrics['schema_structure_error'])
    def test_malformed_output_schema_true(self):
        metrics,_,_=m.classify(row(),{}, {'output_available':True,'schema_errors':['bad']},contract(),'legacy18',{})
        self.assertTrue(metrics['schema_structure_error'])
    def test_wrapper_exact_frozen_dispatch(self):
        raw=row();original=copy.deepcopy(raw);old=Mock(return_value={'same':1});new=Mock(return_value={'same':2});norm=Mock(return_value={})
        self.assertEqual(m.graph_score(raw,contract(),'legacy18','line','source',(old,new,norm))[0],{'same':1})
        wrapper=old.call_args.args[0];self.assertEqual(wrapper['method'],'P1');self.assertEqual(wrapper['raw_artifact_sha256'],'line')
        self.assertEqual(raw,original);self.assertNotIn('emitted_answer',wrapper);new.assert_not_called()
        m.graph_score(raw,contract(),'new19','line','source',(old,new,norm));self.assertEqual(new.call_args.args[2],'source')
    def test_frozen_legacy_actual_structure_scoring(self):
        raw=row();raw['final_state']['final_dict']['structured_result']=[]
        score,norm=m.graph_score(raw,contract(),'legacy18','abc','source')
        self.assertEqual(score['scoring_status'],'MALFORMED_EMITTED_STRUCTURE');self.assertTrue(norm['schema_errors'])
    def test_selected_lookup_is_not_spatial_success(self):
        s={'execution_correctness_gap_applicable':False,'execution_succeeded':False,
           'selected_attribute':{'applicable':True,'correct':True,'checks':{'FC_source_hash':True}},'spatial':{'applicable':False}}
        metrics,binding,components=m.classify(row(),s,{'output_available':True},contract(),'new19',{'semantic_correct':True,'plan_valid':True,'evidence_correct':True})
        self.assertIsNone(metrics['EVQSR_primary']);self.assertIsNone(metrics['spatial_oracle_error']);self.assertIsNone(components['execution_success'])
    def test_missing_rows_preserved(self):
        r=m.prepare_observation(None,contract(),'legacy18','full_p1',None,None,None,None)
        self.assertEqual(r['availability'],'MISSING_OBSERVATION');self.assertTrue(all(v is None for v in r['metrics'].values()))
        stat=m.metric([False,r['metrics']['runtime_exception_error']]);self.assertEqual(stat['denominator'],2);self.assertIsNone(stat['value'])
    def test_full_and_not_reached_distinct(self):
        self.assertTrue(m.receipt_audit(receipt(),'full_p1','C')['valid'])
        result=m.receipt_audit(receipt('without_bounded_kg'),'without_bounded_kg','C')
        self.assertTrue(result['valid']);self.assertEqual(result['identifiability'],'NOT_REACHED');self.assertTrue(result['limited_removal'])
    def test_reached_intervention(self):self.assertTrue(m.receipt_audit(receipt('without_bounded_kg',True),'without_bounded_kg','C')['valid'])
    def test_leak_event_not_hidden_by_summary(self):
        r=receipt('without_bounded_kg',True);target=next(x for x in r['module_receipts'] if x['component']=='bounded_kg')
        r['events'].append({'case_id':'C','task_id':'T','hook':target['hook'],'action':'ORIGINAL_BODY_ENTERED'})
        result=m.receipt_audit(r,'without_bounded_kg','C');self.assertFalse(result['valid']);self.assertIn('DISABLED_ORIGINAL_BODY_LEAK',result['errors'])
    def test_wrong_event_case_fails(self):
        r=receipt('without_bounded_kg',True);r['events'][0]['case_id']='other';self.assertFalse(m.receipt_audit(r,'without_bounded_kg','C')['valid'])
    def test_ai_label_strict_raw_binding(self):
        label={'cohort':'legacy18','configuration_id':'full_p1','case_id':'C','raw_line_sha256':'good','authority':'AI_REVIEW_ONLY',
               'semantic_correct':True,'plan_valid':None,'evidence_correct':False,'witnesses':['answer'],'reason':'check answer'}
        self.assertTrue(m.validate_label(label,'answer','good',('legacy18','full_p1','C'))['semantic_correct'])
        for bad in [dict(label,raw_line_sha256='bad'),dict(label,authority='HUMAN'),dict(label,witnesses=['invented'])]:
            with self.assertRaises(ValueError):m.validate_label(bad,'answer','good',('legacy18','full_p1','C'))
    def test_single_cluster_ci_null_but_point_known(self):
        r=m.paired_difference([metric_row()],[metric_row(value=True)],'spatial_oracle_error',samples=30)
        self.assertEqual(r['point_difference'],1);self.assertIsNone(r['ci95'])
    def test_cluster_resampling_deterministic(self):
        a=[metric_row('A','G1',False),metric_row('B','G1',False),metric_row('C','G2',True)]
        b=[metric_row('A','G1',True),metric_row('B','G1',True),metric_row('C','G2',False)]
        x=m.paired_difference(a,b,'runtime_exception_error',samples=1000)
        self.assertEqual(x,m.paired_difference(a,b,'runtime_exception_error',samples=1000));self.assertAlmostEqual(x['point_difference'],1/3)
    def test_missing_ci_not_complete_case_only(self):
        a=[metric_row('A','G1',False),metric_row('B','G2',False)];b=[metric_row('A','G1',True),metric_row('B','G2',None)]
        r=m.paired_difference(a,b,'runtime_exception_error',samples=10);self.assertIsNone(r['point_difference']);self.assertIsNone(r['ci95']);self.assertEqual(r['pairs'],2)
    def test_cross_cohort_and_changed_input_rejected(self):
        for bad in [metric_row(cohort='new19'),dict(metric_row(),input_sha256='changed')]:
            with self.assertRaises(ValueError):m.paired_difference([metric_row()],[bad],'runtime_exception_error')
    def test_scorer_exception_preserves_unknown_and_error(self):
        r=row();r['ablation_receipt']=receipt();old=Mock(side_effect=KeyError('missing'));norm=Mock(return_value={})
        out=m.prepare_observation(r,contract(),'legacy18','full_p1','source','line','raw',case(),scorers=(old,Mock(),norm))
        self.assertEqual(out['errors'][0]['type'],'FROZEN_SCORER_OR_PROJECTION_EXCEPTION');self.assertIsNone(out['metrics']['machine_contract_failure']);self.assertFalse(out['metrics']['runtime_exception_error'])
    def test_changed_raw_context_rejected(self):
        r=row();r['source_case']['spatial_context']={'injected':'GOLD'}
        with self.assertRaises(ValueError):m.prepare_observation(r,contract(),'legacy18','full_p1',None,'line','raw',case())
    def test_holdout_path_rejected_without_read(self):
        with self.assertRaises(ValueError):m.safe_path(m.ROOT/'research/holdout/not_accessed.json')
    def test_six_profile_offline_integration_and_source_drift_gate(self):
        with tempfile.TemporaryDirectory(dir=HERE,prefix='offline_fixture_') as temp:
            base=Path(temp);master=base/'master';profiles=master/'legacy18/profiles';profiles.mkdir(parents=True)
            contracts=[contract('C0'),contract('C1')];inputs=[case('C0'),case('C1')]
            def dump(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v),encoding='utf-8')
            def dumpl(p,rs):p.write_text(''.join(json.dumps(x)+'\n' for x in rs),encoding='utf-8')
            common=profiles/'common_inputs.jsonl';dumpl(common,inputs)
            snap=base/'snapshot.json';dump(snap,{'test':'no database'})
            pinned=base/'scoped_source.txt';pinned.write_text('unchanged offline fixture',encoding='utf-8')
            bp={'model_digests':{'qwen2.5:1.5b':'a'*64},'coverage':{'s101':{'source_sha256':'b'*64}}}
            dump(profiles/'model_profile.json',bp)
            frozen={'benchmark_sha256':m.sha(common),'snapshot_sha256':m.sha(snap),'gold_sha256':'c'*64,
                    'model_digest':'a'*64,'budget_sha256':m.sha(profiles/'model_profile.json'),'evaluation_contract_sha256':'d'*64}
            root=master/'ablation_legacy18';root.mkdir();manifest={'case_ids':['C0','C1'],'observations_expected':12,
              'status':'COLLECTED_PENDING_PAIRED_EVALUATION','profiles':{},'completed_profiles':[],
              'snapshot':str(snap),'frozen':frozen,'base_profile_sha256':m.sha(profiles/'model_profile.json'),'reuse_previous_observations':False}
            for name in m.PROFILES:
                config={'configuration_id':name,'modules':{component:component!=m.DISABLED[name] for component in set(m.DISABLED.values())-{None}},**frozen}
                profile=dict(bp,ablation=config);path=root/(name+'.json');dump(path,profile)
                manifest['profiles'][name]={'path':str(path),'sha256':m.sha(path)}
                folder=root/name;folder.mkdir();raw=[]
                for cid in ['C0','C1']:
                    r=row(cid,name);rec=receipt(name);rec['case_id']=cid;r['ablation_receipt']=rec;raw.append(r)
                dumpl(folder/'production_rows.jsonl',raw)
                gm={'worker_status':'EXECUTION_OBSERVED','source_unchanged_after':True,'profile_sha256':m.sha(path),
                    'benchmark_sha256':m.sha(common),'snapshot_manifest_sha256':m.sha(snap),'model_profile':profile,
                    'source_hashes':{pinned.relative_to(m.ROOT).as_posix():m.sha(pinned)}}
                dump(folder/'model_graph_manifest.json',gm)
                manifest['completed_profiles'].append({'configuration_id':name,'observations':2,
                  'raw_sha256':m.sha(folder/'production_rows.jsonl'),'graph_manifest_sha256':m.sha(folder/'model_graph_manifest.json')})
            dump(root/'manifest.json',manifest)
            cfg=m.read(HERE/'classification_contract.json');cfg['cohorts']={'legacy18':2}
            original=m.readl
            def fixture_readl(path):return contracts if Path(path)==m.ROOT/m.OLD else original(path)
            with patch.object(m,'frozen_dependencies',side_effect=lambda:(cfg,{})),patch.object(m,'readl',side_effect=fixture_readl):
                summary=m.run(master,base/'report',cohorts=('legacy18',))
                self.assertTrue(summary['completion_gate']);self.assertEqual(summary['raw_observed'],12)
                self.assertEqual(summary['cohorts']['legacy18']['profiles']['full_p1']['metrics']['runtime_exception_error']['value'],0)
                self.assertEqual(summary['cohorts']['legacy18']['profiles']['without_ontology_enrichment']['intervention_identifiability'],{'NOT_REACHED':2})
                pinned.write_text('changed source',encoding='utf-8')
                rejected=m.run(master,base/'report_drift',cohorts=('legacy18',))
                self.assertFalse(rejected['completion_gate'])
                self.assertTrue(any(e.startswith('CURRENT_SOURCE_HASH') for e in rejected['input_audits']['legacy18']['profiles']['full_p1']['errors']))

if __name__=='__main__':unittest.main(verbosity=2)
