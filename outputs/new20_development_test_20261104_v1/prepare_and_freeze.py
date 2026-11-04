import hashlib,json,subprocess,urllib.request
from pathlib import Path
b=Path(__file__).parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
pin=Path('outputs/operational_four_repairs_20261104_v1/execution_receipt_bridge_v3/final_source_hashes.json')
hashes=json.loads(pin.read_text());assert all(sha(p)==h for p,h in hashes.items())
contract=Path('outputs/new20_oracle_20261104_v1/review/candidate_contract.json')
cases=json.loads(contract.read_text(encoding='utf8'))['cases']
assert len(cases)==20
live=[{k:c[k] for k in ('case_id','query','condition','request')} for c in cases if c['case_id']!='P09B']
(b/'cases.jsonl').write_text(''.join(json.dumps(c,ensure_ascii=False)+'\n' for c in live),encoding='utf8')
write(b/'check_contract.json',{'scope':'AI_PREREVIEW_OPERATIONAL_DEVELOPMENT_ONLY','human_review_complete':False,'paper_final_accuracy':None,'holdout_used':False,'contract_sha256':sha(contract),'ordinary_requests':19,'separate_plan_fault':1,'missing_geometry_cases':['P05A','P05B','P06A','P06B','P08A','P08B'],'limits':['Missing geometry diagnostic is not original spatial success','P01B outside policy remains conditional','P03 partial coverage and P07A DB-only are conditional','P04B same object IDs cannot prove nearest operator','No K1 or eight-method run resumed']})
files=[p for p in hashes if p.startswith('services/')]
code='import hashlib,json;from pathlib import Path;print(json.dumps({p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in '+repr(files)+'}))'
remote=json.loads(subprocess.check_output(['docker','exec','-w','/app','geollm_backend','python','-c',code],text=True))
assert remote=={p:hashes[p] for p in files}
write(b/'deployed_v3_hashes.json',remote)
with urllib.request.urlopen('http://localhost:8000/health',timeout=10) as r:write(b/'health.json',json.load(r))
with urllib.request.urlopen('http://localhost:11434/api/tags',timeout=15) as r:write(b/'model_tags_before.json',json.load(r))
write(b/'freeze_receipt.json',{'git_head':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'contract_sha256':sha(contract),'cases_sha256':sha(b/'cases.jsonl'),'bridge_hashes':hashes,'human_approval_claimed':False,'holdout_used':False})
print('19 exact requests prepared; deployed bridge and model inventory pinned')
