"""Preserve only the new development proposals; do not access research data."""
from pathlib import Path
import hashlib, json, subprocess

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
inputs=[
 'outputs/operational_four_repairs_20261104_v1/new_contract_design/case_proposals.json',
 'outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json',
 'tests/operational/contract_expansion_20261104/contract.schema.json',
 'tests/operational/contract_expansion_20261104/review.schema.json',
]
records=[]
for name in inputs:
 p=ROOT/name
 data=p.read_bytes()
 dest=OUT/'input_preservation'/p.name
 dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists():
  assert dest.read_bytes()==data
 else: dest.write_bytes(data)
 records.append({'path':name,'sha256':hashlib.sha256(data).hexdigest(),'copy':dest.relative_to(ROOT).as_posix()})
receipt={'local_date':'2026-11-04','inputs':records,'research_and_holdout_accessed':False,
 'note':'No research or holdout file was read, hashed or enumerated by this script.',
 'head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()}
p=OUT/'input_preservation.json'
if not p.exists():p.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(receipt,ensure_ascii=False))
