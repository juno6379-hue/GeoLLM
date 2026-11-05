"""Read-only output postprocessor for six fresh scoped production-graph profiles.

Never launches workers, imports production graph, calls a model or connects DB.
The original graph rows remain unchanged. P1 is only the frozen scorer adapter.
"""
import sys
sys.dont_write_bytecode = True
import argparse
import hashlib
import json
import math
import random
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
HERE = Path(__file__).resolve().parent
PROFILES = ('full_p1','without_ontology_enrichment','without_bounded_kg',
            'without_contract_semantics','without_native_validator','without_postvalidation')
DISABLED = dict(zip(PROFILES,(None,'ontology','bounded_kg','qec','validator','post_validation_recovery')))
METRICS = ('semantic_error_AI','schema_structure_error','spatial_oracle_error',
           'runtime_exception_error','evidence_binding_error','claim_support_error_AI',
           'machine_contract_failure','EVQSR_primary','EVQSR_three_valued_sensitivity')
OLD = 'research/marine_geollm_scie/benchmark/gold_v2_immutable_20261101_v1/answer_contracts.jsonl'
NEW = 'research/marine_geollm_scie/benchmark/new20_development_20261104_v1/measurement_contracts.jsonl'
KNOWN_CONTRACT_SHA = '2cc3f04e39bde2cc92d0ea307382aafe419e819da78c2d245b1bcb0e91b1620b'

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def digest(value): return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def read(path): return json.loads(Path(path).read_text(encoding='utf-8'))
def readl(path): return [json.loads(x) for x in Path(path).read_text(encoding='utf-8').splitlines() if x.strip()]
def invert(v): return not v if type(v) is bool else None
def conjunction(values):
    values = list(values)
    if any(v is False for v in values): return False
    return True if values and all(v is True for v in values) else None
def exact_conjunction(values):
    values = list(values)
    return all(values) if values and all(type(v) is bool for v in values) else None

EXTERNAL_SNAPSHOT_ROOTS = tuple(Path(p).resolve() for p in (
    'C:/Marine_GeoLLM_ResearchSnapshots/20261105_rq_complete_v2/probe_v1',
    'C:/Marine_GeoLLM_ResearchSnapshots/20261105_rq_complete_v2/legacy_v2',
    'C:/Marine_GeoLLM_ResearchSnapshots/20261105_rq_complete_v2/new19_v2'))

def safe_path(path, *, snapshot_input=False):
    p = Path(path).resolve()
    permitted = p.is_relative_to(ROOT)
    if snapshot_input:
        permitted = permitted or any(p.is_relative_to(base) for base in EXTERNAL_SNAPSHOT_ROOTS)
    if not permitted or 'holdout' in str(p).lower():
        raise ValueError('Path outside explicit workspace or read-only snapshot allowlist')
    return p

def frozen_dependencies():
    contract = HERE/'classification_contract.json'
    if sha(contract) != KNOWN_CONTRACT_SHA: raise ValueError('Classification contract changed')
    cfg = read(contract)
    pins = {contract:KNOWN_CONTRACT_SHA}
    for name, expected in cfg['input_pins'].items():
        p = safe_path(ROOT/name)
        if sha(p) != expected: raise ValueError('Frozen evaluator/contract changed: '+name)
        pins[p] = expected
    return cfg, pins

def frozen_scorers():
    # These are pure scoring modules; no graph/worker/DB instance is imported.
    from research.marine_geollm_scie.evaluation.v2_results import score_row as legacy
    from research.marine_geollm_scie.runners.report_new20_methods import score_row as new
    from research.marine_geollm_scie.evaluation.v2_observations import normalize
    return legacy, new, normalize

def graph_score(raw, contract, cohort, line_sha, source_hash, scorers=None):
    old_scorer, new_scorer, normalize = scorers or frozen_scorers()
    wrapper = dict(raw, method='P1', repeat=0, raw_artifact_sha256=line_sha)
    # No emitted_answer, source, coordinates, GOLD object, or execution flag added.
    normalization = normalize(wrapper)
    result = (old_scorer(wrapper,contract) if cohort=='legacy18'
              else new_scorer(wrapper,contract,source_hash))
    return result, normalization

