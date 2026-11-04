"""Offline checks of filled AI opinions, preserved originals and human separation."""
from pathlib import Path
from functools import lru_cache
import json,hashlib,sys
from build_consensus_proposal import FIELDS,domain,verdict,reason,witnesses
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
@lru_cache(None)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def safe_path(s):
 p=(ROOT/s).resolve()
 assert p.is_relative_to(ROOT) and not any('holdout' in x.lower() or x.lower()=='research' for x in p.relative_to(ROOT).parts)
 return p
def main():
 checks=[];errors=[]
 def check(ok,msg):
  checks.append(msg)
  if not ok:errors.append(msg)
 contract_path=OUT.parent/'candidate_contract.json';contract=read(contract_path)
 expected={r['case_id']:r for r in contract['cases']}
 count=0;refs=0
 for role in ('A','B'):
  p=OUT/f'{role}_AI사전검토.json';d=read(p)
  check(d['candidate_contract_sha256']==digest(contract_path),role+' contract hash')
  check(len(d['cases'])==20 and {c['case_id'] for c in d['cases']}==set(expected),role+' case coverage')
  check(d['human_review_status']=='HUMAN_PENDING',role+' human pending')
  for key in ('actual_human_decision','signature','date'):check(d.get(key) is None,role+' null '+key)
  for r in d['cases']:
   ident=r['case_id'];check(r['query']==expected[ident]['query'] and r['request']==expected[ident]['request'],role+ident+' original input')
   for key in ('actual_human_decision','signature','date'):check(r.get(key) is None,role+ident+' null '+key)
   for field in FIELDS:
    part=domain(r,field);count+=1
    check(verdict(part) in ('PASS','CONDITIONAL','HOLD','NOT_APPLICABLE') and bool(reason(part)),role+ident+field+' populated')
    check(bool(witnesses(part)),role+ident+field+' sources')
    for w in witnesses(part):
     refs+=1;p=safe_path(w.get('source_path',w.get('path')))
     check(p.is_file() and digest(p)==w.get('source_sha256',w.get('sha256')),role+ident+field+' source '+str(p))
 consensus=read(OUT/'합의검토_AI제안.json')
 for role in ('A','B'):check(consensus[role+'_sha256']==digest(OUT/f'{role}_AI사전검토.json'),role+' consensus binding')
 check(consensus['candidate_contract_sha256']==digest(contract_path),'consensus contract')
 check(len(consensus['cases'])==20,'consensus 20')
 for r in consensus['cases']:
  check(r['human_consensus']=='UNRESOLVED' and r['human_review_status']=='HUMAN_PENDING',r['case_id']+' unresolved human consensus')
  for k in FIELDS:
   check(bool(r['sections'][k]['resolution_rationale_kr']),r['case_id']+k+' resolution reason')
 manifest=read(OUT.parents[1]/'delivery_manifest.json')
 for w in manifest['files']:check(digest(safe_path(w['path']))==w['sha256'],'previous delivery preserved '+w['path'])
 result={'valid':not errors,'A_B_cases':40,'filled_A_B_domain_opinions':count,'source_references_checked':refs,
  'checks':len(checks),'errors':errors,'previous_delivery_files_unchanged':len(manifest['files']) if not errors else None,
  'actual_human_review_complete':False,'human_consensus':'UNRESOLVED','existing_gold_or_holdout_accessed':False,
  'consensus_ai_summary':consensus['summary']}
 (OUT/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print(json.dumps(result,ensure_ascii=False,indent=2));return bool(errors)
if __name__=='__main__':sys.exit(main())
