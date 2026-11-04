"""Offline contract guard tests; no serving imports or execution backends."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import socket
import sys
import tempfile
import pytest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import validate_contract as check
import make_review_forms as forms

@pytest.fixture(autouse=True)
def no_network(monkeypatch):
 monkeypatch.setattr(socket.socket,'connect',lambda *a,**k:pytest.fail('network is prohibited'))

@pytest.fixture
def candidate(tmp_path):
 source=tmp_path/'source.txt';source.write_text('Source-backed operational fact.',encoding='utf8')
 atom={'field':'feature','value':'Wreck','source_path':'source.txt','source_sha256':check.digest(source),'locator':'line:1','derivation':'Direct source content inspection; no model answer used.','verification_status':'SOURCE_CONTENT_VERIFIED'}
 case={'case_id':'NX0001','query':'신규 검수 대상 질의','status':'AI_PRE_REVIEW','human_review_status':'HUMAN_PENDING','error_stages':['SEMANTIC_MAPPING','PLAN_CONSTRUCTION'],'primary_ground_truth':None,'input_validity':None,'query_validity':None,'plan_validity':None,'implementation_support':None,'validation_subject':'query'}
 case.update({s:{'status':'NOT_ANNOTATED','atoms':[],'open_questions':['전문가 검수 및 Oracle 필요']} for s in check.SECTIONS})
 case['semantic_gold']={'status':'AI_PRE_REVIEW','atoms':[atom]}
 package={'schema_version':'operational-contract-expansion/v1','status':'AI_PRE_REVIEW','human_review_status':'HUMAN_PENDING','cases':[case]}
 return package,tmp_path

def test_candidate_accepts_unknowns_without_invented_answers(candidate):
 package,root=candidate
 assert check.validate_contract(package,True,root=root)==[]
 assert check.validate_contract(package,True,True,root=root)
 assert package['cases'][0]['spatial_gold']['atoms']==[]

@pytest.mark.parametrize('key',['source_path','source_sha256','locator','derivation','verification_status'])
def test_atom_requires_each_evidence_key(candidate,key):
 p,root=candidate;del p['cases'][0]['semantic_gold']['atoms'][0][key]
 assert check.validate_contract(p,root=root)

def test_wrong_hash_not_promoted(candidate):
 p,root=candidate;p['cases'][0]['semantic_gold']['atoms'][0]['source_sha256']='0'*64
 assert any('SHA mismatch' in e for e in check.validate_contract(p,True,root=root))

@pytest.mark.parametrize('path',['research/example.txt','outputs/untouched_holdout/source.txt','../outside.txt'])
def test_research_holdout_and_outside_paths_rejected_before_read(candidate,path):
 p,root=candidate;p['cases'][0]['semantic_gold']['atoms'][0]['source_path']=path
 assert check.validate_contract(p,True,root=root)

def test_serving_answer_cannot_become_gold(candidate):
 p,root=candidate;p['cases'][0]['semantic_gold']['atoms'][0]['source_path']='outputs/run/raw/CASE/final.json'
 assert any('GOLD authority' in e for e in check.validate_contract(p,root=root))

def test_derivation_requires_script_pin_but_never_executes(candidate):
 p,root=candidate;p['cases'][0]['semantic_gold']['atoms'][0]['derivation']={'method':'INDEPENDENT_SQL_GIS','description':'independent read-only query'}
 assert any('code_path/code_sha256' in e for e in check.validate_contract(p,root=root))

def test_new_ids_cannot_reuse_old_126(candidate):
 p,root=candidate;p['cases'][0]['case_id']='OP0124'
 assert any('126' in e for e in check.validate_contract(p,root=root))

def test_error_stages_are_multi_valued_but_fixed(candidate):
 p,root=candidate
 assert not check.validate_contract(p,root=root)
 p['cases'][0]['error_stages'].append('ALL_ERRORS')
 assert check.validate_contract(p,root=root)

def test_exact_id_lookup_is_not_spatial_esr(candidate):
 p,root=candidate;c=p['cases'][0];a=deepcopy(c['semantic_gold']['atoms'][0]);a.update(field='execution_scope',value='EXACT_ID_ATTRIBUTE_LOOKUP')
 b={**a,'field':'spatial_predicate_execution','value':True}
 c['measurement_eligibility']={'status':'AI_PRE_REVIEW','atoms':[a,b]}
 assert any('exact ID' in e for e in check.validate_contract(p,root=root))
 b['value']=False
 assert not check.validate_contract(p,root=root)

@pytest.mark.parametrize('role',['A','B','CONSENSUS'])
@pytest.mark.parametrize('kind',['CONTRACT_REVIEW','ANSWER_GRADING'])
def test_blank_review_is_pending_and_not_approval(role,kind):
 r=forms.build(kind,role)
 assert not check.validate_review(r)
 assert r['status']=='HUMAN_PENDING' and r['reviewer_name'] is None
 assert r['human_review_completed'] is False
 assert r['rows'][0]['status']==('UNRESOLVED' if role=='CONSENSUS' else 'HUMAN_PENDING')
 if kind=='ANSWER_GRADING':assert all(v is None for v in r['rows'][0]['answer_dimensions'].values())

def test_boolean_completion_alone_cannot_claim_human_review():
 r=forms.build('CONTRACT_REVIEW','A');r['human_review_completed']=True
 assert check.validate_review(r)

def test_completed_answer_requires_raw_and_approved_contract():
 r=forms.build('ANSWER_GRADING','A');row=r['rows'][0]
 row.update(status='HUMAN_COMPLETED',case_id='NX0001',rationale='Human annotation record')
 row['answer_dimensions']={k:'PASS' for k in forms.DIMENSIONS}
 e=check.validate_review(r)
 assert any('raw_output_sha256' in x for x in e)
 assert any('approved_contract_sha256' in x for x in e)

def test_contract_and_answer_judgments_are_not_interchangeable():
 r=forms.build('CONTRACT_REVIEW','B');r['review_kind']='ANSWER_GRADING'
 assert any('answer_dimensions missing' in x for x in check.validate_review(r))

def test_malformed_payload_fails_as_report_not_exception():
 assert check.validate_contract({'cases':[{'case_id':[]} ]})
 assert check.validate_review({'rows':[None]})

def test_generated_candidate_forms_contain_no_judgments():
 for path in (HERE/'candidate_20_forms').glob('*.json'):
  r=check.read(path)
  assert not check.validate_review(r)
  assert len(r['rows'])==20
  assert all(x['status'] in ('HUMAN_PENDING','UNRESOLVED') for x in r['rows'])

@pytest.mark.parametrize('missing',[False,True])
def test_cli_freeze_forces_source_validation_even_claimed_human_approved(candidate,capsys,missing):
 p,_=candidate;p.update(status='HUMAN_APPROVED',human_review_status='HUMAN_APPROVED')
 c=p['cases'][0];c.update(status='HUMAN_APPROVED',human_review_status='HUMAN_APPROVED')
 atom=deepcopy(c['semantic_gold']['atoms'][0])
 atom.update(source_path=str(HERE/('nonexistent_source_for_cli_test.txt' if missing else 'README_KR.md')),
             source_sha256='0'*64,verification_status='HUMAN_VERIFIED')
 for section in check.SECTIONS:c[section]={'status':'HUMAN_APPROVED','atoms':[deepcopy(atom)]}
 with tempfile.NamedTemporaryFile(mode='w',encoding='utf8',suffix='.json',prefix='temporary_guard_test_',dir=HERE,delete=False) as stream:
  json.dump(p,stream,ensure_ascii=False);path=Path(stream.name)
 try:
  # Deliberately omit --verify-sources: --require-freeze must enable it itself.
  assert check.main([str(path),'--require-freeze'])==1
  result=json.loads(capsys.readouterr().out)
  assert any(('source file missing' if missing else 'source SHA mismatch') in e for e in result['errors'])
 finally:path.unlink()