def runtime_error(raw):
    if raw.get('status')=='GRAPH_ERROR' or raw.get('error_type'): return True
    observed = raw.get('execution_observation')
    if not isinstance(observed,dict): return None
    if any(e.get('kind')=='sql_failed' for e in observed.get('events',[]) if isinstance(e,dict)): return True
    if raw.get('status')=='GRAPH_RETURNED' and observed.get('observation_complete') is True: return False
    return None

def evidence_checks(score,contract,cohort):
    if cohort=='legacy18':
        names = ['source_binding','coverage_disclosed','comparison_definitions']
        # Explicit null means no object-set Oracle, not a measured empty set.
        # Only enumerate target-specific evidence keys when a mapping exists.
        spatial_gold = contract.get('spatial_gold')
        for target in ({} if spatial_gold is None else spatial_gold):
            names += [target+s for s in ('_source','_evidence','_empty_scope_evidence')]
        checks = score.get('checks',{})
        return {k:checks[k] for k in names if k in checks}
    chosen = {}
    for section,names in [('spatial',['source_scope']),('selected_attribute',['FC_source_hash','FC_definition','FC_owner_binding','FC_absence'])]:
        checks = score.get(section,{}).get('checks',{})
        chosen.update({section+'.'+k:checks[k] for k in names if k in checks})
    return chosen

def expected_hook_metadata():
    # Pin only the documented hook identities, not a new execution implementation.
    return {
      'services.orchestrator.query_normalizer.QueryNormalizer.normalize_with_debug':('ontology','intervention'),
      'services.orchestrator.semantic_slot_binding.bind_semantic_slots':('ontology','intervention'),
      'services.orchestrator.feature_resolver.FeatureResolver.resolve':('ontology','intervention'),
      'services.orchestrator.graph_rag_retriever._walk':('bounded_kg','intervention'),
      'services.validation_agent.agent.validate_graph_paths':('bounded_kg','intervention'),
      'shared.schemas.agent.QueryExecutionContext.merge_slot_patch':('qec','intervention'),
      'services.orchestrator.execution_validator.validate_execution_context':('validator','intervention'),
      'services.orchestrator.execution_validator.is_execution_authorized':('validator','supporting_gate'),
      'services.orchestrator.graph.validate_node':('post_validation_recovery','intervention'),
      'services.orchestrator.graph.verify_output_obligations_node':('post_validation_recovery','intervention'),
    }

