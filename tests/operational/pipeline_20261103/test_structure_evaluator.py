import unittest,tempfile,json
from pathlib import Path
from evaluate_structure import audit
class Checks(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.folder=Path(self.tmp.name)
  self.case={'case_id':'MOCK','query':'Obstruction 3km','condition':'hazard_radius','checks':['execution_authority_consistent','explicit_radius_preserved','explicit_target_preserved','nonexecution_not_zero','success_requires_observed_execution','no_execution_without_reference'],'query_constraints':{'explicit_distance_m':[3000],'explicit_feature_terms':['Obstruction']},'object_gold':None}
 def tearDown(self):self.tmp.cleanup()
 def runfinal(self,f):
  (self.folder/'final.json').write_text(json.dumps(f),encoding='utf8');return audit(self.case,self.folder)
 def final(self,flags):return {'status':'COMPLETED','structured_result':{'analysis_type':'feature_search_by_radius'},'orchestrator_v2':{'query_execution_context':{'provenance':{'spatial_execution':{'scope':'SPATIAL_EXECUTION_ONLY',**flags}}}}}
 def test_missing_flags_unknown(self):
  x=self.runfinal(self.final({}));self.assertIsNone(x['execution_observation']['sql_executed']);self.assertEqual(x['checks']['success_requires_observed_execution']['status'],'UNKNOWN')
 def test_false_string_not_bool(self):
  x=self.runfinal(self.final({'sql_executed':'false'}));self.assertIsNone(x['execution_observation']['sql_executed']);self.assertEqual(x['checks']['execution_authority_consistent']['status'],'FAIL')
 def test_no_execution_zero_is_failure(self):
  f=self.final({k:False for k in ['execution_attempted','execution_started','tool_called','sql_executed']});f['status']='BLOCKED';f['structured_result']['count']=0
  x=self.runfinal(f);self.assertEqual(x['checks']['nonexecution_not_zero']['status'],'FAIL');self.assertEqual(x['semantic_correctness'],'UNKNOWN')
 def test_completed_with_false_execution_is_failure(self):
  x=self.runfinal(self.final({k:False for k in ['execution_attempted','execution_started','tool_called','sql_executed']}));self.assertEqual(x['checks']['success_requires_observed_execution']['status'],'FAIL')
 def test_radius_and_expansion_fail(self):
  f=self.final({});f['structured_result'].update(distance_m=5000,target_features=['Obstruction','Wreck']);x=self.runfinal(f)
  self.assertEqual(x['checks']['explicit_radius_preserved']['status'],'FAIL');self.assertEqual(x['checks']['explicit_target_preserved']['status'],'FAIL')
 def test_success_still_not_object_accuracy(self):
  x=self.runfinal(self.final({'sql_executed':True}));self.assertEqual(x['checks']['success_requires_observed_execution']['status'],'PASS');self.assertEqual(x['object_correctness'],'UNKNOWN')
 def test_missing_case_retains_denominator(self):self.assertFalse(audit(self.case,self.folder)['response_observed'])
 def test_total_count_not_page_count(self):
  f=self.final({'sql_executed':True});f['structured_result'].update(total_count=100,returned_count=2,features=[{},{}]);x=self.runfinal(f)
  self.assertEqual(x['checks']['answer_map_evidence_consistency']['status'],'PASS')
 def test_structured_native_execution_receipt(self):
  f=self.final({});f['structured_result']['search_execution']={'authority':'ExecutionValidator',**{k:True for k in ['execution_attempted','execution_started','tool_called','sql_executed']}}
  x=self.runfinal(f);self.assertEqual(x['checks']['success_requires_observed_execution']['status'],'PASS');self.assertEqual(x['object_correctness'],'UNKNOWN')
 def test_structured_metadata_scope_ignored(self):
  f=self.final({});f['structured_result']['search_execution']={'scope':'metadata',**{k:True for k in ['execution_attempted','execution_started','tool_called','sql_executed']}}
  x=self.runfinal(f);self.assertIsNone(x['execution_observation']['sql_executed'])
 def test_structured_string_false_rejected(self):
  f=self.final({});f['structured_result']['search_execution']={k:'false' for k in ['execution_attempted','execution_started','tool_called','sql_executed']}
  x=self.runfinal(f);self.assertIsNone(x['execution_observation']['sql_executed']);self.assertEqual(x['checks']['execution_authority_consistent']['status'],'FAIL')
 def test_structured_unknown_operation_ignored(self):
  f=self.final({});f['structured_result'].update(analysis_type='document_retrieval',search_execution={k:True for k in ['execution_attempted','execution_started','tool_called','sql_executed']})
  x=self.runfinal(f);self.assertIsNone(x['execution_observation']['sql_executed'])
if __name__=='__main__':unittest.main()
