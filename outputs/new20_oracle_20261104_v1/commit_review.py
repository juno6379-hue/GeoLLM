"""Commit this review only, preserving other staged/working changes.

Uses a separate Git index. No push and no research/holdout path access.
"""
from pathlib import Path
import subprocess,os,json,hashlib

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
def git(args,env=None,data=None):
 return subprocess.check_output(['git',*args],cwd=ROOT,env=env,input=data)
def relative(p):return p.relative_to(ROOT).as_posix()
def main():
 if (OUT/'commit_receipt.json').exists():raise SystemExit('Already committed; do not create a duplicate commit')
 head=git(['rev-parse','HEAD']).decode().strip()
 staged_before=git(['diff','--cached','--name-only','-z']).split(b'\0')
 index=ROOT/'.git/new20_oracle_review_20261104.index'
 if index.exists():raise SystemExit('Review index already exists; inspect before retry')
 env=os.environ.copy();env['GIT_INDEX_FILE']=str(index)
 git(['read-tree','HEAD'],env)
 paths=[relative(p) for p in OUT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc']
 tools_dir=ROOT/'tests/operational/contract_expansion_20261104'
 paths.extend(relative(p) for p in tools_dir.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc')
 paths+=['docs/geollm/new20_oracle_review_20261104.md',
  'outputs/operational_four_repairs_20261104_v1/new_contract_design/case_proposals.json',
  'outputs/operational_four_repairs_20261104_v1/new_contract_design/proposal_requests.json']
 paths=sorted(set(paths))
 assert not any('research/' in p or 'holdout' in p.casefold() for p in paths)
 for start in range(0,len(paths),40):git(['add','-f','--',*paths[start:start+40]],env)
 roadmap='docs/geollm/remaining_work_roadmap.md'
 original=git(['show',f'HEAD:{roadmap}'])
 section=(OUT/'handoff_section.md').read_bytes().replace(b'\r\n',b'\n')
 first=original.index(b'\n')+1
 staged_roadmap=original[:first]+b'\n'+section+original[first:]
 blob=git(['hash-object','-w','--stdin'],data=staged_roadmap).decode().strip()
 git(['update-index','--add','--cacheinfo',f'100644,{blob},{roadmap}'],env)
 # Original PDF/XML extracts retain original whitespace; check authored code/report only.
 git(['diff','--cached','--check','--','*.py','docs/geollm/new20_oracle_review_20261104.md'],env)
 git(['commit','-m','docs: verify new 20-case oracles and prepare independent reviews'],env)
 committed=git(['rev-parse','HEAD']).decode().strip()
 # Synchronize only committed entries in the normal index. Preserve all working files.
 for start in range(0,len(paths),40):git(['reset','-q','HEAD','--',*paths[start:start+40]])
 git(['reset','-q','HEAD','--',roadmap])
 staged_after=git(['diff','--cached','--name-only','-z']).split(b'\0')
 assert staged_before==staged_after,'Unrelated staged entries changed; inspect before further work'
 changed=git(['diff-tree','--no-commit-id','--name-only','-r','HEAD']).decode().splitlines()
 assert all(not p.startswith(('research/','services/')) for p in changed)
 receipt={'commit':committed,'previous_head':head,'files_committed':len(changed),'pushed':False,
  'unrelated_staged_paths_preserved':True,'roadmap_stage_contains_only_this_handoff':True,
  'operational_source_committed':False,'research_or_holdout_changed':False}
 (OUT/'commit_receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print(json.dumps(receipt,ensure_ascii=False))
if __name__=='__main__':main()
