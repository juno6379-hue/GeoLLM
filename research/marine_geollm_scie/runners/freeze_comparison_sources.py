"""Reverify all six research relations and freeze current execution source bytes.

New snapshot only; no database writes, GOLD edits, or parent source rebaselining.
The parent source set must still match. Additional current execution sources
are explicitly captured for the new whole-benchmark run.
"""
import argparse
import ast
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import hashlib
import re
import yaml

from .binding_snapshot import ROOT, digest, verify_files, TARGET_CONTAINER
from .derive_execution_snapshot import RELATION_KEYS, export_relation, safe_child


def runtime_assets(root):
    """Pin runtime registry assets, not only the Python/YAML referring to them."""
    root = root.resolve()
    assets = set()

    # Research profiles isolate writes to these derived sidecars. Pin their
    # initial bytes too, so every profile starts from the same state. This is
    # reproducibility metadata, not an approval of their knowledge contents.
    if (root / 'services/data_discovery_agent/agent.py').is_file():
        for name in ('deferred_edges_status.jsonl', 'candidate_edges_from_discovery.jsonl',
                     'verified_edges_from_discovery.jsonl'):
            path = (root / 'outputs/graph' / name).resolve()
            if not path.is_relative_to(root) or not path.is_file():
                raise ValueError('Missing or external discovery initial-state asset: ' + name)
            assets.add(path)

    def add(relative, expected, allowed_base=None):
        if not isinstance(expected, str) or not re.fullmatch(r'[0-9a-f]{64}', expected):
            raise ValueError('Runtime asset digest is required')
        path = (root / relative).resolve()
        if not path.is_relative_to(allowed_base or root) or not path.is_file():
            raise ValueError('Missing or external runtime asset')
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError('Runtime asset differs from registered digest')
        assets.add(path)
        return path

    registry = root / 'data/spatial_layer_registry.yaml'
    if registry.exists():
        config = yaml.safe_load(registry.read_text(encoding='utf-8')) or {}
        for layer in (config.get('layers') or {}).values():
            for key, path_key, hash_key in (
                ('corpus_contract', 'source_asset', 'source_sha256'),
                ('coverage_contract', 'path', 'sha256'),
            ):
                contract = layer.get(key) or {}
                if contract.get(path_key):
                    if not contract.get(hash_key):
                        raise ValueError('Runtime asset digest is required')
                    asset = add(contract[path_key], contract[hash_key])
                    if key == 'corpus_contract' and contract.get('kind') in {'s101_target_inventory_v2','s101_cell_inventory_v3'}:
                        inventory = json.loads(asset.read_text(encoding='utf-8'))
                        proof = inventory['source_proof']
                        add(proof['source_asset'], proof['source_sha256'])
    pointer = root / 'data/source_verification/current.json'
    if pointer.exists():
        assets.add(pointer)
        entry = json.loads(pointer.read_text(encoding='utf-8'))
        receipt_root = pointer.parent.resolve()
        manifest_path = add('data/source_verification/' + entry['manifest'], entry['sha256'], receipt_root)
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        if manifest.get('complete') is not True or not isinstance(manifest.get('files'), dict) or not manifest['files'].get('receipts.jsonl'):
            raise ValueError('Incomplete runtime receipt manifest')
        for name, expected in manifest['files'].items():
            add(manifest_path.parent / name, expected, receipt_root)
    # The operational revision mention adapter reads one immutable receipt.
    # Parse literal identity declarations only; importing the consumer during
    # freeze must not initialize runtime services or query an operational DB.
    consumer = root / 'services/orchestrator/revision_mentions.py'
    if consumer.is_file():
        identity = {}
        for node in ast.parse(consumer.read_text(encoding='utf-8')).body:
            if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id in {'RECEIPT_RELATIVE', 'RECEIPT_SHA256'}:
                        if target.id in identity:
                            raise ValueError('Duplicate revision mention receipt identity')
                        identity[target.id] = node.value.value
        relative = identity.get('RECEIPT_RELATIVE')
        if not isinstance(relative, str) or not relative:
            raise ValueError('Missing revision mention receipt path')
        add(relative, identity.get('RECEIPT_SHA256'), (root/'data/source_verification').resolve())
    return assets


