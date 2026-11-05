"""Serial multi-cohort development collection. Never opens prospective holdout."""
import argparse,hashlib,json,os,subprocess,sys
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
R=ROOT/'research/marine_geollm_scie'
PROTOCOL=R/'protocol/rq_complete_execution_20261104_v1.json'
OLD=R/'benchmark/gold_v2_immutable_20261101_v1'
NEW=R/'benchmark/new20_development_20261104_v1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')

def run(output,legacy_snapshot,new_snapshot):
 out=Path(output).resolve();legacy_snapshot=Path(legacy_snapshot).resolve();new_snapshot=Path(new_snapshot).resolve()
 if any(p.exists() for p in (out,legacy_snapshot,new_snapshot)):raise FileExistsError('Fresh full run and snapshots required')
 lock=ROOT/'outputs/rq_complete_active.lock'
 with lock.open('x',encoding='utf8') as f:json.dump({'pid':os.getpid(),'output':str(out)},f)
 out.mkdir(parents=True)
 status={'status':'PREPARING','pid':os.getpid(),'protocol_sha256':sha(PROTOCOL),'expected_observations':757,'expected_sql_diagnostics':8,'holdout_read':False,'stages':[]}
 sources=None
 def save():status['updated_at']=datetime.now(timezone.utc).isoformat();write(out/'status.json',status)
 def check():
  if sha(PROTOCOL)!=status['protocol_sha256']:raise ValueError('Measurement contract changed')
  if sources:
   from .binding_snapshot import verify_files
   for p in sources:
    verify_files(json.loads(p.read_text(encoding='utf8')),p.parent)
 def stage(name,module,*args):
  check();status.update(status='RUNNING',stage=name);save();print(name,flush=True)
  with (out/(name+'.log')).open('xb') as f:
   child=subprocess.Popen([sys.executable,'-u','-X','utf8','-m',module,*map(str,args)],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
   status['child_pid']=child.pid;save();code=child.wait()
  status['child_pid']=None;status['stages'].append({'name':name,'exit_code':code});save()
  if code:raise RuntimeError('Stage failed: '+name)
  check()
 try:
  # The legacy supervisor owns its established exclusive model lock, immutable
  # 18-case gates, independent diagnostics and 69-input recovery experiment.
  legacy=out/'legacy18'
  stage('legacy18','research.marine_geollm_scie.runners.supervise_development_k1','--output',legacy,'--snapshot-output',legacy_snapshot)
  if json.loads((legacy/'status.json').read_text(encoding='utf8'))['status']!='COLLECTED_PENDING_RQ1_ANNOTATION_AND_FINAL_REPORT':raise ValueError('Legacy collection gate incomplete')
  sources=[legacy_snapshot/'snapshot_manifest.json']
  stage('new_source_freeze','research.marine_geollm_scie.runners.freeze_new20_sources','--parent',sources[0],'--output',new_snapshot)
  sources.append(new_snapshot/'snapshot_manifest.json')
  snapshot=sources[1]
  new=out/'new19';appendix=out/'rq1_appendix16'
  new.mkdir();appendix.mkdir()
  for name,folder,manifest in [('new19',new,NEW/'inputs/manifest.json'),('appendix16',appendix,NEW/'appendix_rq1_16/inputs/manifest.json')]:
   stage(name+'_profiles','research.marine_geollm_scie.runners.prepare_new20_profiles','--snapshot',snapshot,'--output',folder/'profiles','--study-manifest',manifest,
         '--baseline-template',legacy/'profiles/baseline_profile.json','--model-template',legacy/'profiles/model_profile.json')
  p=new/'profiles'
  stage('new19_graph','research.marine_geollm_scie.runners.launch_model_graph','--snapshot',snapshot,'--profile',p/'model_profile.json','--benchmark',p/'common_inputs.jsonl','--output',new/'graph')
  stage('new19_comparison','research.marine_geollm_scie.runners.eight_method_runner','--profile',p/'baseline_profile.json','--benchmark',NEW/'inputs','--inputs',p/'common_inputs.jsonl','--p1-rows',new/'graph/production_rows.jsonl','--output',new/'comparison','--execute')
  # The collection-only gate is independent of semantic annotation or score.
  from .report_eight import verify_raw
  from ..reliability.research_release_gate import report_gate
  rows=[json.loads(x) for x in (new/'comparison/observations.jsonl').read_text(encoding='utf8').splitlines() if x.strip()]
  manifest=json.loads((new/'comparison/manifest.json').read_text(encoding='utf8'))
  for row in rows:verify_raw(new/'comparison',row)
  ids=[json.loads(x)['case_id'] for x in (NEW/'inputs/queries.jsonl').read_text(encoding='utf8').splitlines() if x.strip()]
  gate=report_gate(case_ids=ids,repeats=[0],observations=rows,execution_identity=manifest['execution_identity'],benchmark_sha256=manifest['benchmark_sha256'],raw_integrity_verified=True)
  write(new/'collection_gate.json',gate)
  if len(rows)!=152 or not gate['observation_comparison_complete']:raise ValueError('New19 observation gate failed')
  stage('new19_machine_report','research.marine_geollm_scie.runners.report_new20_methods','--run',new/'comparison','--contract',NEW,'--output',new/'machine_report')
  stage('rq1_appendix16','research.marine_geollm_scie.runners.supplemental_rq1_runner','--profile',appendix/'profiles/baseline_profile.json','--benchmark',NEW/'appendix_rq1_16/inputs','--inputs',appendix/'profiles/common_inputs.jsonl','--output',appendix/'comparison','--execute')
  for name,folder,snap,gold in [('legacy18',legacy,sources[0],OLD/'manifest.json'),('new19',new,sources[1],NEW/'manifest.json')]:
   stage('ablation_'+name,'research.marine_geollm_scie.runners.controlled_ablation','--base-profile',folder/'profiles/model_profile.json','--snapshot',snap,'--benchmark',folder/'profiles/common_inputs.jsonl','--output',out/('ablation_'+name),
         '--gold-sha256',sha(gold),'--evaluation-contract-sha256',sha(PROTOCOL),'--budget-sha256',sha(folder/'profiles/model_profile.json'),'--execute')
  status.update(status='COLLECTED_PENDING_RAW_ANNOTATION_AND_REPORT',scientific_completion=False,required_next=['new raw-grounding annotations','AI-supported outcome/evidence grading','paired ablation and final RQ report']);save()
  lock.unlink()
 except BaseException as exc:
  status.update(status='STOPPED_PRESERVED_REQUIRES_REVIEW',error_type=type(exc).__name__,error=str(exc),lock_retained=True);save();raise
 return status
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for key in ('output','legacy-snapshot','new-snapshot'):p.add_argument('--'+key,required=True)
 a=p.parse_args();run(a.output,a.legacy_snapshot,a.new_snapshot)
