"""Commit only newly written AI reviews; preserve other staged/working changes."""
from pathlib import Path
import subprocess,os,json,hashlib
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3]
def git(args,env=None,data=None):return subprocess.check_output(['git',*args],cwd=ROOT,env=env,input=data)
def main():
 if (OUT/'commit_receipt.json').exists():raise SystemExit('Already committed')
 before=git(['diff','--cached','--name-only','-z'])
 paths=sorted(p.relative_to(ROOT).as_posix() for p in OUT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='commit_receipt.json')
 paths+=['docs/geollm/new20_ai_prereview_20261104.md']
 index=ROOT/'.git/new20_ai_review_20261104.index';assert not index.exists()
 env=os.environ.copy();env['GIT_INDEX_FILE']=str(index);git(['read-tree','HEAD'],env)
 hashes=git(['hash-object','-w','--no-filters','--stdin-paths'],data=('\n'.join(paths)+'\n').encode()).decode().splitlines()
 git(['update-index','--index-info'],env,(''.join(f'100644 {h}\t{p}\n' for p,h in zip(paths,hashes))).encode())
 roadmap='docs/geollm/remaining_work_roadmap.md';base=git(['show','HEAD:'+roadmap]);i=base.index(b'\n')+1
 section=(OUT/'handoff_section.md').read_bytes().replace(b'\r\n',b'\n')
 blob=git(['hash-object','-w','--stdin'],data=base[:i]+b'\n'+section+base[i:]).decode().strip()
 git(['update-index','--cacheinfo',f'100644,{blob},{roadmap}'],env)
 git(['commit','-m','docs: fill AI A-B review proposals and separate evaluation cohorts'],env)
 commit=git(['rev-parse','HEAD']).decode().strip()
 git(['reset','-q','HEAD','--',*paths,roadmap])
 assert git(['diff','--cached','--name-only','-z'])==before
 got=git(['cat-file','--batch-check=%(objectname)'],data=('\n'.join('HEAD:'+p for p in paths)+'\n').encode()).decode().splitlines()
 assert got==hashes
 result={'commit':commit,'pushed':False,'files_with_exact_git_bytes':len(paths),'other_staging_preserved':True,'old_gold_holdout_accessed':False}
 (OUT/'commit_receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':main()
