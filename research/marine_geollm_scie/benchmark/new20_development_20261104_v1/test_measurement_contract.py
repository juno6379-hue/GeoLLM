"""Offline contract/source checks only: no model, production or database execution."""
import hashlib
import json
import sys
import unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(ROOT))
from research.marine_geollm_scie.evaluation.grounding_annotation_validation import validate_annotation_package
from research.marine_geollm_scie.evaluation.grounding_atoms_v1 import score_atoms

def rows(p):return [json.loads(s) for s in p.read_text(encoding='utf-8').splitlines() if s.strip()]
def read(p):return json.loads(p.read_text(encoding='utf-8'))

class Contracts(unittest.TestCase):
    def test_new19_all_annotation_sources(self):
        result=validate_annotation_package(ROOT,rows(HERE/'queries.jsonl'),package=HERE.relative_to(ROOT),expected_case_count=19)
        self.assertEqual(result['errors'],[]);self.assertTrue(result['annotation_complete'])
        self.assertEqual(result['atom_count'],132)
    def test_appendix_all_annotation_sources(self):
        folder=HERE/'appendix_rq1_16'
        result=validate_annotation_package(ROOT,rows(folder/'queries.jsonl'),package=folder.relative_to(ROOT),expected_case_count=16)
        self.assertEqual(result['errors'],[]);self.assertEqual(result['atom_count'],64)
    def test_original_queries_requests_preserved(self):
        original={c['case_id']:c for c in read(ROOT/'outputs/new20_oracle_20261104_v1/review/candidate_contract.json')['cases']}
        for row in rows(HERE/'queries.jsonl')+rows(HERE/'faults.jsonl'):
            self.assertEqual(row['query'],original[row['case_id']]['query'])
            self.assertEqual(row['request'],original[row['case_id']]['request'])
    def test_fault_not_an_ordinary_query(self):
        self.assertNotIn('P09B',{r['case_id'] for r in rows(HERE/'queries.jsonl')})
        self.assertEqual(rows(HERE/'faults.jsonl')[0]['target_fault_code'],'REQUEST_TARGET_MISMATCH')
    def test_eligibility_not_implementation_support(self):
        cs={r['case_id']:r for r in rows(HERE/'measurement_contracts.jsonl')}
        self.assertTrue(cs['P04B']['measurement_eligibility']['rq3']['eligible'])
        for cid in ['P01B','P03A','P03B']:self.assertIsNone(cs[cid]['measurement_eligibility']['rq3']['eligible'])
        for cid in ['P05A','P05B','P06A','P06B','P08A','P08B']:
            self.assertFalse(cs[cid]['measurement_eligibility']['rq3']['eligible'])
            self.assertEqual(cs[cid]['request']['spatial_context'],None)
    def test_unknown_attribute_literal_not_repaired(self):
        row=next(r for r in rows(HERE/'gold_atoms.jsonl') if r['case_id']=='P07B')
        a=next(a for a in row['atoms'] if a['kind']=='attribute_binding')
        self.assertEqual(a['accepted_values'][0]['attribute'],'inventedDepthAttribute')
        pred=[{'prediction_id':'x','kind':'attribute_binding','task_id':a['task_id'],'value':{'owner':'Wreck','attribute':'valueOfSounding'}}]
        score=score_atoms([a],pred);self.assertEqual((score['tp'],score['fp'],score['fn']),(0,1,1))
    def test_missing_prediction_not_empty_prediction(self):
        atoms=rows(HERE/'gold_atoms.jsonl')[0]['atoms']
        self.assertEqual(score_atoms(atoms,None)['status'],'NOT_MEASURED')
        self.assertEqual(score_atoms(atoms,[])['f1'],0)
    def test_appendix4x4_equivalence_and_registry(self):
        folder=HERE/'appendix_rq1_16';q=rows(folder/'queries.jsonl');g=rows(folder/'gold_atoms.jsonl')
        groups={r['equivalence_group'] for r in q};self.assertEqual(len(groups),4)
        for group in groups:
            members=[r for r in g if r['equivalence_group']==group];self.assertEqual(len(members),4)
            values=[[(a['kind'],a['accepted_values']) for a in r['atoms']] for r in members]
            self.assertTrue(all(v==values[0] for v in values))
        for check in read(folder/'source_contracts.json')['alias_checks']:
            self.assertFalse(check['exact_registry_key_present']);self.assertFalse(check['whole_file_literal_present'])
    def test_generation_only_manifest(self):
        for folder in [HERE/'inputs',HERE/'appendix_rq1_16/inputs']:
            m=read(folder/'manifest.json');self.assertFalse(m['contains_gold_answers'])
            self.assertEqual(m['schema_version'],'new20_development_measurement/v1')
            self.assertEqual(set(x['path'] for x in m['files']),{'queries.jsonl','comparison_protocol.json'})
            for item in m['files']:self.assertEqual(hashlib.sha256((folder/item['path']).read_bytes()).hexdigest(),item['sha256'])
            for row in rows(folder/'queries.jsonl'):
                self.assertFalse(any(k in row for k in ['gold_atoms','spatial_gold','expected_behavior','answer','primary_ground_truth']))
    def test_no_human_approval_or_observed_predictions(self):
        for row in rows(HERE/'prediction_review_template.jsonl'):
            self.assertFalse(row['human_approval'])
            for m in row['methods'].values():self.assertIsNone(m['prediction_atoms'])

if __name__=='__main__':unittest.main(verbosity=2)