def receipt_audit(receipt, profile, cid, expected_hooks=None):
    if not isinstance(receipt,dict): return {'valid':False,'errors':['MISSING_RECEIPT'],'identifiability':'UNMEASURED'}
    errors = []
    if receipt.get('case_id')!=cid or receipt.get('configuration_id')!=profile: errors.append('RECEIPT_IDENTITY')
    rows = receipt.get('module_receipts') or []
    meta = expected_hooks or expected_hook_metadata()
    index = {x.get('hook'):x for x in rows}
    if len(rows)!=len(index) or set(index)!=set(meta): errors.append('HOOK_INVENTORY')
    events = receipt.get('events') or []
    for event in events:
        if (event.get('hook') not in index or event.get('case_id')!=cid
            or event.get('task_id')!=receipt.get('task_id')): errors.append('EVENT_IDENTITY')
        if event.get('action') not in {'BYPASS','ORIGINAL_DISPATCH','ORIGINAL_BODY_ENTERED'}: errors.append('UNKNOWN_HOOK_EVENT')
    reached = False; leak = False
    for hook, (component,role) in meta.items():
        row = index.get(hook)
        if row is None: continue
        enabled = component != DISABLED[profile]
        if row.get('enabled') is not enabled or row.get('component')!=component or row.get('role')!=role: errors.append('HOOK_CONFIGURATION:'+hook)
        counts = {name:sum(e.get('hook')==hook and e.get('action')==action for e in events)
                  for name,action in [('bypass_calls','BYPASS'),('original_body_calls','ORIGINAL_BODY_ENTERED'),('original_dispatch_calls','ORIGINAL_DISPATCH')]}
        if any(row.get(k)!=v for k,v in counts.items()): errors.append('HOOK_COUNT:'+hook)
        status = ('LEAK' if not enabled and counts['original_body_calls'] else
                  'REMOVED_AND_REACHED' if counts['bypass_calls'] else
                  'ACTIVE_AND_REACHED' if counts['original_body_calls'] or counts['original_dispatch_calls'] else 'NOT_REACHED')
        if row.get('status')!=status: errors.append('HOOK_STATUS:'+hook)
        if enabled and counts['bypass_calls']: errors.append('ENABLED_HOOK_BYPASSED:'+hook)
        leak = leak or status=='LEAK'
        reached = reached or (not enabled and role=='intervention' and bool(counts['bypass_calls']))
    expected = ('FULL_REFERENCE' if profile=='full_p1' else 'SCOPED_INTERVENTION_OBSERVED_COUPLING_REQUIRES_REVIEW' if reached else 'NOT_REACHED')
    if receipt.get('disabled_component_reached') is not reached: errors.append('REACH_SUMMARY')
    if receipt.get('intervention_identifiability')!=expected: errors.append('IDENTIFIABILITY_SUMMARY')
    if receipt.get('instrumentation_complete') is not True: errors.append('INSTRUMENTATION_INCOMPLETE')
    if receipt.get('leak_free') is not (not leak): errors.append('LEAK_SUMMARY')
    if leak: errors.append('DISABLED_ORIGINAL_BODY_LEAK')
    if receipt.get('recovery_removal_measured') is not False: errors.append('UNSUPPORTED_RECOVERY_REMOVAL_CLAIM')
    return {'valid':not errors,'errors':sorted(set(errors)),'identifiability':expected,
            'limited_removal':profile!='full_p1','automatic_recovery_removal_measured':False,
            'disabled_component_reached':reached,'hook_count':len(rows),'event_count':len(events)}

def validate_label(label,raw_text,raw_sha,key):
    if label is None: return {}
    if tuple(label.get(k) for k in ('cohort','configuration_id','case_id'))!=key: raise ValueError('AI label identity mismatch')
    if label.get('raw_line_sha256')!=raw_sha: raise ValueError('AI label raw SHA mismatch')
    if label.get('authority')!='AI_REVIEW_ONLY': raise ValueError('Only separately identified AI review allowed')
    vals = {k:label.get(k) for k in ('semantic_correct','plan_valid','evidence_correct')}
    if any(v is not None and type(v) is not bool for v in vals.values()): raise ValueError('AI label must be bool or null')
    if any(type(v) is bool for v in vals.values()):
        witnesses = label.get('witnesses')
        if not isinstance(label.get('reason'),str) or not label['reason'].strip(): raise ValueError('AI reason required')
        if not isinstance(witnesses,list) or not witnesses: raise ValueError('Raw AI witness required')
        if any(not isinstance(w,str) or not w or w not in raw_text for w in witnesses): raise ValueError('AI witness missing from raw')
    return vals

def metric(values):
    values=list(values);known=[v for v in values if type(v) is bool]
    return {'value':sum(known)/len(values) if values and len(known)==len(values) else None,
            'numerator':sum(known),'denominator':len(values),'measured':len(known),'missing':len(values)-len(known),
            'status':'MEASURED' if values and len(known)==len(values) else 'UNDEFINED' if not values else 'UNMEASURED'}

