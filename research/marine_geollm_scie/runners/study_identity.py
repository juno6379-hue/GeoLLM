"""Explicit additive study identities; retain legacy immutable-18 gates."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
EXTERNAL_RUN_ROOT=Path('E:/Marine_GeoLLM_ResearchRuns')
LEGACY_DATABASES=frozenset({'scie_model_v3','scie_priority_legacy_v1'})
NEW20_DATABASES=frozenset({'scie_new20_v1','scie_priority_new19_v1'})
RESEARCH_DATABASES=LEGACY_DATABASES|NEW20_DATABASES
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def validate_database_identity(identity):
    if not isinstance(identity,dict) or identity.get('container')!='marine-scie-pilot-db' or identity.get('database') not in RESEARCH_DATABASES:
        raise ValueError('Explicit isolated research database required')
    return identity['database']
def database_for_profile(profile,snapshot=None):
    name=profile.get('research_database','scie_model_v3')
    validate_database_identity({'container':'marine-scie-pilot-db','database':name})
    if name in NEW20_DATABASES and not profile.get('study_contract'):
        raise ValueError('New research database requires pinned study contract')
    if name in LEGACY_DATABASES and profile.get('study_contract'):
        raise ValueError('Legacy research database requires the original 18-case contract')
    if snapshot is not None and snapshot.get('db_identity')!={'container':'marine-scie-pilot-db','database':name}:
        raise ValueError('Profile/snapshot database identity mismatch')
    return name
def study_cases(profile):
    pin=profile.get('study_contract')
    if pin is None:return None
    p=(ROOT/pin['path']).resolve()
    if not p.is_relative_to(ROOT/'research/marine_geollm_scie/benchmark') or 'holdout' in str(p).lower():
        raise ValueError('Development study path only')
    if sha(p)!=pin['sha256']:raise ValueError('Study manifest changed')
    manifest=json.loads(p.read_text(encoding='utf8'))
    if manifest.get('schema_version')!='new20_development_measurement/v1' or manifest.get('contains_gold_answers') is not False:
        raise ValueError('Explicit answer-free study manifest required')
    files=manifest.get('files')
    if not isinstance(files,list) or not files:raise ValueError('Pinned study files required')
    seen=set()
    for entry in files:
        f=(p.parent/entry['path']).resolve()
        if not f.is_relative_to(p.parent) or f in seen or 'holdout' in str(f).lower():raise ValueError('Invalid study file path')
        seen.add(f)
        if sha(f)!=entry['sha256']:raise ValueError('Study input changed')
    query=(p.parent/manifest['queries_file']).resolve()
    if query not in seen:raise ValueError('Queries not pinned')
    cases=[json.loads(s) for s in query.read_text(encoding='utf8').splitlines() if s.strip()]
    ids=[c['case_id'] for c in cases]
    if not cases or len(ids)!=len(set(ids)) or ids!=manifest['case_ids'] or len(cases)!=manifest['case_count']:
        raise ValueError('Study ordered case identity mismatch')
    if any(not isinstance(c.get('query'),str) or not c['query'].strip() for c in cases):raise ValueError('Missing query')
    return cases
def expected_case_count(profile):
    cases=study_cases(profile)
    return len(cases) if cases is not None else 18

def canonical_case_inputs(cases):
    """Exact JSON types/values/order, independent only of object key ordering."""
    return json.dumps(cases,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)

def validate_case_inputs(profile,supplied,legacy_cases=None):
    """New studies pin all request fields; legacy18 retains common context overlay."""
    original=study_cases(profile)
    if original is not None:
        if canonical_case_inputs(supplied)!=canonical_case_inputs(original):
            raise ValueError('Exact pinned study request objects required; context/metadata changes forbidden')
        return len(original)
    if (not isinstance(legacy_cases,list) or len(supplied)!=18 or len(legacy_cases)!=18
            or [(c['case_id'],c['query']) for c in supplied]!=[(c['case_id'],c['query']) for c in legacy_cases]):
        raise ValueError('Original ordered 18 queries required; only declared common source inputs may differ')
    return 18
def verify_benchmark(profile,benchmark):
    cases=study_cases(profile)
    if cases is None:
        from .freeze_v2_benchmark import verify
        return verify(benchmark,expected_manifest_sha256=profile['benchmark_sha256'])
    p=(ROOT/profile['study_contract']['path']).resolve()
    if Path(benchmark).resolve()!=p.parent or profile['benchmark_sha256']!=sha(p):raise ValueError('New study benchmark binding mismatch')
    return {'case_count':len(cases),'answer_free':True}
