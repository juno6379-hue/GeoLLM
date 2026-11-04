import hashlib,json,urllib.request
from pathlib import Path
b=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
status=read(b/'live_v1/status.json');assert status['status']=='STOPPED' and status['completed']==8
later=read(b/'live_segment2_v1/status.json');assert later['status']=='COLLECTED_PENDING_REVIEW' and later['completed']==11 and later['source_unchanged'] and later['prior_raw_unchanged']
contract=Path('outputs/new20_oracle_20261104_v1/review/candidate_contract.json')
assert sha(contract)==read(b/'freeze_receipt.json')['contract_sha256']
rows=[]
for segment in ['live_v1','live_segment2_v1']:
 for s in (b/segment/'observations.jsonl').read_text(encoding='utf8').splitlines():
  row=json.loads(s);row['segment']=segment;rows.append(row)
assert len(rows)==19 and len({r['case_id'] for r in rows})==19
cases={c['case_id']:c for c in read(contract)['cases']}
for r in rows:
 p=b/r['segment']/'raw'/r['case_id'];assert read(p/'request.json')==cases[r['case_id']]['request']
 if r['status']=='HTTP_INPUT_REJECTED':
  assert read(p/'http_error.json')['status_code']==422 and not (p/'final.json').exists()
 else:
  assert sha(p/'final.json')==r['final_sha256']
  assert read(p/'comparison.json')['status'] in {'COMPLETED','FAILED','INTERRUPTED','QUEUE_FULL'}
old=read(Path('outputs/new20_oracle_20261104_v1/delivery_manifest.json'))
assert all(sha(Path(f['path']))==f['sha256'] for f in old['files'])
with urllib.request.urlopen('http://localhost:11434/api/tags',timeout=15) as response:after=json.load(response)
(b/'model_tags_after.json').write_text(json.dumps(after,indent=2),encoding='utf8')
digests=lambda v:{m['name']:m['digest'] for m in v['models']}
assert digests(after)==digests(read(b/'model_tags_before.json'))
result={'unique_requests':19,'physical_requests':20,'repeated_transport_rejection_case':'P05A','pipeline_finals':sum(r['status']!='HTTP_INPUT_REJECTED' for r in rows),'request_payloads_unchanged':True,'old_oracle_delivery_files_unchanged':len(old['files']),'source_unchanged':True,'model_inventory_digests_unchanged':True,'shadow_terminal_for_accepted_requests':True,'two_segments_not_a_single_paper_benchmark_run':True,'holdout_used':False,'human_approval_claimed':False,'scientific_accuracy':None,'rows':rows}
(b/'collection_verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in result.items() if k!='rows'}))
