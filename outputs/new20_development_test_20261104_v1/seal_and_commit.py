"""Seal dev evidence; preserve unrelated staged and working-tree changes."""
from pathlib import Path
import hashlib,json,os,subprocess
ROOT=Path.cwd();b=ROOT/'outputs/new20_development_test_20261104_v1'
def git(args,env=None,data=None):return subprocess.check_output(['git',*args],cwd=ROOT,env=env,input=data)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not (b/'commit_receipt.json').exists()
(b/'.gitattributes').write_text('* -text\n',encoding='ascii')
patch=git(['diff','--binary','--','tests/unit/test_radius_stream_contract.py'])
(b/'stream_test_repair/working_tree_test_change.patch').write_bytes(patch)
# The deployment preceded this collection. Pin the referenced code as evidence,
# without staging other agents' pre-existing production changes.
pins=json.loads((b/'freeze_receipt.json').read_text(encoding='utf8'))['bridge_hashes']
for name,digest in pins.items():
 p=ROOT/name;assert sha(p)==digest
 dest=b/'runtime_bridge_snapshot'/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(p.read_bytes())
(b/'runtime_bridge_snapshot/README.txt').write_text('Referenced 14-file bridge snapshot only; not a standalone runtime image. All operational source hashes are in live_v1/source_hashes.json. Existing production working-tree changes were not staged by this evidence commit.\n',encoding='utf8')
paths=sorted(p for p in b.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name not in {'delivery_manifest.json','commit_receipt.json'})
manifest={'scope':'AI_PREREVIEW_DEVELOPMENT_RESULTS_NOT_HUMAN_GOLD','files':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in paths]}
(b/'delivery_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
paths.append(b/'delivery_manifest.json');paths.append(ROOT/'docs/geollm/new20_development_test_20261104.md')
names=[p.relative_to(ROOT).as_posix() for p in paths]
staged=git(['diff','--cached','--name-only','-z'])
index=ROOT/'.git/new20_development_20261104.index';assert not index.exists()
env=os.environ.copy();env['GIT_INDEX_FILE']=str(index);git(['read-tree','HEAD'],env)
blobs=git(['hash-object','-w','--no-filters','--stdin-paths'],data=('\n'.join(names)+'\n').encode()).decode().splitlines()
git(['update-index','--index-info'],env,(''.join(f'100644 {h}\t{p}\n' for p,h in zip(names,blobs))).encode())
roadmap='docs/geollm/remaining_work_roadmap.md';base=git(['show','HEAD:'+roadmap]);i=base.index(b'\n')+1
section=(b/'handoff_section.md').read_bytes().replace(b'\r\n',b'\n')
blob=git(['hash-object','-w','--stdin'],data=base[:i]+b'\n'+section+base[i:]).decode().strip()
git(['update-index','--cacheinfo',f'100644,{blob},{roadmap}'],env)
git(['commit','-m','test: record New20 AI-prereview development diagnostics and failures'],env)
commit=git(['rev-parse','HEAD']).decode().strip()
git(['reset','-q','HEAD','--',*names,roadmap])
assert git(['diff','--cached','--name-only','-z'])==staged
actual=git(['cat-file','--batch-check=%(objectname)'],data=('\n'.join('HEAD:'+p for p in names)+'\n').encode()).decode().splitlines()
assert actual==blobs
receipt={'commit':commit,'pushed':False,'files_exact_git_bytes':len(names),'other_staging_preserved':True,'production_working_changes_left_in_place':True,'human_approval_claimed':False,'holdout_used':False}
(b/'commit_receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf8');print(json.dumps(receipt))
