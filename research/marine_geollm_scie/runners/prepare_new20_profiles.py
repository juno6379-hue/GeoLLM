"""Answer-free New20/appendix profiles; retain literal public request payloads."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

from .binding_snapshot import ROOT, digest, verify_files
from .graph_source_scope import finite_source_manifest
from .prepare_eight_profiles import execution_contract
from .study_identity import study_cases, validate_database_identity, NEW20_DATABASES
from .derive_execution_snapshot import RELATION_KEYS

PUBLIC_VERSIONS={'NEW20_ORDINARY19_INPUT_v1':19,'RQ1_APPENDIX16_INPUT_v1':16}
CASE_FIELDS={'case_id','query','request','spatial_context','query_sha256','request_sha256',
             'terminology_condition','terminology_subcondition','equivalence_group',
             'dependency_cluster','case_kind','condition'}
BASELINE_FIELDS={'model','model_digest','temperature','seed','context_tokens',
                 'generation_budget_per_condition'}
MODEL_FIELDS={'embedding_model','embedding_model_digest','embedding_ready','model_digests',
              'graph_internal_prompts_and_budgets','routing_fallback_timeout_seconds',
              'semantic_prior_timeout_seconds'}
SHARED_FIELDS={'catalogue','embedding_completion_manifest',
               'historical_embedding_digest_unverified',
               'historical_vectors_preserved_and_same_corpus_used_for_all_methods'}


def mapping_hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def validate_finite_study_source(finite, research_database):
    if research_database not in NEW20_DATABASES:
        raise ValueError('Explicit New20 research database required')
    expected_targets=({'Obstruction','AnchorageArea','RestrictedArea','HarbourAreaAdministrative'}
        if research_database=='scie_priority_new19_v1' else {'Obstruction'})
    expected_rows=90 if research_database=='scie_priority_new19_v1' else 77
    if (finite is None or finite['source_dataset_ids']!=[286]
            or set(finite['target_features'])!=expected_targets or finite['selected_only_ids']!=['518587']
            or finite['row_count']!=expected_rows):
        raise ValueError('New20 declared finite source identity mismatch')


def _public_inputs(study_path):
    path=Path(study_path).resolve()
    base=(ROOT/'research/marine_geollm_scie/benchmark/new20_development_20261104_v1').resolve()
    if not path.is_relative_to(base) or path.parent.name!='inputs' or 'holdout' in str(path).lower():
        raise ValueError('Only separate answer-free public input manifests are permitted')
    manifest=json.loads(path.read_text(encoding='utf-8'))
    if (manifest.get('version') not in PUBLIC_VERSIONS
            or manifest.get('case_count')!=PUBLIC_VERSIONS[manifest['version']]
            or manifest.get('gold_location_disclosed_to_generation') is not False):
        raise ValueError('Explicit New20/appendix public study required')
    pin={'path':path.relative_to(ROOT).as_posix(),'sha256':digest(path)}
    cases=study_cases({'study_contract':pin})
    for case in cases:
        if set(case)-CASE_FIELDS:raise ValueError('Non-public case fields are not generation inputs')
        request=case.get('request')
        if (not isinstance(request,dict) or set(request)-{'query','spatial_context'}
                or request.get('query')!=case['query']
                or ('spatial_context' in request)!=('spatial_context' in case)
                or request.get('spatial_context')!=case.get('spatial_context')):
            raise ValueError('Original request and public case differ')
    protocol=(path.parent/manifest['protocol_file']).resolve()
    if not any(x['path']==manifest['protocol_file'] and x['sha256']==digest(protocol) for x in manifest['files']):
        raise ValueError('Study method protocol must be pinned')
    return manifest,pin,cases,path.parent/manifest['queries_file'],protocol


def prepare(snapshot_path,output,study_manifest,baseline_template,model_template,research_database='scie_new20_v1'):
    output=Path(output).resolve();snapshot_path=Path(snapshot_path).resolve()
    if output.exists():raise FileExistsError('New profile directory required')
    manifest,pin,cases,queries,protocol=_public_inputs(study_manifest)
    snapshot=json.loads(snapshot_path.read_text(encoding='utf-8'))
    if (snapshot.get('status')!='LOADED_VERIFIED'
            or research_database not in NEW20_DATABASES
            or validate_database_identity(snapshot.get('db_identity'))!=research_database):
        raise ValueError('Verified isolated New20 database snapshot required')
    verify_files(snapshot,snapshot_path.parent)
    relations=snapshot['relations']
    if len(relations)!=6 or {r['relation'] for r in relations}!=set(RELATION_KEYS):
        raise ValueError('Exactly six unique frozen relations required')
    s101=next(r for r in relations if r['relation']=='projection.s101_feature_current')
    finite=finite_source_manifest(s101,snapshot_path.parent/s101['csv_path'])
    validate_finite_study_source(finite,research_database)
    source_pins={r['path']:r['sha256'] for r in snapshot['files']}
    for file in (Path(study_manifest).resolve(),queries,protocol):
        if source_pins.get(file.relative_to(ROOT).as_posix())!=digest(file):
            raise ValueError('Public study input must be in the new source freeze')
    contract_path,contract,review_protocol=execution_contract(snapshot)
    bpath=Path(baseline_template).resolve();mpath=Path(model_template).resolve()
    if any('holdout' in str(p).lower() for p in (bpath,mpath)):raise ValueError('Holdout forbidden')
    oldb=json.loads(bpath.read_text(encoding='utf-8'));oldm=json.loads(mpath.read_text(encoding='utf-8'))
    if not BASELINE_FIELDS<=set(oldb) or not MODEL_FIELDS<=set(oldm):
        raise ValueError('Explicit frozen model/budget template required')
    baseline={k:copy.deepcopy(v) for k,v in oldb.items() if k in BASELINE_FIELDS|SHARED_FIELDS}
    model={k:copy.deepcopy(v) for k,v in oldm.items() if k in MODEL_FIELDS|SHARED_FIELDS}
    if oldm['model_digests'].get(oldb['model'])!=oldb['model_digest']:
        raise ValueError('Baseline/P1 model identity mismatch')
    coverage={'s101':{'scope_verified':True,'scope_type':'FINITE_SOURCE_RECORDS',
        'source_dataset_ids':finite['source_dataset_ids'],'target_features':finite['target_features'],
        'selected_only_ids':finite['selected_only_ids'],'source_geometry_wkt':finite['source_geometry_wkt'],
        'source_geometry_ewkb_sha256':finite['source_geometry_ewkb_sha256'],
        'source_sha256':s101['sha256'],'real_world_complete':False,'real_world_completeness':False,
        'explanation':'Frozen source286 declared target inventories and original DataCoverage; source2 selected ID is exact-lookup-only, not spatial coverage or real-world completeness.'}}
    common={'contains_gold_answers':False,'research_database':research_database,'study_contract':pin,
        'benchmark_sha256':pin['sha256'],'snapshot_manifest':{'path':str(snapshot_path),'sha256':digest(snapshot_path)},
        'coverage':coverage,'reference_geometries':{},'anchors':[],
        'input_policy':'Byte-identical public requests for every method; null/missing geometry preserved. No canonical polygon or answer injection.',
        'experiment_note':'Separate AI-proposed development study; not old18, untouched holdout, or independent human answer accuracy.',
        'execution_contract':{'path':contract_path.relative_to(ROOT).as_posix(),'sha256':digest(contract_path),'version':contract['version']},
        'review_protocol':review_protocol,'methods':manifest['methods'],
        'execution_source_hashes':source_pins}
    for profile in (baseline,model):profile.update(copy.deepcopy(common))
    model['snapshot_manifest_sha256']=digest(snapshot_path)
    output.mkdir(parents=True,exist_ok=False)
    # Copy exact bytes instead of decoding/re-encoding null or inserting context.
    (output/'common_inputs.jsonl').write_bytes(queries.read_bytes())
    model['benchmark_inputs_path']=str(output/'common_inputs.jsonl')
    model['benchmark_inputs_sha256']=digest(output/'common_inputs.jsonl')
    (output/'model_profile.json').write_text(json.dumps(model,ensure_ascii=False,indent=2),encoding='utf-8')
    baseline['benchmark_inputs_path']=str(output/'common_inputs.jsonl')
    baseline['benchmark_inputs_sha256']=digest(output/'common_inputs.jsonl')
    baseline['p1_profile_sha256']=digest(output/'model_profile.json')
    identity={'system_source_sha256':mapping_hash({k:v for k,v in source_pins.items() if k.startswith(('services/','shared/','data/'))}),
        'adapter_sha256':mapping_hash({k:v for k,v in source_pins.items() if k.startswith('research/')}),
        'model_profile_sha256':mapping_hash({'p1_profile':baseline['p1_profile_sha256'],
            'baseline_model':baseline['model'],'digest':baseline['model_digest'],'temperature':baseline['temperature'],
            'seed':baseline['seed'],'context_tokens':baseline['context_tokens'],'generation_budget':baseline['generation_budget_per_condition']}),
        'source_snapshot_sha256':digest(snapshot_path),'benchmark_inputs_sha256':digest(output/'common_inputs.jsonl'),
        'method_definitions_sha256':digest(protocol),'execution_contract_sha256':digest(contract_path),
        'review_protocol_sha256':review_protocol['sha256'],'study_manifest_sha256':pin['sha256']}
    baseline['execution_identity']=identity
    (output/'baseline_profile.json').write_text(json.dumps(baseline,ensure_ascii=False,indent=2),encoding='utf-8')
    (output/'execution_identity.json').write_text(json.dumps(identity,indent=2),encoding='utf-8')
    (output/'manifest.json').write_text(json.dumps({'contains_gold_answers':False,'study_contract':pin,
        'case_count':len(cases),'public_request_bytes_preserved':True,'canonical_geometry_injected':False,
        'configuration_templates':{'baseline':{'path':str(bpath),'sha256':digest(bpath)},'model':{'path':str(mpath),'sha256':digest(mpath)}},
        'files':{p.name:digest(p) for p in output.iterdir()}},ensure_ascii=False,indent=2),encoding='utf-8')
    return {'case_count':len(cases),'output':str(output),'input_sha256':digest(queries)}


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('snapshot','output','study-manifest','baseline-template','model-template'):p.add_argument('--'+key,required=True)
    p.add_argument('--database',choices=sorted(NEW20_DATABASES),default='scie_new20_v1')
    a=p.parse_args();print(json.dumps(prepare(a.snapshot,a.output,a.study_manifest,a.baseline_template,a.model_template,a.database)))
