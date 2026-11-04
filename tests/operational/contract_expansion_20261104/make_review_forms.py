"""Create unfilled A/B/consensus forms without approving any contract or answer."""
import argparse,json
from pathlib import Path
from validate_contract import digest,read,SECTIONS,validate_contract,validate_review,resolve_source

DIMENSIONS=('semantic_correctness','required_tasks_complete','evidence_support','no_unsupported_claims')
def blank_row(case_id,kind,role):
 row={'case_id':case_id,'status':'UNRESOLVED' if role=='CONSENSUS' else 'HUMAN_PENDING','error_stages':[],
      'rationale':None,'source_witnesses':[]}
 if kind=='CONTRACT_REVIEW':
  row.update(contract_sections={k:None for k in SECTIONS},input_validity_judgment=None,
             implementation_support_judgment=None,oracle_feasibility=None,normal_control_adequacy=None)
 else:
  row.update(answer_dimensions={k:None for k in DIMENSIONS},run_id=None,method=None,raw_output_path=None,
             raw_output_sha256=None,approved_contract_sha256=None,execution_scope=None,
             stage_measurement_eligibility=None)
 if role=='CONSENSUS':row.update(consensus_decision='UNRESOLVED',disagreements=[],resolution_notes=None)
 return row

def build(kind,role,cases=None,contract_path=None):
 result={'schema_version':'operational-review/v1','review_kind':kind,'reviewer_role':role,'status':'HUMAN_PENDING',
         'reviewer_name':None,'reviewer_expertise':None,'signed_at':None,
         'independence':{'first_pass_independent':None,'other_reviewer_labels_visible':None,
                         'ai_assistance_used':None,'first_pass_completed_at':None},
         'candidate_contract_path':str(contract_path).replace('\\','/') if contract_path else None,
         'candidate_contract_sha256':digest(contract_path) if contract_path else None,
         'approved_contract_sha256':None,'human_review_completed':False,
         'rows':[blank_row(case_id,kind,role) for case_id in (cases or [None])]}
 if role=='CONSENSUS':result.update(review_A_path=None,review_A_sha256=None,review_B_path=None,review_B_sha256=None,
                                   agreement_recorded_at=None)
 return result

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--cases',type=Path);ap.add_argument('--output',required=True,type=Path)
 args=ap.parse_args();cases=None
 if args.cases:
  args.cases=resolve_source(args.cases);data=read(args.cases);errors=validate_contract(data)
  if errors:raise ValueError('\n'.join(errors))
  cases=[x['case_id'] for x in data['cases']]
 args.output.mkdir(parents=True,exist_ok=True)
 for kind in ('CONTRACT_REVIEW','ANSWER_GRADING'):
  for role in ('A','B','CONSENSUS'):
   path=args.output/f'{kind}_{role}_HUMAN_PENDING.json'
   if path.exists():raise FileExistsError(f'refusing to overwrite a review: {path}')
   result=build(kind,role,cases,args.cases);errors=validate_review(result)
   if errors:raise ValueError('\n'.join(errors))
   path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print(json.dumps({'generated_forms':6,'review_rows_per_form':len(cases) if cases else 1,
                   'human_review_completed':False,'judgments_filled':False},ensure_ascii=False))
if __name__=='__main__':main()