def execution_files(root=ROOT):
    root = root.resolve()
    files = set()
    files.update(runtime_assets(root))
    # These runtime JSON inputs are consumed outside the YAML registries. A
    # Python source hash alone does not pin the fallback mapping it reads.
    # Pin bytes only: this does not approve legacy NFTC values or change gates.
    catalogue_consumers = (
        ('services/orchestrator/feature_resolver.py', 'data/s101_catalogue.json'),
        ('services/orchestrator/public_catalogue_attribute.py',
         'data/s101_feature_catalogue_v2_parsed.json'),
        ('services/orchestrator/catalogue_document.py',
         'data/s101_feature_catalogue_v2_parsed.json'),
    )
    for consumer, relative in catalogue_consumers:
        if (root / consumer).is_file():
            asset = (root / relative).resolve()
            if not asset.is_relative_to(root) or not asset.is_file():
                raise ValueError('Missing execution catalogue asset: ' + relative)
            files.add(asset)
            if relative == 'data/s101_feature_catalogue_v2_parsed.json':
                # Bounded one-hop dependency used by catalogue_document. Do not
                # scan output trees or traverse arbitrary JSON references.
                document = json.loads(asset.read_text(encoding='utf-8'))
                metadata = document.get('metadata') if isinstance(document, dict) else None
                if not isinstance(metadata, dict):
                    raise ValueError('Missing parsed catalogue source metadata')
                source, expected = metadata.get('source'), metadata.get('sha256')
                if not isinstance(source, str) or not source or not isinstance(expected, str) or not re.fullmatch(r'[0-9a-f]{64}', expected):
                    raise ValueError('Invalid parsed catalogue source identity')
                original = (root / source).resolve()
                if not original.is_relative_to(root) or not original.is_file():
                    raise ValueError('Missing or external catalogue source asset')
                if digest(original) != expected:
                    raise ValueError('Catalogue source differs from parsed metadata digest')
                files.add(original)
    for folder in ('services', 'shared', 'research/marine_geollm_scie/baselines',
                   'research/marine_geollm_scie/evaluation', 'research/marine_geollm_scie/runners',
                   'research/marine_geollm_scie/reliability'):
        files.update((root / folder).rglob('*.py'))
    for suffix in ('*.yaml', '*.yml'):
        files.update((root/'data').glob(suffix))
    for name in ('structured_review_v1.json', 'structured_review_v2.json', 'structured_review_v3.json', 'structured_review_v4.json',
                 'eight_execution_contract_v3.json', 'eight_execution_contract_v4.json',
                 'eight_execution_contract_v5.json', 'eight_execution_contract_v6.json',
                 'public_reference_inputs_v1.json',
                 'development_k1_rq_contract_20261103.json',
                 'development_k1_execution_20261103_KR.md',
                 'development_k1_resume_20261103_KR.md',
                 'rq1_prediction_review_contract_20261103_KR.md',
                 'rq2_rq4_expanded_20261103_KR.md',
                 'rq3_execution_faults_20261103_KR.md',
                 'rq5_telemetry_20261103_KR.md',
                 'execution_success_v3_20261101_KR.md'):
        path = root/'research/marine_geollm_scie/protocol'/name
        if path.is_file():
            files.add(path)
    # Development-only measurement assets. Never traverse holdout directories.
    for relative in ('benchmark/grounding_atoms_20261102_v1',
                     'fixtures/rq2_rq4_expanded_20261103_v3',
                     'benchmark/new20_development_20261104_v1'):
        folder=root/'research/marine_geollm_scie'/relative
        files.update(p for p in folder.rglob('*') if p.is_file() and p.suffix in {'.json','.jsonl','.md'})
    for name in ('controlled_ablation_v1.json','rq_complete_execution_20261104_v1.json'):
        path=root/'research/marine_geollm_scie/protocol'/name
        if path.is_file():files.add(path)
    return sorted(files)