def paired_difference(full,removed,field,*,samples=10000,seed=20261104):
    keys = ['cohort','case_id','input_sha256','contract_sha256','cluster','spatial_eligible']
    if len(full)!=len(removed) or any(any(a[k]!=b[k] for k in keys) for a,b in zip(full,removed)):
        raise ValueError('Paired comparison requires same cohort/input/contract/cluster/order')
    selected = [(a,b) for a,b in zip(full,removed) if field not in {'spatial_oracle_error','EVQSR_primary','EVQSR_three_valued_sensitivity'} or a['spatial_eligible']]
    groups=defaultdict(list)
    for a,b in selected: groups[a['cluster']].append((a['metrics'].get(field),b['metrics'].get(field)))
    values=[v for group in groups.values() for v in group]
    result={'direction':'removed_minus_full','pairs':len(values),'clusters':len(groups),
      'point_difference':None,'ci95':None,'unknown_pairs':sum(type(a) is not bool or type(b) is not bool for a,b in values),
      'known_pairs':sum(type(a) is bool and type(b) is bool for a,b in values),
      'source_or_equivalence_cluster':True,'bootstrap_samples':samples,'seed':seed}
    if not values: result['reason']='NO_ELIGIBLE_PAIRS';return result
    if result['unknown_pairs']: result['reason']='UNKNOWN_FIXED_DENOMINATOR';return result
    result['point_difference']=sum(int(b)-int(a) for a,b in values)/len(values)
    if len(groups)<2: result['reason']='FEWER_THAN_TWO_DEPENDENCY_CLUSTERS';return result
    rng=random.Random(seed);names=list(groups);draws=[]
    for _ in range(samples):
        chosen=[v for _ in names for v in groups[rng.choice(names)]]
        draws.append(sum(int(b)-int(a) for a,b in chosen)/len(chosen))
    draws.sort()
    def quantile(p):
        at=(len(draws)-1)*p;lo=int(at);hi=math.ceil(at)
        return draws[lo]+(draws[hi]-draws[lo])*(at-lo)
    result.update(ci95=[quantile(.025),quantile(.975)],reason='EXPLORATORY_PAIRED_CLUSTER_BOOTSTRAP')
    return result

def classify(raw,score,normalized,contract,cohort,ai):
    eligible=(score.get('execution_correctness_gap_applicable') is True)
    binding=evidence_checks(score,contract,cohort)
    machine=(score.get('all_applicable_checks_pass') if cohort=='legacy18' else
      conjunction(score.get(k,{}).get('correct') for k in ('spatial','missing_geometry','selected_attribute') if score.get(k,{}).get('applicable') is True))
    components={**{k:ai.get(k) for k in ('semantic_correct','plan_valid','evidence_correct')},
      'execution_success':score.get('execution_succeeded') if eligible else None,
      'spatial_correct':score.get('spatial_correctness') if eligible else None}
    metrics={'semantic_error_AI':invert(ai.get('semantic_correct')),
      'schema_structure_error':bool(normalized.get('schema_errors')) if normalized.get('output_available') is True else None,
      'spatial_oracle_error':invert(score.get('spatial_correctness')) if eligible else None,
      'runtime_exception_error':runtime_error(raw),'evidence_binding_error':invert(conjunction(binding.values())),
      'claim_support_error_AI':invert(ai.get('evidence_correct')),'machine_contract_failure':invert(machine),
      'EVQSR_primary':exact_conjunction(components.values()) if eligible else None,
      'EVQSR_three_valued_sensitivity':conjunction(components.values()) if eligible else None}
    return metrics,binding,components

