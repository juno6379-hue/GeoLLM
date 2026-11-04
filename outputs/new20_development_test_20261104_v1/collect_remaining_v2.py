"""Continue development collection without altering rejected original inputs."""
import hashlib,importlib.util,json,os,time,urllib.error
from pathlib import Path
b=Path(__file__).parent;out=b/'live_segment2_v1'
spec=importlib.util.spec_from_file_location('capture', 'scripts/run_operational_pipeline_validation.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def w(p,v):m.write(p,v)
prior=b/'live_v1';assert read(prior/'status.json')['status']=='STOPPED'
completed=[json.loads(s) for s in (prior/'observations.jsonl').read_text(encoding='utf8').splitlines()]
assert len(completed)==8 and all(r['comparison_status']=='COMPLETED' for r in completed)
pins=read(prior/'source_hashes.json')
assert all(sha(p)==h for p,h in pins.items())
preserved={p.as_posix():sha(p) for p in prior.rglob('*') if p.is_file()}
w(b/'first_segment_preserved.json',preserved)
cases=[json.loads(s) for s in (b/'cases.jsonl').read_text(encoding='utf8').splitlines()][8:];assert len(cases)==11
out.mkdir(exist_ok=False);(out/'raw').mkdir()
w(out/'collector_pin.json',{'sha256':sha(__file__),'prior_collector':sha('scripts/run_operational_pipeline_validation.py'),'prior_successful_captures':8,'remaining_original_requests':11,'same_operational_source_pins':pins,'not_one_paper_frozen_run':True})
status={'status':'RUNNING','pid':os.getpid(),'completed':0,'expected':11,'scope':'AI_PREREVIEW_OPERATIONAL_DEVELOPMENT_CONTINUATION','holdout_used':False};w(out/'status.json',status)
try:
 with (out/'observations.jsonl').open('x',encoding='utf8') as stream:
  for c in cases:
   assert all(sha(p)==h for p,h in pins.items()),'Operational source changed'
   key=c['case_id'];status['current_case']=key;w(out/'status.json',status)
   p=out/'raw'/key;p.mkdir();w(p/'request.json',c['request']);start=time.monotonic()
   try:
    final,comparison_id=m.capture('http://localhost:8000/api/v1',c['request'],p/'events.jsonl',300)
   except urllib.error.HTTPError as e:
    raw=e.read();(p/'http_response.bin').write_bytes(raw)
    try:detail=json.loads(raw)
    except ValueError:detail={'text':raw.decode('utf8',errors='replace')}
    w(p/'http_error.json',{'status_code':e.code,'response':detail,'headers':dict(e.headers),'body_sha256':hashlib.sha256(raw).hexdigest()})
    expected=e.code==422 and any(d.get('loc')==['body','spatial_context'] and d.get('type')=='dict_type' for d in detail.get('detail',[]))
    if not expected:raise
    row={'case_id':key,'status':'HTTP_INPUT_REJECTED','http_status':422,'pipeline_final_observed':False,'comparison_status':None,'orchestrator_execution_claimed':False,'request_unchanged':True,'reason':'Explicit null rejected at request schema; no semantic behavior score'}
   else:
    w(p/'final.json',final);comparison=m.wait_comparison('http://localhost:8000/api/v1',comparison_id,p/'comparison.json',300)
    row={'case_id':key,'status':final.get('status'),'error_code':final.get('error_code'),'comparison_status':comparison['status'],'final_sha256':sha(p/'final.json'),'pipeline_final_observed':True}
   row['total_s']=round(time.monotonic()-start,3);stream.write(json.dumps(row,ensure_ascii=False)+'\n');stream.flush()
   status['completed']+=1;w(out/'status.json',status);print(json.dumps(row,ensure_ascii=False),flush=True)
 assert all(sha(p)==h for p,h in pins.items())
 assert all(sha(p)==h for p,h in preserved.items())
 status.update(status='COLLECTED_PENDING_REVIEW',source_unchanged=True,prior_raw_unchanged=True)
except BaseException as e:
 status.update(status='STOPPED',error_type=type(e).__name__,error=str(e));raise
finally:w(out/'status.json',status)