def verify_parent_for_new_code(parent, parent_dir, fresh_files, root=ROOT):
    """Old data remains immutable; explicitly captured runtime code may change."""
    allowed={p.resolve() for p in fresh_files}
    for record in parent['relations']:
        if digest(safe_child(parent_dir,record['csv_path']))!=record['sha256']:
            raise ValueError('Parent source data changed')
    changes=[]
    for record in parent.get('files',[]):
        path=safe_child(root,record['path']);actual=digest(path)
        if actual!=record['sha256']:
            if path not in allowed:raise ValueError('Non-execution parent asset changed: '+record['path'])
            changes.append({'path':record['path'],'old_sha256':record['sha256'],'new_sha256':actual})
    return changes


def freeze(parent_path, output):
    parent_path, output = Path(parent_path).resolve(), Path(output).resolve()
    if output.exists():
        raise FileExistsError('Fresh frozen execution snapshot required')
    parent_hash = digest(parent_path)
    parent = json.loads(parent_path.read_text(encoding='utf-8'))
    if parent.get('status') != 'LOADED_VERIFIED' or parent.get('db_identity') != {
            'container': TARGET_CONTAINER, 'database': 'scie_model_v3'}:
        raise ValueError('Expected verified research database')
    if len(parent['relations']) != 6 or {r['relation'] for r in parent['relations']} != set(RELATION_KEYS):
        raise ValueError('All six research relations required')
    fresh_files=execution_files()
    source_changes=verify_parent_for_new_code(parent,parent_path.parent,fresh_files)
    info=json.loads(subprocess.check_output(['docker','inspect',TARGET_CONTAINER]))[0]
    if info['Config'].get('Labels',{}).get('marine.scie.research') != 'true':
        raise ValueError('Research container label required')
    files={x['path']:x for x in parent['files']}
    for path in fresh_files:
        rel=path.relative_to(ROOT).as_posix()
        files[rel]={'path':rel,'sha256':digest(path),'role':'CURRENT_EXECUTION_SOURCE_NOT_GOLD'}
    result=deepcopy(parent)
    result.update(status='VERIFYING', files=list(files.values()), loaded_verification=[],
        execution_freeze={'created_at':datetime.now(timezone.utc).isoformat(),
            'git_sha':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
            'git_dirty':bool(subprocess.check_output(['git','status','--porcelain'],cwd=ROOT)),
            'parent_manifest_sha256':parent_hash,'parent_path':str(parent_path),
            'explicit_execution_source_changes':source_changes,
            'data_rebaselined':False,'production_database_writes':False,
            'old_run_outputs_reusable':False,'requires_full_eight_method_rerun':True})
    output.mkdir(parents=True,exist_ok=False)
    def save():
        (output/'snapshot_manifest.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    save()
    try:
        for record in parent['relations']:
            dest=safe_child(output,record['csv_path']);dest.parent.mkdir(parents=True,exist_ok=True)
            result['loaded_verification'].append(export_relation(record,dest));save()
        if digest(parent_path)!=parent_hash:
            raise ValueError('Parent changed during verification')
        if verify_parent_for_new_code(parent,parent_path.parent,fresh_files)!=source_changes:
            raise ValueError('Parent source lineage changed during verification')
        verify_files(result,output)
        result['status']='LOADED_VERIFIED';save()
    except BaseException as exc:
        result.update(status='FREEZE_FAILED',error_type=type(exc).__name__,error=str(exc));save();raise
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--parent',required=True);p.add_argument('--output',required=True)
    a=p.parse_args();r=freeze(a.parent,a.output);print(json.dumps({'status':r['status'],'relations':len(r['loaded_verification']),'sources':len(r['files'])}))