def prepare_observation(raw, contract, cohort, profile, source_hash, line_sha, raw_text, input_case,
                        label=None, scorers=None):
    cid=contract['case_id']
    eligible=(contract.get('measurement_eligibility',{}).get('rq3',{}).get('eligible') is True if cohort=='new19' else
      contract.get('evaluation_stratum')=='IN_SNAPSHOT_SPATIAL' or any(c.get('kind')=='source_bound_set_equality' for c in contract.get('machine_checks',[])))
    base={'cohort':cohort,'configuration_id':profile,'case_id':cid,'repeat':0,
      'input_sha256':digest(input_case) if input_case is not None else None,
      'contract_sha256':digest(contract),'raw_line_sha256':line_sha,
      'cluster':contract.get('dependency_cluster') if cohort=='new19' else contract.get('equivalence_group',cid),
      'semantic_equivalence_group':contract.get('equivalence_group',cid), 'spatial_eligible':eligible,
      'availability':'MISSING_OBSERVATION' if raw is None else 'OBSERVED',
      'metrics':dict.fromkeys(METRICS),'machine_score':None,'errors':[],'AI_label_supplied':label is not None,
      'human_accuracy':None,'scorer_wrapper':'NEW_GRAPH_ROW_AS_P1_FOR_FROZEN_SCORER_ONLY'}
    if raw is None:
        if label: raise ValueError('Cannot label missing observation')
        base['intervention']={'valid':False,'errors':['MISSING_OBSERVATION'],'identifiability':'UNMEASURED'}
        return base
    if raw.get('case_id')!=cid or raw.get('repeat')!=0: raise ValueError('Actual case/repeat mismatch')
    if input_case is None or raw.get('query')!=input_case.get('query') or raw.get('source_case')!=input_case:
        raise ValueError('Actual query/context differs from frozen common input')
    if raw.get('configuration_id')!=profile: raise ValueError('Actual profile mismatch')
    base.update(raw_status=raw.get('status'),raw_error_type=raw.get('error_type'),
      intervention=receipt_audit(raw.get('ablation_receipt'),profile,cid))
    ai=validate_label(label,raw_text,line_sha,(cohort,profile,cid))
    try:
        score,normalized=graph_score(raw,contract,cohort,line_sha,source_hash,scorers)
        metrics,binding,components=classify(raw,score,normalized,contract,cohort,ai)
        base.update(machine_score=score,metrics=metrics,evidence_machine_checks=binding,EVQSR_components=components,
                    schema_errors=normalized.get('schema_errors',[]),output_available=normalized.get('output_available'))
    except Exception as exc:
        # An evaluation failure is not a model runtime exception or score zero.
        base['errors'].append({'type':'FROZEN_SCORER_OR_PROJECTION_EXCEPTION','exception_type':type(exc).__name__,'message':str(exc)})
        base['metrics']['runtime_exception_error']=runtime_error(raw)
    return base

def paired_report(rows):
    batches={p:[r for r in rows if r['configuration_id']==p] for p in PROFILES}
    summaries={}
    from research.marine_geollm_scie.evaluation.execution_reliability_v1 import summarize_execution
    for p,batch in batches.items():
        metrics={k:metric(r['metrics'][k] for r in batch if k not in {'spatial_oracle_error','EVQSR_primary','EVQSR_three_valued_sensitivity'} or r['spatial_eligible']) for k in METRICS}
        execution=[]
        for r in batch:
            s=r.get('machine_score') or {}
            execution.append({'case_id':r['case_id'],'repeat_id':0,'equivalence_group':r['cluster'],
              'eligible':r['spatial_eligible'],'execution_success':s.get('execution_succeeded'),'spatial_correct':s.get('spatial_correctness')})
        summaries[p]={'observations':len(batch),'raw_observed':sum(r['availability']=='OBSERVED' for r in batch),
          'metrics':metrics,'execution':summarize_execution(execution),
          'intervention_identifiability':dict(Counter(r['intervention']['identifiability'] for r in batch)),
          'invalid_receipts':sum(not r['intervention']['valid'] for r in batch),
          'scorer_exceptions':sum(bool(r['errors']) for r in batch),'AI_labelled':sum(r['AI_label_supplied'] for r in batch)}
    paired={p:{k:paired_difference(batches['full_p1'],batches[p],k) for k in METRICS} for p in PROFILES[1:]}
    return {'profiles':summaries,'paired_removed_minus_full':paired,'causal_contribution_established':False,
            'single_repeat_not_reliability_of_repeated_runs':True,'different_cohorts_pooled':False}

