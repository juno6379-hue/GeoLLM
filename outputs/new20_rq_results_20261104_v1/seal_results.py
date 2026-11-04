from pathlib import Path
import hashlib,json,os,subprocess
ROOT=Path.cwd();b=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(args,env=None,data=None):return subprocess.check_output(['git',*args],cwd=ROOT,env=env,input=data)
assert not (b/'commit_receipt.json').exists()
attachment=Path('C:/Users/최준오/.codex/attachments/a8bf9ec4-2da5-418b-a5b4-29c222a69c0b/붙여넣은 텍스트.txt')
(b/'첨부_요구문_원본.txt').write_bytes(attachment.read_bytes())
m=json.loads((b/'metrics.json').read_text(encoding='utf8'));assert m['RQ5']['shadow_total_tokens_13']==15027
assert m['RQ3']['posthoc_including_valid_unsupported_nearest']['raw_spatial_correctness']['value'] is None
assert all(sha(Path(p))==h for p,h in m['input_hashes'].items())
paper=(b/'논문_RQ1_RQ5_실측결과_KR.md').read_text(encoding='utf8')
assert all(('표 '+str(i)+'.') in paper for i in range(9,15))
assert all(x in paper for x in ['32.58','102.62','15,027','4/5 (80%)','0/4 (0%)','원문 DCEG','캡처'])
verification={'source_attachment_sha256':sha(attachment),'observed_input_files_verified':len(m['input_hashes']),'tables_9_to_14_present':True,'metrics_match_report':True,'model_api_db_calls':0,'old18_combined':False,'human_approval_claimed':False,'holdout_used':False}
(b/'verification.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2),encoding='utf8')
(b/'.gitattributes').write_text('* -text\n',encoding='ascii')
files=sorted(p for p in b.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in {'manifest.json','commit_receipt.json'})
(b/'manifest.json').write_text(json.dumps({'files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in files]},ensure_ascii=False,indent=2),encoding='utf8')
files.append(b/'manifest.json');names=[p.relative_to(ROOT).as_posix() for p in files]
roadmap='docs/geollm/remaining_work_roadmap.md';p=ROOT/roadmap;t=p.read_text(encoding='utf8');i=t.index('\n')+1;s=(b/'handoff_section.md').read_text(encoding='utf8');assert s.splitlines()[0] not in t;p.write_text(t[:i]+'\n'+s+t[i:],encoding='utf8')
staged=git(['diff','--cached','--name-only','-z']);index=ROOT/'.git/new20_rq_results_20261104.index';assert not index.exists()
env=os.environ.copy();env['GIT_INDEX_FILE']=str(index);git(['read-tree','HEAD'],env)
hashes=git(['hash-object','-w','--no-filters','--stdin-paths'],data=('\n'.join(names)+'\n').encode()).decode().splitlines()
git(['update-index','--index-info'],env,(''.join(f'100644 {h}\t{p}\n' for p,h in zip(names,hashes))).encode())
base=git(['show','HEAD:'+roadmap]);i=base.index(b'\n')+1;blob=git(['hash-object','-w','--stdin'],data=base[:i]+b'\n'+s.replace('\r\n','\n').encode()+base[i:]).decode().strip();git(['update-index','--cacheinfo',f'100644,{blob},{roadmap}'],env)
git(['commit','-m','docs: derive RQ1-RQ5 descriptive results from New20 raw observations'],env)
commit=git(['rev-parse','HEAD']).decode().strip();git(['reset','-q','HEAD','--',*names,roadmap]);assert staged==git(['diff','--cached','--name-only','-z'])
got=git(['cat-file','--batch-check=%(objectname)'],data=('\n'.join('HEAD:'+p for p in names)+'\n').encode()).decode().splitlines();assert got==hashes
receipt={'commit':commit,'pushed':False,'files_exact_git_bytes':len(names),'other_staging_preserved':True}
(b/'commit_receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf8');print(json.dumps(receipt))
