import json,hashlib
from pathlib import Path
b=Path('outputs/new20_oracle_20261104_v1/evidence')
r=json.loads((b/'evidence_findings.json').read_text(encoding='utf8'))
raw=json.loads((b/'original_selected_attribute_receipt.json').read_text(encoding='utf8'))
def w(path,locator):return {'path':str(path).replace('\\','/'),'sha256':hashlib.sha256(Path(path).read_bytes()).hexdigest(),'locator':locator}
for c in r['cases']:
 if c['case_id'] in ('P07A','P07B'):
  c['source_value_verification_scope']='SOURCE_DB_ONLY_WITH_ORIGINAL_FC_VERIFICATION'
  c['source_witnesses'].append(w(b/'original_selected_attribute_receipt.json','Wreck518587'))
  c['reasons'].append('Original ENC source2 was not located in direct operational repository filename search; stored16.5 has DB receipt only. Original FC definitions are verified independently.')
  c['remaining_actions'].append('Obtain original ENC matching source2 SHA and decode raw Wreck ATTR before claiming original-data correctness.')
  if c['case_id']=='P07A':
   c['technical_status']='PARTIAL'
   c['eligible_subscope']=['DB-to-FC attribute binding','actual stored value retrieval']
   c['ineligible_subscope']=['raw ENC16.5 correctness','current real-world sounding accuracy']
  else:
   c['technical_status']='ELIGIBLE'
   c['eligible_subscope']=['Unknown FC attribute explanation','attribute absent from selected current DB record']
   c['ineligible_subscope']=['absence from original unlocated ENC']
 if c['case_id'] in ('P10A','P10B'):
  c['source_value_verification_scope']='ORIGINAL_ENC_ATTR_DB_AND_ORIGINAL_FC_VERIFIED'
  c['source_witnesses'].append(w(b/'original_selected_attribute_receipt.json','matches[0].attributes[valueOfSounding]; matches[0].FOID'))
  c['source_witnesses'].append(w(Path(raw['source_path']),'FRID3048, FOID(280,3814335,1), ATTR file offset1759831, NATC29/valueOfSounding bytes1d000100000001362e331f'))
  c['reasons'].append('Original ENC DDR/ATCS independently decoded; raw6.3 and all5 original ATTR values equal current DB. AGEN/FIDS missing in DB were not treated as complete stored identity.')
r['revision']='FINAL_V2_WITH_ORIGINAL_ENC_SCOPE_SPLIT'
r['supersedes_for_review']='evidence_findings.json'
r['original_record_source_note']='518587 coordinates in the selected DB are120.9334738,40.2734271; this ID-only test is not presented as a Busan spatial control.'
target=b/'evidence_findings_final_v2.json'
with target.open('x',encoding='utf8') as f:json.dump(r,f,ensure_ascii=False,indent=2)
witnesses=[w for c in r['cases'] for w in c['source_witnesses']]
assert all(hashlib.sha256(Path(w['path']).read_bytes()).hexdigest()==w['sha256'] for w in witnesses)
print(json.dumps({'cases':len(r['cases']),'witnesses_validated':len(witnesses),'statuses':{s:sum(c['technical_status']==s for c in r['cases']) for s in ('ELIGIBLE','PARTIAL','HOLD')}},ensure_ascii=False))