def run(master,output,labels=None,cohorts=('legacy18','new19')):
    cfg,pins=frozen_dependencies()
    master=safe_path(master);output=safe_path(output)
    if not output.is_relative_to(HERE) or output.exists(): raise ValueError('Fresh output child of ablation_measurement_v2 required')
    label_index={}
    if labels:
        lp=safe_path(labels);pins[lp]=sha(lp)
        for label in readl(lp):
            key=tuple(label.get(k) for k in ('cohort','configuration_id','case_id'))
            if key in label_index: raise ValueError('Duplicate AI label')
            label_index[key]=label
    used_labels=set();allrows=[];audits={};contracts_by={}
    def tracked(p, *, snapshot_input=False):
        p=safe_path(p,snapshot_input=snapshot_input);pins[p]=sha(p);return read(p)
    for cohort in cohorts:
        contracts=readl(ROOT/(OLD if cohort=='legacy18' else NEW))
        if cohort=='new19': contracts=[c for c in contracts if c['case_id']!='P09B']
        contracts_by[cohort]=contracts
        root=master/('ablation_'+cohort);manifest_path=root/'manifest.json'
        manifest=tracked(manifest_path) if manifest_path.exists() else None
        audit={'manifest_available':manifest is not None,'errors':[],'profiles':{},'scoring_source':cfg['scorers'][cohort]}
        input_path=master/cohort/'profiles/common_inputs.jsonl'
        inputs=[]
        if input_path.exists():
            pins[input_path]=sha(input_path);inputs=readl(input_path)
            expected=[c['case_id'] for c in contracts]
            if set(x['case_id'] for x in inputs)!=set(expected) or len(inputs)!=len(expected): raise ValueError('Exact common input cohort required')
            by={c['case_id']:c for c in contracts};contracts=[by[x['case_id']] for x in inputs]
        inputs_by={x['case_id']:x for x in inputs}
        expected_ids=[c['case_id'] for c in contracts]
        if manifest:
            if manifest.get('case_ids')!=expected_ids: audit['errors'].append('MANIFEST_CASE_ORDER')
            if manifest.get('observations_expected')!=len(contracts)*6: audit['errors'].append('MANIFEST_COUNT')
            if manifest.get('status')!='COLLECTED_PENDING_PAIRED_EVALUATION': audit['errors'].append('COLLECTION_NOT_COMPLETE')
            if not input_path.exists() or manifest.get('frozen',{}).get('benchmark_sha256')!=sha(input_path): audit['errors'].append('BENCHMARK_HASH')
            base_path=master/cohort/'profiles/model_profile.json'
            if not base_path.exists() or manifest.get('base_profile_sha256')!=sha(base_path): audit['errors'].append('BASE_PROFILE_HASH')
            else: tracked(base_path)
            snapshot_path=safe_path(manifest['snapshot'],snapshot_input=True)
            snapshot=tracked(snapshot_path,snapshot_input=True)
            if sha(snapshot_path)!=manifest.get('frozen',{}).get('snapshot_sha256'): audit['errors'].append('SNAPSHOT_HASH')
            if manifest.get('reuse_previous_observations') is not False: audit['errors'].append('FRESH_OBSERVATION_POLICY')
        common_sources=None;common_frozen=None
        for profile in PROFILES:
            folder=root/profile;raw_path=folder/'production_rows.jsonl';gm_path=folder/'model_graph_manifest.json'
            pa={'errors':[],'observed_rows':0};audit['profiles'][profile]=pa
            profile_path=root/(profile+'.json');profile_data={};source_hash=None
            if profile_path.exists():
                profile_data=tracked(profile_path)
                expected=(manifest or {}).get('profiles',{}).get(profile,{})
                if expected.get('sha256')!=sha(profile_path): pa['errors'].append('PROFILE_HASH')
                base_path=master/cohort/'profiles/model_profile.json'
                if base_path.exists() and {k:v for k,v in profile_data.items() if k!='ablation'}!=read(base_path):pa['errors'].append('NON_ABLATION_PROFILE_DRIFT')
                source_hash=profile_data.get('coverage',{}).get('s101',{}).get('source_sha256')
                frozen={k:profile_data.get('ablation',{}).get(k) for k in (manifest or {}).get('frozen',{})}
                if frozen!=(manifest or {}).get('frozen'):pa['errors'].append('PROFILE_FROZEN_BINDING')
                modules=profile_data.get('ablation',{}).get('modules',{})
                if profile_data.get('ablation',{}).get('configuration_id')!=profile or any(modules.get(k) is not (k!=DISABLED[profile]) for k in set(DISABLED.values())-{None}):pa['errors'].append('PROFILE_MODULE_CONFIGURATION')
                if (profile_data.get('model_digests') or {}).get('qwen2.5:1.5b')!=(manifest or {}).get('frozen',{}).get('model_digest'):pa['errors'].append('MODEL_DIGEST_BINDING')
                if common_frozen is None:common_frozen=frozen
                elif frozen!=common_frozen:pa['errors'].append('CROSS_PROFILE_FROZEN_MISMATCH')
            if gm_path.exists():
                gm=tracked(gm_path)
                if gm.get('profile_sha256')!=pins.get(profile_path):pa['errors'].append('GRAPH_PROFILE_HASH')
                if gm.get('benchmark_sha256')!=(manifest or {}).get('frozen',{}).get('benchmark_sha256'):pa['errors'].append('GRAPH_BENCHMARK_HASH')
                if gm.get('snapshot_manifest_sha256')!=(manifest or {}).get('frozen',{}).get('snapshot_sha256'):pa['errors'].append('GRAPH_SNAPSHOT_HASH')
                if gm.get('model_profile')!=profile_data:pa['errors'].append('GRAPH_MODEL_PROFILE')
                if gm.get('worker_status')!='EXECUTION_OBSERVED' or gm.get('source_unchanged_after') is not True:pa['errors'].append('GRAPH_COMPLETION_OR_SOURCE_CHANGE')
                sources=gm.get('source_hashes')
                if not sources:pa['errors'].append('NO_GRAPH_SOURCE_PINS')
                elif common_sources is None:common_sources=sources
                elif common_sources!=sources:pa['errors'].append('CROSS_PROFILE_SOURCE_MISMATCH')
                for name,expected_sha in (sources or {}).items():
                    source=safe_path(ROOT/name)
                    if source not in pins:pins[source]=sha(source)
                    if pins[source]!=expected_sha:pa['errors'].append('CURRENT_SOURCE_HASH:'+name)
            else:pa['errors'].append('MISSING_GRAPH_MANIFEST')
            raw_by={}
            if raw_path.exists():
                pins[raw_path]=sha(raw_path);pa['raw_file_sha256']=sha(raw_path)
                for number,line in enumerate(raw_path.read_bytes().splitlines(),1):
                    if not line.strip():continue
                    row=json.loads(line);cid=row.get('case_id')
                    if cid in raw_by or cid not in expected_ids:raise ValueError('Unexpected or duplicated graph case')
                    raw_by[cid]=(row,hashlib.sha256(line).hexdigest(),line.decode('utf-8'),number)
                pa['observed_rows']=len(raw_by)
                if list(raw_by)!=expected_ids[:len(raw_by)]:pa['errors'].append('RAW_ORDER')
                complete = next((x for x in (manifest or {}).get('completed_profiles',[]) if x.get('configuration_id')==profile),None)
                if complete and (complete.get('raw_sha256')!=sha(raw_path) or complete.get('graph_manifest_sha256')!=sha(gm_path)):pa['errors'].append('COMPLETED_PROFILE_RAW_HASH')
            if len(raw_by)!=len(contracts):pa['errors'].append('MISSING_RAW_ROWS')
            for contract in contracts:
                cid=contract['case_id'];raw,line_sha,raw_text,line_no=raw_by.get(cid,(None,None,None,None))
                key=(cohort,profile,cid);label=label_index.get(key)
                if label is not None:used_labels.add(key)
                row=prepare_observation(raw,contract,cohort,profile,source_hash,line_sha,raw_text,inputs_by.get(cid),label)
                row.update(raw_path=str(raw_path),raw_file_sha256=pins.get(raw_path),raw_line_number=line_no)
                allrows.append(row)
        audits[cohort]=audit
    if set(label_index)!=used_labels:raise ValueError('Unused or foreign AI labels')
    summaries={c:paired_report([r for r in allrows if r['cohort']==c]) for c in cohorts}
    complete=(all(a['manifest_available'] and not a['errors'] and all(not p['errors'] for p in a['profiles'].values()) for a in audits.values())
       and all(r['availability']=='OBSERVED' and r['intervention']['valid'] and not r['errors'] for r in allrows))
    for path,expected in pins.items():
        if sha(path)!=expected:raise ValueError('Input changed during postprocessing: '+str(path))
    summary={'version':cfg['version'],'generated_at_utc':datetime.now(timezone.utc).isoformat(),'expected_rows':sum(cfg['cohorts'][c]*6 for c in cohorts),
      'raw_observed':sum(r['availability']=='OBSERVED' for r in allrows),'completion_gate':complete,
      'scientific_completion':False,'human_semantic_accuracy':None,'holdout_accessed':False,
      'source_api_db_calls':0,'cohorts':summaries,'input_audits':audits,
      'limitations':['Limited scoped interventions, not complete architecture removals.',
        'NOT_REACHED does not identify removal effect; residual common floor and coupling remain.',
        'Runtime false means no instrumented exception, not absence of all runtime faults.',
        'Machine evidence binding is not claim support or independent human semantic accuracy.',
        'Primary EVQSR preserves unknown components; three-valued sensitivity is separately named.',
        'Single source cluster cannot support a cluster confidence interval.',
        'Fresh raw graph observations are wrapped as P1 only for exact frozen scoring, never old-result reuse.',
        'No automatic production recovery loop: without_postvalidation is not full recovery removal.']}
    output.mkdir(parents=True,exist_ok=False)
    (output/'scores.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in allrows),encoding='utf-8')
    (output/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    def fmt(m): return ('미측정' if m['value'] is None else f"{m['value']:.4f}")+f" ({m['numerator']}/{m['denominator']}; 미측정 {m['missing']})"
    lines=['# Table 13 — 제한된 모듈 제거 비교','',f"새 원본 {summary['raw_observed']}/{summary['expected_rows']}, 수집·무결성 gate={complete}.",
      '의미 오류·주장 근거는 별도 AI 판정이며, 기계 검사와 독립 인간 정확도로 합치지 않는다. 미측정은 0%가 아니다.','']
    for c,group in summaries.items():
        lines += ['## '+c,'','|프로필|의미 오류(AI)|출력구조 오류|공간 Oracle 오류|관측 예외|근거 연결 오류|EVQSR|NOT_REACHED|',
                  '|---|---:|---:|---:|---:|---:|---:|---:|']
        for p,s in group['profiles'].items():
            keys=('semantic_error_AI','schema_structure_error','spatial_oracle_error','runtime_exception_error','evidence_binding_error','EVQSR_primary')
            lines.append('|'+p+'|'+'|'.join(fmt(s['metrics'][k]) for k in keys)+'|'+str(s['intervention_identifiability'].get('NOT_REACHED',0))+'|')
        lines += ['','동일 문항·입력 쌍 차이와 source/equivalence cluster 95% CI는 summary.json의 paired_removed_minus_full에 보존한다.',
          '미측정 포함 고정 분모의 CI는 null이며, 단일 의존군 CI도 null이다. 모든 실패·누락 행은 scores.jsonl에 남긴다.','']
    lines += ['## 해석 제한','',*['- '+x for x in summary['limitations']]]
    (output/'Table13_KR.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    generated={name:sha(output/name) for name in ('scores.jsonl','summary.json','Table13_KR.md')}
    (output/'manifest.json').write_text(json.dumps({'contract_sha256':KNOWN_CONTRACT_SHA,'script_sha256':sha(__file__),
      'input_hashes':{str(p):v for p,v in pins.items()},'output_hashes':generated,'inputs_unchanged_after':True},ensure_ascii=False,indent=2),encoding='utf-8')
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',required=True);p.add_argument('--output',required=True);p.add_argument('--labels')
    p.add_argument('--cohort',action='append',choices=['legacy18','new19'])
    a=p.parse_args();s=run(a.run,a.output,a.labels,tuple(a.cohort) if a.cohort else ('legacy18','new19'))
    print(json.dumps({k:s[k] for k in ('expected_rows','raw_observed','completion_gate')}))
