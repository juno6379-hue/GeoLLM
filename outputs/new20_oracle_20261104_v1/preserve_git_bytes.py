"""Pin only new review artifacts as exact Git blobs, preserving other changes."""
from pathlib import Path
import hashlib,json,os,subprocess
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
def git(args,env=None,data=None):return subprocess.check_output(['git',*args],cwd=ROOT,env=env,input=data)
def main():
 before=git(['diff','--cached','--name-only','-z'])
 roots=[OUT,ROOT/'tests/operational/contract_expansion_20261104']
 paths=[p.relative_to(ROOT).as_posix() for root in roots for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in ('commit_receipt.json','git_byte_verification.json')]
 paths += ['outputs/operational_four_repairs_20261104_v1/new_contract_design/'+n for n in ('.gitattributes','case_proposals.json','proposal_requests.json')]
 paths=sorted(set(paths));assert not any('research/' in p or 'holdout' in p.lower() for p in paths)
 index=ROOT/'.git/new20_oracle_bytes_20261104.index'
 assert not index.exists(),'Inspect previous byte-preservation index before retry'
 env=os.environ.copy();env['GIT_INDEX_FILE']=str(index)
 git(['read-tree','HEAD'],env)
 hashes=git(['hash-object','-w','--no-filters','--stdin-paths'],data=('\n'.join(paths)+'\n').encode()).decode().splitlines()
 assert len(hashes)==len(paths)
 git(['update-index','--index-info'],env,(''.join(f'100644 {h}\t{p}\n' for p,h in zip(paths,hashes))).encode())
 git(['commit','-m','fix: preserve exact bytes of new Oracle review evidence'],env)
 commit=git(['rev-parse','HEAD']).decode().strip()
 for i in range(0,len(paths),40):git(['reset','-q','HEAD','--',*paths[i:i+40]])
 assert git(['diff','--cached','--name-only','-z'])==before
 # cat-file reports committed blob IDs; compare with exact-byte local hashes above.
 actual=git(['cat-file','--batch-check=%(objectname)'],data=('\n'.join('HEAD:'+p for p in paths)+'\n').encode()).decode().splitlines()
 assert actual==hashes,'Committed artifact bytes differ'
 receipt={'commit':commit,'checked_files':len(paths),'exact_git_blob_bytes_match':True,
  'unrelated_staging_preserved':True,'pushed':False,'old_gold_and_holdout_accessed':False}
 (OUT/'git_byte_verification.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print(json.dumps(receipt,ensure_ascii=False))
if __name__=='__main__':main()
