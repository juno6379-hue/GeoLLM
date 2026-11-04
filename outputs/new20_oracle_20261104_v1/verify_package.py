"""Read-only review-bundle checks; never run serving code or inspect research data."""
from pathlib import Path
import hashlib, json, sys

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tests/operational/contract_expansion_20261104'))
from validate_contract import validate_contract, validate_review, resolve_source, SECTIONS

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def main():
 errors=[]
 preserved=read(OUT/'input_preservation.json')
 for row in preserved['inputs']:
  if sha(resolve_source(row['path']))!=row['sha256']: errors.append('original input changed: '+row['path'])
 old=read(OUT/'input_preservation/case_proposals.json')
 package=read(OUT/'review/candidate_contract.json')
 expected={c['case_id']:c for c in old['cases']}
 got={c['case_id']:c for c in package['cases']}
 if len(package['cases'])!=20 or set(got)!=set(expected): errors.append('20-case coverage mismatch')
 errors.extend(validate_contract(package,verify_sources=True))
 for ident,c in got.items():
  if c['query']!=expected[ident]['query'] or c['request']!=expected[ident]['request']:
   errors.append(ident+': proposal query/request changed')
  if c['human_review_status']!='HUMAN_PENDING' or c.get('ready_for_final_scoring') is not False:
   errors.append(ident+': unapproved case promoted')
  if any(a['verification_status']=='HUMAN_VERIFIED' for s in SECTIONS for a in c[s]['atoms']):
   errors.append(ident+': unsupported human verification')
  if not c.get('technical_review') or not c['technical_review'].get('reasons'):
   errors.append(ident+': missing case eligibility rationale')
 forms=[]
 for p in sorted((OUT/'review/forms').glob('*.json')):
  r=read(p);forms.append(p.name)
  errors.extend(validate_review(r,verify_sources=True))
  if r['candidate_contract_sha256']!=sha(OUT/'review/candidate_contract.json'):
   errors.append(p.name+': contract hash mismatch')
  if {x['case_id'] for x in r['rows']}!=set(expected) or len(r['rows'])!=20:
   errors.append(p.name+': form coverage mismatch')
  if r['human_review_completed'] or r['signed_at'] is not None:
   errors.append(p.name+': invented human completion')
  for row in r['rows']:
   dims=row.get('contract_sections',row.get('answer_dimensions',{}))
   if any(v is not None for v in dims.values()): errors.append(p.name+': human judgments prefilled')
 if len(forms)!=6: errors.append('six separate forms required')
 result={'valid':not errors,'case_count':len(got),'original_requests_unchanged':not any('changed' in e for e in errors),
  'forms':forms,'errors':errors,'human_review_completed':False,'research_or_holdout_accessed':False,
  'verification_scope':'PACKAGE_COMPLETENESS_HASH_AND_REVIEW_SEPARATION_NOT_MODEL_ACCURACY',
  'contract_sha256':sha(OUT/'review/candidate_contract.json')}
 (OUT/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print(json.dumps(result,ensure_ascii=False,indent=2))
 return bool(errors)
if __name__=='__main__':sys.exit(main())
