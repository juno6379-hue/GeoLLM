"""File-only, explicitly bound Table 9--14 preview/final assembler.

No evaluator, model, database, source discovery, or current-run guessing occurs here.
Final requires root-approved bindings and actual-count receipts for every cohort.
"""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RUN_ID = '20261105_rq_complete_k1_v2'
RUN_ROOT = ROOT / 'research/marine_geollm_scie/runs' / RUN_ID
OUTPUT_ROOT = ROOT / 'outputs/rq_complete_20261105_v2'
SNAPSHOT_ROOTS = tuple(Path('C:/Marine_GeoLLM_ResearchSnapshots/20261105_rq_complete_v2') / name for name in ('probe_v1','legacy_v2','new19_v2'))
ANNOTATIONS = {'legacy18':36, 'new19':38, 'appendix16':32}

METHODS = ['B0', 'B1', 'B2', 'B3', 'B4', 'P0', 'H', 'P1']
PROFILES = ['full_p1', 'without_ontology_enrichment', 'without_bounded_kg',
            'without_contract_semantics', 'without_native_validator', 'without_postvalidation']
EXPECTED = {'legacy18': 144, 'new19': 152, 'appendix16': 32, 'expanded_faults': 207, 'ablation': 222}
FAULTS = ['unit', 'geometry', 'crs', 'source', 'numeric', 'wrong_feature',
          'semantic_expansion', 'semantic_distance', 'wrong_valid_attribute',
          'evidence_mismatch', 'semantic_ambiguity']
BROAD_MAPPING = {
    'semantic ambiguity/expansion': ['wrong_feature', 'semantic_expansion', 'semantic_distance', 'semantic_ambiguity'],
    'schema/attribute': ['wrong_valid_attribute'],
    'geometry/CRS/unit': ['geometry', 'crs', 'unit', 'numeric'],
    'runtime/data/tool': ['source'], 'evidence/provenance': ['evidence_mismatch']}
REQUIRED = ['legacy18.manifest', 'legacy18.rq1', 'legacy18.rq3', 'legacy18.rq5', 'faults',
            'new19.manifest', 'new19.rq1', 'new19.rq3', 'new19.rq5',
            'appendix16.manifest', 'appendix16.rq1', 'ablation.manifest', 'ablation.summary', 'initialization.summary']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def safe_path(value, *, output=False):
    p = Path(value).resolve()
    roots = (RUN_ROOT.resolve(), OUTPUT_ROOT.resolve())
    if not output:
        roots += tuple(x.resolve() for x in SNAPSHOT_ROOTS)
    if 'holdout' in str(p).casefold() or not any(p.is_relative_to(base) for base in roots):
        raise ValueError('Excluded or non-v2 artifact path')
    return p


def load_bindings(path):
    p = safe_path(path)
    b = json.loads(p.read_text(encoding='utf-8-sig'))
    if b.get('run_id') != RUN_ID or Path(b.get('run_root','')).resolve() != RUN_ROOT.resolve():
        raise ValueError('Exact new v2 run identity required')
    docs, pins = {}, {}
    for role, spec in b['artifacts'].items():
        if spec.get('status') == 'PENDING':
            if spec.get('path') or spec.get('sha256') or spec.get('json_pointer'):
                raise ValueError('Pending role must not bind partial raw: ' + role)
            continue
        q = safe_path(spec['path'])
        digest = sha(q)
        if digest != spec['sha256']:
            raise ValueError('Artifact hash mismatch: ' + role)
        whole = json.loads(q.read_text(encoding='utf-8-sig'))
        root_pointer = spec.get('json_pointer', '')
        if not isinstance(root_pointer, str) or (root_pointer and not root_pointer.startswith('/')):
            raise ValueError('Artifact JSON pointer must be explicit absolute pointer: ' + role)
        if (role.startswith('legacy18.') or role == 'faults') and root_pointer:
            raise ValueError('Legacy report root cannot be changed: ' + role)
        docs[role] = lookup(whole, root_pointer)
        pins[role] = {'path': str(q), 'sha256': digest, 'json_root_pointer': root_pointer}
    return b, docs, pins


def gate_final(b, docs):
    approval = b.get('approval', {})
    if b.get('run_id') != RUN_ID:
        raise ValueError('Final run identity mismatch')
    if approval.get('approved') is not True or approval.get('authority') != 'ROOT_REVIEWED_ARTIFACT_BINDINGS':
        raise ValueError('Final requires root-reviewed actual artifact binding approval')
    missing = sorted(set(REQUIRED) - set(docs))
    if missing:
        raise ValueError('Final artifacts pending: ' + ', '.join(missing))
    for cohort, count in EXPECTED.items():
        rec = b.get('completion_receipts', {}).get(cohort, {})
        role, pointer = rec.get('artifact_role'), rec.get('json_pointer')
        if role not in docs or pointer is None:
            raise ValueError('Missing actual completion receipt: ' + cohort)
        actual = lookup(docs[role], pointer)
        if (not isinstance(actual, dict) or actual.get('complete') is not True or actual.get('actual_observations') != count
            or actual.get('run_id') != RUN_ID or actual.get('raw_hashes_verified') is not True):
            raise ValueError('Actual completion/count gate failed: ' + cohort)
    if docs['ablation.summary'].get('completion_gate') is not True:
        raise ValueError('Ablation receipt gate failed')
    if docs['initialization.summary'].get('complete') is not True or docs['initialization.summary'].get('audited_graphs') != 14:
        raise ValueError('Initialization accounting incomplete')
    if docs['initialization.summary'].get('run_id') != RUN_ID:
        raise ValueError('Initialization run identity mismatch')
    annotation_pins = {}
    for cohort, count in ANNOTATIONS.items():
        ref = b.get('annotation_receipts', {}).get(cohort, {})
        role, pointer = ref.get('artifact_role'), ref.get('json_pointer')
        if role not in docs or pointer is None:
            raise ValueError('Missing new annotation receipt: ' + cohort)
        rec = lookup(docs[role], pointer)
        if (rec.get('run_id') != RUN_ID or rec.get('complete') is not True
            or rec.get('review_count') != count or rec.get('raw_files_verified') != count
            or rec.get('witnesses_verified') is not True or rec.get('old_reviews_reused') is not False):
            raise ValueError('New annotation completeness gate failed: ' + cohort)
        annotation_path = safe_path(rec.get('reviews_path', ''))
        expected_sha = rec.get('reviews_sha256')
        if not isinstance(expected_sha, str) or len(expected_sha) != 64 or sha(annotation_path) != expected_sha:
            raise ValueError('New annotation SHA gate failed: ' + cohort)
        annotation_pins['annotation_raw.'+cohort] = {'path':str(annotation_path),'sha256':expected_sha,'json_root_pointer':''}
    return annotation_pins


def verify_legacy_bundle(docs, pins):
    manifest = docs.get('legacy18.manifest')
    if manifest is None:
        raise ValueError('Completed legacy manifest required')
    if (manifest.get('status') != 'DEVELOPMENT_K1_MEASUREMENT_COMPLETE' or
        manifest.get('base_observations') != 144 or manifest.get('fault_observations') != 207 or
        manifest.get('spatial_fault_diagnostics') != 8):
        raise ValueError('Legacy completion/count gate failed')
    base = Path(pins['legacy18.manifest']['path']).parent
    for role in ['legacy18.rq1', 'legacy18.rq3', 'legacy18.rq5', 'faults']:
        path = Path(pins[role]['path'])
        try:
            relative = path.relative_to(base).as_posix()
        except ValueError as exc:
            raise ValueError('Mixed legacy report bundle: ' + role) from exc
        if manifest['report_files'].get(relative) != pins[role]['sha256']:
            raise ValueError('Legacy manifest binding mismatch: ' + role)


def verify_new_bundle(docs, pins):
    if 'new19.manifest' not in docs:
        return
    manifest = docs['new19.manifest']
    summary = docs.get('new19.rq3', {})
    if manifest.get('raw_files_verified') != 152 or summary.get('observed_rows') != 152 or summary.get('expected_rows') != 152:
        raise ValueError('New19 actual row count failed')
    gate = summary.get('completion_gate', {})
    if not isinstance(gate, dict) or gate.get('observation_comparison_complete') is not True or gate.get('errors') != []:
        raise ValueError('New19 observation completion gate failed')
    base = Path(pins['new19.manifest']['path']).parent
    for role, pointer in [('new19.rq3', ''), ('new19.rq5', '/rq5')]:
        pin = pins[role]
        if Path(pin['path']) != base/'summary.json' or pin.get('json_root_pointer','') != pointer:
            raise ValueError('New19 summary binding location mismatch')
        if manifest['report_files'].get('summary.json') != pin['sha256']:
            raise ValueError('New19 summary binding hash mismatch')


def spatial_field_names(cohort):
    return {'ESR':'ESR', 'raw':'raw_spatial_correctness',
            'joint':'SCR_joint' if cohort == 'new19' else 'Spatial_Correct',
            'CGE':'CGE', 'SSFR':'SSFR', 'gap':'execution_correctness_gap',
            'EVQSR':'evqsr' if cohort == 'new19' else 'EVQSR'}


def lookup(doc, pointer):
    out = doc
    if pointer:
        for part in pointer.lstrip('/').split('/'):
            part = part.replace('~1', '/').replace('~0', '~')
            out = out[int(part)] if isinstance(out, list) else out[part]
    return out


def esc(s):
    return str(s).replace('~', '~0').replace('/', '~1')


class Cells:
    def __init__(self, docs, pins):
        self.docs, self.pins, self.fields = docs, pins, []

    def get(self, role, pointer):
        if role not in self.docs:
            return {'value': None, 'status': 'PENDING_ARTIFACT', 'artifact_role': role, 'json_pointer': pointer}
        value = lookup(self.docs[role], pointer)
        source = dict(self.pins[role], artifact_role=role, json_pointer=self.pins[role].get('json_root_pointer', '') + pointer)
        self.fields.append(source)
        return {'value': value, 'status': 'BOUND', 'source': source}


def build_tables(docs, pins):
    c = Cells(docs, pins)
    tables = {str(n): [] for n in range(9, 15)}
    for cohort in ['legacy18', 'new19', 'appendix16']:
        role = cohort + '.rq1'
        if role not in docs:
            tables['9'].append({'cohort': cohort, 'status': 'PENDING', 'conditions': []})
        else:
            conditions = []
            for cond, row in docs[role].items():
                if not isinstance(row, dict) or 'cases' not in row:
                    raise ValueError('RQ1 adapter expects frozen condition-comparison object: ' + role)
                conditions.append({'condition': cond, 'metrics': c.get(role, '/' + esc(cond))})
            tables['9'].append({'cohort': cohort, 'status': 'BOUND', 'conditions': conditions})
    if 'faults' in docs:
        for method in ['B4', 'P0', 'H']:
            for kind in FAULTS + ['OVERALL']:
                q = '/rq2_target_codes/' + method
                if kind != 'OVERALL':
                    q += '/by_error_type/' + kind
                tables['10'].append({'cohort': 'controlled_faults', 'method': method, 'error_type': kind,
                    'detection': c.get('faults', q),
                    'false_ready': c.get('faults', '/overall_by_method/' + method + '/false_ready') if kind == 'OVERALL' else c.get('faults', '/by_method_error_type/' + method + '|' + kind + '/false_ready'),
                    'false_block': c.get('faults', '/rq2_target_codes/' + method + '/unique_clean_false_block') if kind == 'OVERALL' else c.get('faults', '/by_method_error_type/' + method + '|' + kind + '/false_block')})
                base = '/overall_by_method/' + method if kind == 'OVERALL' else '/by_method_error_type/' + method + '|' + kind
                tables['12'].append({'cohort': 'controlled_faults', 'method': method, 'error_type': kind,
                    'recovery': c.get('faults', base),
                    'explicit': c.get('faults', '/rq4_detailed_metrics/' + method) if kind == 'OVERALL' else c.get('faults', base + '/explicit_recovery_measurement')})
    for cohort in ['legacy18', 'new19']:
        for method in METHODS:
            tables['11'].append({'cohort': cohort, 'method': method, 'metrics': c.get(cohort + '.rq3', '/methods/' + method),
                'display_fields': {name: c.get(cohort + '.rq3', '/methods/' + method + '/' + key) for name,key in spatial_field_names(cohort).items()}})
            tables['14'].append({'cohort': cohort, 'method': method, 'cost_reliability': c.get(cohort + '.rq5', '/methods/' + method),
                                 'spatial': c.get(cohort + '.rq3', '/methods/' + method),
                                 'joint_spatial': c.get(cohort + '.rq3', '/methods/' + method + '/' + spatial_field_names(cohort)['joint'])})
        for profile in PROFILES:
            tables['13'].append({'cohort': cohort, 'profile': profile,
                'metrics': c.get('ablation.summary', '/cohorts/' + cohort + '/profiles/' + profile)})
    extras = {}
    for cohort in ['legacy18', 'new19']:
        if cohort + '.rq3' in docs:
            extras[cohort + '_rq3_paired'] = c.get(cohort + '.rq3', '/paired_comparisons')
        if cohort + '.rq5' in docs:
            role = cohort + '.rq5'
            extras[cohort + '_physical_shared_cost'] = {key: c.get(role, '/event_ledger/' + key) for key in
                ['unique_observed_model_calls', 'observed_sql_submissions', 'complete', 'physical_total', 'standalone_model_costs', 'allocated_model_costs', 'policy']}
    if 'faults' in docs:
        extras['rq2_paired'] = c.get('faults', '/rq2_paired_cluster_comparison')
        extras['safe_abstention'] = c.get('faults', '/safe_abstention')
    for role in ['supplement.rq2_positive_audit', 'supplement.same_source_scope', 'design_scope_receipt', 'initialization.summary', 'query_embedding_audit', 'new19_query_embedding_audit', 'supplement.p09b_actual_B3_prerequisite', 'new19.rq1_status', 'appendix16.rq1_status']:
        if role in docs:
            extras[role] = c.get(role, '')
    if 'ablation.summary' in docs:
        for cohort in ['legacy18', 'new19']:
            extras[cohort + '_ablation_paired_cluster_CI'] = c.get('ablation.summary', '/cohorts/' + cohort + '/paired_removed_minus_full')
    if 'supplement.rq5_AI_policy' in docs:
        extras['supplement.rq5_AI_policy'] = {key: c.get('supplement.rq5_AI_policy', '/' + key)
            for key in ['methods', 'limitations']}
    if 'supplement.ai144_corrected_labels' in docs:
        role = 'supplement.ai144_corrected_labels'
        envelope = docs[role]
        rows = envelope['rows']
        if len(rows) != 144 or len({(r['case_id'], r['method']) for r in rows}) != 144:
            raise ValueError('AI144 exact unique cohort required')
        if envelope.get('human_review_complete') is not False or any(r.get('human_approval') is not False for r in rows):
            raise ValueError('AI label authority mismatch')
        summary = {}
        for method in METHODS:
            subset = [(i, r) for i, r in enumerate(rows) if r['method'] == method]
            if len(subset) != 18:
                raise ValueError('AI per-method count mismatch')
            summary[method] = {}
            for field in ['semantic_correct', 'mandatory_task_complete', 'evidence_correct', 'no_unsupported_claims']:
                values = [c.get(role, f'/rows/{i}/{field}')['value'] for i, _ in subset]
                summary[method][field] = count_bools(values)
            eligible = [(i, r) for i, r in subset if r.get('query_executable_gold') is True]
            values = [c.get(role, f'/rows/{i}/availability_failure')['value'] for i, _ in eligible]
            summary[method]['query_availability_failure'] = count_bools(values)
            summary[method]['query_executable_membership_unknown'] = sum(type(r.get('query_executable_gold')) is not bool for _, r in subset)
        extras['supplement.AI144_count_summary'] = {'source': pins[role], 'groups': summary,
            'scope': 'AI_POSTHOC_OUTPUT_REVIEW_NOT_INDEPENDENT_HUMAN_ACCURACY'}
    if 'supplement.corrected_plan_subjects' in docs:
        role = 'supplement.corrected_plan_subjects'
        if 'supplement.ai144_corrected_labels' not in pins or docs[role]['judgments_all144_sha256'] != pins['supplement.ai144_corrected_labels']['sha256']:
            raise ValueError('Corrected plan subject/labels binding mismatch')
        extras[role] = c.get(role, '')
    if 'supplement.strong_kleene' in docs:
        extras['supplement.strong_kleene'] = c.get('supplement.strong_kleene', '/summary')
    if 'supplement.new19_AI_labels' in docs:
        role = 'supplement.new19_AI_labels'
        envelope = docs[role]
        authority = docs.get('supplement.new19_AI_authority', {})
        if authority.get('human_review_complete') is not False or authority.get('observations') != 152:
            raise ValueError('New19 AI provenance authority missing')
        for linked_role in ['supplement.new19_AI_labels', 'new19.manifest']:
            linked = pins[linked_role]
            if authority.get('source_pins', {}).get(linked['path']) != linked['sha256']:
                raise ValueError('New19 AI provenance pin mismatch')
        rows = envelope['rows']
        if len(rows) != 152 or len({(r['case_id'], r['method']) for r in rows}) != 152:
            raise ValueError('New19 AI exact unique cohort required')
        if envelope.get('human_review_complete') is not False or any(r.get('human_approval') is not False for r in rows):
            raise ValueError('New19 AI authority mismatch')
        groups = {}
        for method in METHODS:
            subset = [(i,r) for i,r in enumerate(rows) if r['method'] == method]
            if len(subset) != 19:
                raise ValueError('New19 AI method count mismatch')
            groups[method] = {field:count_bools([c.get(role,f'/rows/{i}/{field}')['value'] for i,_ in subset])
                for field in ['semantic_correct','mandatory_task_complete','evidence_correct','no_unsupported_claims']}
        extras['supplement.new19_AI_counts'] = {'source':pins[role], 'groups':groups}
    for role in ['supplement.new19_AI_authority','supplement.new19_AI_rq5','supplement.new19_AI_three_valued']:
        if role in docs:
            extras[role] = c.get(role, '')
    for cohort in ['new19','appendix16']:
        role='supplement.'+cohort+'_surface_sensitivity'
        if role in docs:
            value=docs[role]
            if value.get('human_review_complete') is not False or value.get('status')!='POSTHOC_EXPLICIT_SURFACE_SENSITIVITY_NOT_PRIMARY':
                raise ValueError('Surface sensitivity authority mismatch')
            if value['variants']['PRIMARY_REPRODUCTION']['overall']!=docs[cohort+'.rq1']['OVERALL']:
                raise ValueError('Sensitivity primary reproduction mismatch')
            extras[role]=c.get(role,'')
    return tables, extras, c.fields


def count_bools(values):
    return {'N': len(values), 'true': sum(x is True for x in values), 'false': sum(x is False for x in values),
            'unknown': sum(type(x) is not bool for x in values), 'assessed': sum(type(x) is bool for x in values)}


def count_label(v):
    return f"True {v['true']}/{v['N']}; False {v['false']}; 판정 {v['assessed']}; Unknown {v['unknown']}"


def observed_distribution(distribution, statistic):
    if not distribution:
        return '미측정 (artifact 대기)'
    return f"{fmt(distribution.get(statistic))} [측정 {distribution.get('measured', '?')}; 미측정 {distribution.get('missing', '?')}]"


def fmt(value):
    if value is None:
        return '미측정'
    if isinstance(value, dict):
        if 'value' in value:
            body = fmt(value['value'])
            if 'denominator' in value:
                if value['value'] is None:
                    if value['denominator'] == 0:
                        body = '산출 불가: 분모 0'
                    elif value.get('missing', 0) > 0:
                        body = '전체율 미확정: 판정 불명 포함'
                    else:
                        body = '판정/산출값 미제공'
                numerator = value.get('numerator', value.get('true_count'))
                if numerator is not None:
                    body = f"확인된 사건 {numerator}/{value['denominator']}; 전체율 " + ('미확정' if value['value'] is None else fmt(value['value']))
                body += f" (N={value['denominator']}; 판정={value.get('measured', '?')}; 불명={value.get('missing', '?')})"
            return body
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, float):
        return f'{value:.6f}'
    if isinstance(value, list):
        return '[' + ', '.join(fmt(x) for x in value) + ']'
    return str(value)


def md_table(headers, rows):
    return '\n'.join(['| ' + ' | '.join(headers) + ' |', '| ' + ' | '.join(['---'] * len(headers)) + ' |'] +
        ['| ' + ' | '.join(fmt(x).replace('|', '\\|').replace('\n', ' ') for x in row) + ' |' for row in rows])


def add_verified_count(metric, audit_metric):
    """Display raw-audited positive count without changing frozen value/missing."""
    if audit_metric is None:
        return metric
    if 'proven_positive_count' in audit_metric:
        count = audit_metric['proven_positive_count']
        denominator = audit_metric['total_attempts']
        missing = audit_metric['unmeasured_count']
        measured = denominator - missing
    else:
        count = audit_metric.get('numerator')
        denominator, measured, missing = (audit_metric.get(k) for k in ['denominator', 'measured', 'missing'])
        if audit_metric.get('value') != metric.get('value'):
            raise ValueError('Audit rate differs from frozen primary')
    if (denominator, measured, missing) != tuple(metric.get(k) for k in ['denominator', 'measured', 'missing']):
        raise ValueError('Audit denominator differs from frozen primary')
    return dict(metric, numerator=count, count_source='supplement.rq2_positive_audit; frozen primary value preserved')


def render(tables, extras, mode):
    audit = extras.get('supplement.rq2_positive_audit', {}).get('value')
    out = ['# 논문 Table 9–14 통합 ' + ('미리보기' if mode == 'preview' else '실측 보고서'),
        '기존 18문항, 신규 19문항, 표현 부록 16문항은 별도 모집단입니다. 표의 미측정은 0점이 아닙니다. '
        'GOLD 승인 기록과 이번 답안의 AI 원문 검토·기계 채점은 구분합니다. 독립 인간 답안 정확도 완료를 주장하지 않습니다.',
        '승인 범위: 기존 18문항은 기존 GOLD 승인 기록을 적용합니다. 신규 19문항과 표현 부록 16문항은 AI 사전검토 계약에 따른 development 평가입니다. 사용자가 AI 권고를 바탕으로 개발 실험 실행을 승인한 것은 신규 GOLD의 독립 인간 검수 완료를 뜻하지 않습니다.',
        '이번 새 실행의 296개 답안에 대한 인간 채점은 별도이며, 새 raw에 연결된 실제 양식·검수 기록이 있어야 산출합니다. 이전 실행의 답안·라벨은 재사용하지 않습니다. 이 보고서는 독립 인간 의미 정확도 완료를 주장하지 않습니다.',
        '신규 20문항 중 19문항은 8방법 주비교에 포함됩니다. P09B의 실제 B3 공간 계획 전제와 정식 fault·복구 실행 여부는 이번 새 실행의 별도 영수증으로 확인해야 합니다. 이전 실행의 전제 실패를 이번 결과로 복사하지 않으며, proposed-plan 6건 진단은 실제 B3 복구 비교와 구분합니다.',
        '총 계획 관측은 144 + 152 + 32 + 207 + 222 = 757입니다. SQL 진단 8건, P09B 보충 6건, 운영 API 7건은 별도이며 합산하지 않습니다.',
        '## 5.2. RQ1 — 조건별 Semantic Grounding (Table 9)',
        'Semantic F1은 동결 atom 측정계약에 따른 AI 원문 주석 기반 값입니다. 조건은 중첩되므로 조건별 N을 더하지 않습니다. CI는 동등질의 cluster bootstrap이며 개발 K1의 기술통계입니다.']
    for group in tables['9']:
        out.append('### ' + group['cohort'])
        if group['status'] == 'PENDING':
            out.append('완료된 원문 주석·측정 artifact binding 대기. 진행 중 부분 결과는 포함하지 않았습니다.')
            continue
        rows = []
        for item in group['conditions']:
            v = item['metrics']['value']
            rows.append([item['condition'], v.get('cases'), v.get('clusters'), v.get('a_micro_f1'), v.get('b_micro_f1'),
                         v.get('difference_B_minus_A'), v.get('ci95'), v.get('a_strict_rate'), v.get('b_strict_rate')])
        out.append(md_table(['조건', 'N', 'cluster', 'B1 F1', 'B2 F1', 'B2−B1', '95% CI', 'B1 Strict', 'B2 Strict'], rows))
        overall = next((x['metrics']['value'] for x in group['conditions'] if x['condition'] == 'OVERALL'), None)
        if overall and overall.get('a_micro_f1') is not None and overall.get('b_micro_f1') is not None:
            out.append(f"F1 요약: B1 {overall['a_micro_f1']:.6f} ({100*overall['a_micro_f1']:.2f}%), B2 {overall['b_micro_f1']:.6f} ({100*overall['b_micro_f1']:.2f}%). 백분율 표기는 F1의 척도 변환이며 인간 답안 정확도가 아닙니다.")
            ci=overall.get('ci95')
            if ci is not None:
                direction='양수' if overall['difference_B_minus_A']>0 else '음수' if overall['difference_B_minus_A']<0 else '0'
                out.append(f"해석: 이 집합의 B2−B1 F1 차이는 {direction}이며 95% CI는 "
                    + ('0을 포함합니다. 우월성을 확정할 수 없습니다.' if ci[0]<=0<=ci[1] else '0을 포함하지 않지만 개발 K1의 기술 통계입니다.')
                    + f" {overall.get('clusters')}개 동등질의 cluster의 결과이며 다른 집합과 합산하지 않습니다.")
    surface_rows=[]
    for cohort in ['new19','appendix16']:
        role='supplement.'+cohort+'_surface_sensitivity'
        if role in extras:
            for variant,item in extras[role]['value']['variants'].items():
                v=item['overall']
                surface_rows.append([cohort,variant,item['affected_case_methods'],v['a_micro_f1'],v['b_micro_f1'],v['difference_B_minus_A'],v['ci95']])
    if surface_rows:
        out += ['### RQ1 별도 사후 표현 민감도 — primary Table9 대체 아님',
            '원문에 명시된 정의·선택 객체 표현과 CRS 대소문자만 사후 정규화한 AI 측정입니다. feature·source·evidence·좌표 정답을 추가하지 않았고 범위 모호한 G3_C B1은 제외했습니다. 정의 과업 인식이 늘어도 잘못된 정의 내용이 올바르게 된 것은 아닙니다.',
            md_table(['집합','사후 조건','영향 case×method','B1 F1','B2 F1','B2−B1','95% CI'],surface_rows),
            '명시 표현 보완으로 점수가 하락한 조건도 그대로 제시합니다. 이 사후 allowlist는 독립 인간 정확도나 동결 primary 계약을 대체하지 않습니다.']
    out += ['## 5.3. RQ2 — 오류유형별 검출 (Table 10)',
        '11개 오류유형을 그대로 제시합니다. 각 유형 3건은 동일 S-101 원천의 서로 다른 기준 사례이며 독립 원천 3개가 아닙니다. '
        '판정 불가를 false로 바꾸지 않습니다. 전체 정상 대조는 중복 제거한 9개 입력이며 유형별 정상 대조와 합산하지 않습니다.']
    rows = []
    for item in tables['10']:
        v = item['detection']['value']
        binary, target, fr, fb = v.get('binary_recall'), v.get('target_fault_code_recall'), item['false_ready']['value'], item['false_block']['value']
        if audit:
            method = audit['methods'][item['method']]
            if item['error_type'] == 'OVERALL':
                binary = add_verified_count(binary, method['binary_positive_proof'])
                target = add_verified_count(target, method['target_positive_proof'])
                fb = add_verified_count(fb, method['frozen_primary_recomputed']['unique_clean_false_block'])
            else:
                proof = method['by_error_type'][item['error_type']]
                binary = add_verified_count(binary, proof['binary'])
                target = add_verified_count(target, proof['target'])
        rows.append([item['error_type'], item['method'], binary, target, fr, fb])
    out.append(md_table(['오류유형', '방법', 'Binary recall', 'Target-code recall', 'False Ready', 'False Block'], rows))
    if 'supplement.rq2_positive_audit' in extras:
        audit = extras['supplement.rq2_positive_audit']['value']
        out.append('보조: 입증된 성공수 / 전체 시도 (strict recall 대체 아님). 판정 불가를 승인 또는 차단으로 간주하지 않았습니다.')
        rows = []
        for method in ['B4', 'P0', 'H']:
            v = audit['methods'][method]
            binary, target = v['binary_positive_proof'], v['target_positive_proof']
            rows.append([method, str(binary['proven_positive_count']) + '/' + str(binary['total_attempts']),
                str(target['proven_positive_count']) + '/' + str(target['total_attempts']), binary['interpretable_coverage'], binary['unmeasured_count']])
        out.append(md_table(['방법', 'Binary 입증 성공/시도', 'Target 입증 성공/시도', 'Binary 판정 coverage', 'Binary 미측정'], rows))
        h = audit['hybrid_monotone_positive_only']
        out.append(f"H branch 원문 positive-only 보조 검산: {h['proven_count']}/{h['denominator']} 기대 코드가 입증되며, 그 중 {h['primary_null_but_positive_raw_code_count']}건은 primary target-code 집계에서는 null입니다. 집계 관측성 한계이며 primary를 변경하지 않았습니다.")
        p0=audit['methods']['P0']
        missed=[name for name in FAULTS if name in p0['by_error_type'] and p0['by_error_type'][name]['binary'].get('proven_positive_count')==0 and p0['by_error_type'][name]['binary'].get('unmeasured_count')==0]
        if missed:
            missed_count=sum(p0['by_error_type'][name]['binary']['explicit_negative_count'] for name in missed)
            out.append('해석: P0가 명시적으로 검출하지 못한 오류유형은 ' + ', '.join(missed)
                + f'의 {len(missed)}개 유형, {missed_count}개 사례입니다. 오류를 차단했는지와 기대 원인 코드를 정확히 검출했는지는 별개이며, LLM 판정 불명은 승인·차단 어느 쪽으로도 채우지 않습니다.')
    out.append('사용자 원고의 5대 분류와의 보조 대응(새 통합 점수 아님): ' + json.dumps(BROAD_MAPPING, ensure_ascii=False))
    if 'rq2_paired' in extras:
        paired=[]
        for method, metrics in extras['rq2_paired']['value'].items():
            for metric, record in metrics.items():
                paired.append([record['contrast'],metric,record['paired_cases'],record['measured_pairs'],
                    record['missing_pairs'],record['independent_base_clusters'],record['paired_delta'],record['ci95']])
        out.append(md_table(['대비','검출 지표','전체 쌍','판정 쌍','불명 쌍','기준사례 cluster','Paired Δ','95% CI'],paired))
        out.append('RQ2 paired 통계의 frozen 계약은 한 쌍이라도 판정 불명이 있으면 전체 대비 Δ와 CI를 미확정(null)으로 둡니다. '
            '현재 33쌍 중 판정13·불명20이므로 미확정이며, 불명 행을 제외하거나 실패로 치환해 새 CI를 만들지 않았습니다. '
            '원 필드 independent_base_clusters=3은 같은 S-101 원천의 서로 다른 기준사례 3개입니다. 독립 원천 3개나 오류유형별 모집단을 뜻하지 않으며 소규모 개발 기술통계의 한계가 남습니다.')
    out += ['## 5.4. RQ3 — 실행 성공과 공간 정답 (Table 11)',
        'Spatial Correct는 실행과 공간 정답의 joint 값이며 raw 공간 정답은 별도 열입니다. CGE는 성공한 실행 중 공간 정답 비율입니다. '
        'Gap = ESR − joint 공간 정답입니다. 성공한 실행이 없으면 CGE와 SSFR은 측정 불가입니다.']
    out.append('설계상 B0–B2는 domain_tools_enabled=false입니다. 이들의 ESR 0은 도구를 허용하지 않은 조건을 포함하므로 언어 능력 부족이나 Validator의 개선 효과만의 증거가 아닙니다. '
        '검토기·Validator 기여의 대조는 동일 B3 초기 계획을 공유한 B3/B4/P0/H에서 해석합니다. P1 비교는 전체 아키텍처 차이를 포함하므로 동일 계획에 검증기만 더한 효과로 부르지 않습니다.')
    rows = []
    for item in tables['11']:
        v = item['metrics']['value'] or {}
        rows.append([item['cohort'], item['method'], *[item['display_fields'][k]['value'] for k in ['ESR','raw','joint','CGE','SSFR','gap','EVQSR']]])
    out.append(md_table(['집합', '방법', 'ESR', 'Raw spatial', 'Joint spatial', 'CGE', 'SSFR', 'Gap', 'EVQSR'], rows))
    p1_parts=[]
    for item in tables['11']:
        if item['method']=='P1' and item['display_fields']['ESR']['value'] is not None:
            p1_parts.append(item['cohort']+' ESR '+fmt(item['display_fields']['ESR']['value'])+'; joint '+fmt(item['display_fields']['joint']['value']))
    out.append('해석: ' + '; '.join(p1_parts) + '. 실행과 공간 정답의 관측 분모를 유지하며, 차단·미지원·실행 실패를 silent spatial failure로 바꾸지 않습니다. 별도의 SQL 진단 8건은 실행되지만 틀리는 통제 진단이며 이 방법별 5개 공간 문항 분모에 합치지 않습니다.')
    out.append('Paired 비교와 CI 전체는 tables.json의 supplements에 원본 포인터로 보존합니다. Legacy18의 공간 사례 5개 중 Q4 표현 3개는 같은 동등질의 그룹입니다. 신규19의 공간 적격 5개는 모두 같은 SOURCE286_DOMAIN 1개 dependency cluster이므로 독립 공간 원천 5개로 해석하지 않습니다. RQ1 용어 조건의 resampling 단위와 RQ3 공간 source cluster를 서로 바꾸지 않습니다.')
    paired_rows=[]
    for cohort in ['legacy18','new19']:
        bound=extras.get(cohort+'_rq3_paired')
        if not bound:
            continue
        for comparison, record in bound['value'].items():
            for metric in ['ESR','Spatial_Correct','execution_correctness_gap','CGE','SSFR']:
                result=record['metrics'][metric]
                paired_rows.append([cohort,comparison,metric,record['paired_observations'],record['clusters'],
                    result['difference_B_minus_A'],result['ci95'],record.get('reason') or record.get('limitation')])
    out.append(md_table(['집합','Paired A→B','지표','Paired N','Cluster N','B−A','95% CI','한계'],paired_rows))
    out.append('위 표는 원 보고서의 paired 수치만 옮긴 것입니다. 신규19는 공간 dependency cluster가 1개여서 CI를 산출할 수 없으며 null을 0 또는 [0,0]으로 채우지 않습니다. Legacy18의 3개 그룹 CI도 소규모 개발셋의 기술 통계입니다. P1의 전체 아키텍처 차이를 단일 모듈 효과로 해석하지 않습니다.')
    out += ['## 5.5. RQ4 — 복구와 의미 보존 (Table 12)',
        '복구 시도 안 함을 의미 drift로 처리하지 않습니다. Semantic Preservation은 명시적 task tuple 보존이며 독립 인간 의미 정확도가 아닙니다. '
        '동결 Spatial recovery는 object ID 집합 검사입니다. geometry·거리 추가 검산은 별도 감사 결과로만 인용합니다.']
    rows = []
    for item in tables['12']:
        v, e = item['recovery']['value'], item['explicit']['value']
        metrics = [v['recovery_success_given_attempt'], e['first_repair_joint_success_given_attempt'], v['semantic_preservation_given_attempt'],
            e['semantic_drift_given_attempt'], v['spatial_correct_given_attempt'], v['joint_recovery_all_eligible']]
        if audit and item['error_type'] == 'OVERALL':
            raw = audit['methods'][item['method']]['recovery_pipeline']
            keys = ['conditional_execution', 'conditional_joint', 'conditional_semantic_preservation',
                    'conditional_semantic_drift', 'conditional_spatial_restoration', 'pipeline_joint_completion']
            metrics = [add_verified_count(m, raw.get(k)) for m, k in zip(metrics, keys)]
        rows.append([item['error_type'], item['method'], v['recovery_eligible'], v['recovery_attempted'], *metrics, e['human_escalation']])
    out.append(md_table(['오류유형', '방법', 'Eligible N', '시도', 'Execution recovery', 'First joint', 'Semantic preservation', 'Drift', 'Spatial restoration', 'Pipeline joint/eligible', 'Human escalation'], rows))
    out.append('해석: 실행 복구 성공과 의미·공간 정답을 함께 복원한 성공을 별도 열로 보아야 합니다. 미시도는 drift가 아니며, 이 실험에서 복구 완료가 입증된 수/전체 적격 수와 실제 시도 조건부 성공률을 서로 대체하지 않습니다.')
    if audit:
        details=[]
        for method in ['B4','H']:
            r=audit['methods'][method]['recovery_pipeline'];e=r['conditional_execution'];s=r['conditional_semantic_preservation']
            details.append(f"{method}: 시도 {r['attempted']}/{r['eligible']}, 실행 복구 {e['numerator']}/{e['denominator']}, 의미 보존 {s['numerator']}/{s['denominator']}, joint 완료 {r['verified_joint_success']}/{r['eligible']}")
        out.append('실측 해석: ' + '; '.join(details) + '. 따라서 실행을 다시 성공시킨 관측만으로 원래 의미와 공간 답안을 함께 복원했다고 볼 수 없습니다.')
    if 'supplement.p09b_actual_B3_prerequisite' in extras:
        prerequisite = extras['supplement.p09b_actual_B3_prerequisite']['value']
        out.append('### P09B 실제 B3 전제 검사 — 별도 보충')
        out.append('실제 B3 전제 상태: ' + str(prerequisite['status']) + '. 사유: ' + ', '.join(prerequisite.get('reasons', [])))
        if prerequisite['status'] == 'PRECONDITION_NOT_MET':
            out.append('정식 actual-B3 P09B fault 주입과 복구는 기준 계획의 공간 실행 전제가 성립하지 않아 미실행입니다. '
                       '이 실패를 GOLD로 만든 대체 계획이나 선택 재시도로 대체하지 않습니다. '
                       '별도의 proposed-plan 6건은 사전 제안 계획을 사용한 보충이며 실제 B3 계획의 복구 결과가 아닙니다. '
                       '보충 실행 완료 여부는 별도 실제 산출물로 확인해야 하며 이 전제 검사만으로 완료를 주장하지 않습니다.')
        out.append(md_table(['공간 시도', '공간 시작', '공간 도구', '공간 SQL', '공간 성공', '정식 P09B 실행'],
                            [[prerequisite.get('execution_observation', {}).get(k) for k in
                              ['execution_attempted', 'execution_started', 'tool_called', 'sql_executed', 'execution_succeeded']]
                             + [prerequisite.get('official_P09B_executed')]]))
    out += ['## 5.6. Failure-type Ablation (Table 13)',
        '프로파일은 실제 hook 경계의 제한적 제거입니다. transport 및 공통 read-only floor는 유지됩니다. NOT_REACHED는 제거 효과 0이 아니라 해당 경계의 효과를 식별할 수 없다는 뜻입니다.']
    rows = []
    for item in tables['13']:
        v = item['metrics']['value']
        metrics = {} if v is None else v.get('metrics', {})
        rows.append([item['cohort'], item['profile'], '미완료' if v is None else v.get('raw_observed'),
                     *[metrics.get(k) for k in ['semantic_error_AI', 'schema_structure_error', 'spatial_oracle_error',
                        'runtime_exception_error', 'evidence_binding_error', 'claim_support_error_AI', 'EVQSR_primary']],
                     None if v is None else v.get('intervention_identifiability')])
    out.append(md_table(['집합', '프로파일', '실측 관측', 'Semantic (AI)', 'Schema', 'Spatial oracle', 'Runtime',
                        'Evidence binding', 'Claim support (AI)', 'EVQSR', 'Hook 도달/식별'], rows))
    out.append('제거−Full의 paired 비교와 cluster CI는 실측 후 supplements의 ablation_paired_cluster_CI로 별도 연결합니다. Legacy 동등질의 그룹과 New19 dependency cluster를 합치지 않습니다.')
    removal_rows=[]
    for item in tables['13']:
        v=item['metrics']['value']
        if v is not None and item['profile']!='full_p1':
            ident=v.get('intervention_identifiability',{})
            removal_rows.append([item['cohort'],item['profile'],v.get('observations'),
                ident.get('SCOPED_INTERVENTION_OBSERVED_COUPLING_REQUIRES_REVIEW',0),ident.get('NOT_REACHED',0),
                '식별 불가: 지정 제거 hook 전체 미도달' if ident.get('NOT_REACHED')==v.get('observations') else '도달 문항의 제한된 hook 개입; 잔여 gate 유지'])
    if removal_rows:
        out.append(md_table(['집합','제거 프로파일','전체 N','제거 hook 도달 N','NOT_REACHED N','해석 범위'],removal_rows))
        out.append('실측 해석: 제거 hook에 도달하지 않은 문항은 해당 모듈 효과를 식별하지 못합니다. 전체 미도달 프로파일의 점수가 Full과 같더라도 모듈이 불필요하거나 전체 모듈 제거의 효과가 0이라는 결론은 낼 수 없습니다.')
    ablation_pairs=[]
    for cohort in ['legacy18','new19']:
        bound=extras.get(cohort+'_ablation_paired_cluster_CI')
        if bound:
            for profile,metrics in bound['value'].items():
                for metric,record in metrics.items():
                    ablation_pairs.append([cohort,profile,metric,record['pairs'],record['known_pairs'],record['unknown_pairs'],
                        record['clusters'],record['point_difference'],record['ci95'],record.get('reason')])
    if ablation_pairs:
        out.append(md_table(['집합','제거 프로파일','지표','Pair N','판정 N','불명 N','Cluster N','제거−Full','95% CI','산출 범위'],ablation_pairs))
    out.append('K1에서 seed를 고정했어도 동일 clean 입력의 검토 판정 불일치가 관측됐습니다. paired 차이는 이 실행에서의 관측 차이이며 모델 응답 변동·실행 순서·잔여 gate와 결합 효과를 제거한 완전한 causal 효과라고 단정하지 않습니다.')
    out += ['## 5.7. RQ5 — Reliability–Cost 및 Evidence (Table 14)',
        '일반 질의의 False Ready/False Block과 통제 오류 실험의 값을 섞지 않습니다. 토큰은 provider 생성 사용량이며 누락된 임베딩 토큰을 0으로 추정하지 않습니다. '
        '반환 객체 provenance 존재와 실제 주장 근거 지지는 다릅니다.']
    out.append('도구 비활성 B0–B2, 공유 계획·검토 비용을 쓰는 B3/B4/P0/H, 전체 P1은 실행 권한과 아키텍처가 다릅니다. 비용과 성공률을 함께 보여도 이 차이를 숨긴 단일 검증기 효율 비교로 해석하지 않습니다.')
    out.append('실행 환경 제한: supervisor 및 eight_method_runner는 Windows .venv Python에서, P1·ablation graph는 Docker Linux worker에서 실행됩니다. 동일 입력·원천·모델 digest를 사용해도 모든 runtime·SDK 초기화·계산 예산이 같다는 뜻은 아닙니다. 비용은 아키텍처·전송·초기화 차이를 포함한 관측값으로 해석하며, 새 dependency metadata 준비 비용은 warmup을 포함하는 별도 초기화 영수증에서 제시합니다. 초기화 metadata 호출을 질의 모델 추론으로 합산하지 않습니다.')
    out.append('지연 시간은 실제 로컬 워크스테이션에서 파일 검토와 오프라인 검증이 동시에 진행된 관측값입니다. 추가 모델/API 호출 부하는 실행하지 않았지만 OS·CPU·파일 I/O까지 완전히 격리한 성능 환경은 아닙니다. '
        '이 K1의 P50/P95를 production SLO나 일반적인 속도 우위로 주장하지 않습니다. warmup과 실제 질의의 수집 구간, embedding 사용량 및 tool/SQL 단위는 원본 계측 범위를 따릅니다.')
    rows = []
    for item in tables['14']:
        v, s = item['cost_reliability']['value'] or {}, item['spatial']['value'] or {}
        cost = v.get('costs', {})
        rows.append([item['cohort'], item['method'], v.get('EVQSR'), item['joint_spatial']['value'], v.get('False_Ready'), v.get('False_Block'),
            observed_distribution(cost.get('latency_seconds'), 'p50'), observed_distribution(cost.get('latency_seconds'), 'p95'),
            observed_distribution(cost.get('input_tokens'), 'mean'), observed_distribution(cost.get('output_tokens'), 'mean'), observed_distribution(cost.get('tool_calls'), 'mean'),
            v.get('human_escalation'), v.get('machine_evidence_binding_checks_pass'), v.get('returned_object_provenance_presence')])
    out.append(md_table(['집합', '방법', 'EVQSR', 'Joint spatial', 'False Ready', 'False Block', 'P50 s', 'P95 s', '평균 input tokens', '평균 output tokens', '평균 tool calls', 'Human escalation', 'Evidence binding', '객체 provenance 존재'], rows))
    out.append('P50/P95/mean은 원본 distribution의 측정된 부분집합 통계입니다. 각 셀에 측정 N·미측정 N을 함께 표시하며 timeout의 provider 토큰 미보고를 0으로 대체하지 않습니다. 누락이 있으면 전체 예정 관측의 평균으로 해석하지 않습니다.')
    out.append('해석: 비용 비교는 실제 관측된 토큰·호출·지연의 범위에서만 가능합니다. Primary EVQSR 또는 False Ready/False Block이 판정 불명이면 낮은 비용만으로 신뢰도 대비 우월성을 결론 내리지 않으며, 아래 AI 보조 수치는 그 미측정을 대신하지 않습니다.')
    telemetry = []
    for item in tables['14']:
        cost = (item['cost_reliability']['value'] or {}).get('costs', {})
        telemetry.append([item['cohort'], item['method'], *[cost.get(k) for k in
            ['model_calls', 'sql_calls', 'retries', 'embedding_input_tokens']]])
    out.append('추가 수집 범위(전체 분포와 미측정 수를 보존):')
    out.append(md_table(['집합', '방법', 'Model calls', 'SQL calls', 'Retries', 'Embedding input tokens'], telemetry))
    for cohort in ['legacy18', 'new19']:
        ledger = extras.get(cohort + '_physical_shared_cost')
        if ledger:
            out.append(cohort + ' 실제 중복제거 모델 호출 ' + fmt(ledger['unique_observed_model_calls']['value']) + ', SQL submission ' + fmt(ledger['observed_sql_submissions']['value']) + '. 물리적 합계: ' + fmt(ledger['physical_total']['value']))
    if 'initialization.summary' in extras:
        init = extras['initialization.summary']['value']
        out += ['### Table 14 초기화 비용 — 질의 응답과 분리',
            '위 물리 호출 합계는 query-observation 범위입니다. 초기화 /api/version 같은 메타데이터 HTTP를 모델 추론으로 세지 않습니다. '
            '초기화 wallclock과 proxy 요청 지연 합, provider 보고 duration은 서로 다르며 정상 질의 P50/P95에 넣지 않습니다.']
        rows=[]
        for name,r in init['graphs'].items():
            if r['status'] != 'COMPLETE_FILE_AUDIT':
                rows.append([name,'미완료',None,None,None,None,None,None,None]);continue
            embedding=r['groups']['embedding']
            rows.append([name,'파일 감사 완료',r['embedding_inference_events'],r['generation_inference_events'],r['metadata_or_other_http_events'],
                r['warmup_wallclock_ms'],embedding['proxy_request_latency_ms'],embedding['provider_total_duration_ms'],embedding['provider_input_tokens']])
        out.append(md_table(['Graph', '상태', 'Embedding 추론', '생성 추론', 'Metadata HTTP', '전체 초기화 wall ms',
            'Embedding proxy 지연 합 범위', 'Embedding provider duration 범위', 'Embedding provider 입력 토큰'],rows))
        out.append('provider 입력 토큰의 complete_sum=null은 미보고이며 0이 아닙니다. known_sum=0/measured=0도 실제 0토큰 측정이 아닙니다. '
            '초기화 호출은 757개 benchmark 관측에 추가하지 않으며 미시작 graph 비용을 추정하지 않습니다.')
    if 'query_embedding_audit' in extras:
        q=extras['query_embedding_audit']['value']
        out.append(f"P1 legacy 질의 embedding 비용 별도 감사: {q['query_P1_embedding_calls']}번 /api/embed의 provider 입력 토큰 합 {q['query_P1_provider_embedding_token_sum']}, "
            f"18문항 평균 {q['query_P1_case_mean']:.6f}. Q3_03은 완전한 계측에서 embedding 호출이 없어 구조적 0이며 provider 누락을 0으로 대체한 것이 아닙니다. "
            '질의 8방법 물리 추론120 + 해당 legacy graph 초기화 embedding84 = 204는 이 제한된 두 구간의 합일 뿐 fault·신규·부록·ablation을 포함한 전체 연구 호출 수가 아닙니다.')
    if 'new19_query_embedding_audit' in extras:
        q=extras['new19_query_embedding_audit']['value']
        out.append(f"P1 신규19 embedding 비용 별도 감사: 호출 {q['embedding_calls']}회, 완전한 query 토큰합 {q['measured_query_totals']}건의 부분집합 평균 {q['observed_subset_mean']}; query 총합 {q['missing_query_totals']}건은 미측정입니다. "
            f"모든 호출에서 알려진 provider 토큰의 부분합 {q['known_partial_provider_token_sum_all_calls']}은 전체 토큰합이 아닙니다. "
            '미측정 4건은 HTTP200으로 반환된 /api/embeddings의 usage 미보고가 포함된 경우이며, 생성 요청 timeout과 혼동하지 않습니다.')
    if 'supplement.AI144_count_summary' in extras:
        out += ['### Table 14 보조 A — 새 legacy144 답변의 사후 AI 판정',
            '아래는 이번 실행에 새로 연결한 AI 주석의 실제 True/False/Unknown 수입니다. 기본 표의 EVQSR, 독립 인간 의미 정확도, 또는 실제 세계 전체 정답률을 대신하지 않습니다. '
            '부분적으로 맞는 내용과 모든 필수 작업 완료를 분리합니다. 판정 불명은 틀림으로 바꾸지 않았습니다.']
        groups = extras['supplement.AI144_count_summary']['groups']
        rows = [[m, *[count_label(groups[m][k]) for k in ['semantic_correct', 'mandatory_task_complete', 'evidence_correct', 'no_unsupported_claims']]] for m in METHODS]
        out.append(md_table(['방법', '의미 내용 적합 (AI)', '필수 작업 모두 완료 (AI)', '근거 지지 (AI)', '근거 없는 주장 없음 (AI)'], rows))
        out.append('질의 가용성은 질문을 처리할 수 있는지에 대한 별도 AI 판정입니다. 아래 분모는 query_executable_gold=true인 질문에 한정하며 제출된 계획의 적격성 또는 Validator False Block과 동일하지 않습니다.')
        out.append(md_table(['방법', '정상 질의 가용성 실패 (AI 사건수)', '질의 적격성 불명'],
            [[m, count_label(groups[m]['query_availability_failure']), groups[m]['query_executable_membership_unknown']] for m in METHODS]))
    if 'supplement.corrected_plan_subjects' in extras:
        doc = extras['supplement.corrected_plan_subjects']['value']
        out += ['### Table 14 보조 B — 실제 판단과 같은 검증 대상의 사후 부분집합',
            '제출 계획의 적격성과 하위 도구 QEC 승인은 서로 다른 대상입니다. corrected v2에서 P0 Q1_02의 하위 FC lookup Ready를 상위 clarify 계획의 승인으로 세지 않았습니다. '
            'native 판단이 없는 방법을 0% 오류로 보고하지 않습니다. 아래는 전체율이 아닌 실제 짝 관측의 사건수입니다.']
        out.append(md_table(['방법', '검증 대상', '후보 N', '판단 짝 N', 'True Accept', 'True Reject', 'False Ready', 'False Block', '미측정'],
            [[r['method'], r['validation_subject'], r['candidate_N'], r['observed_paired_N'], r['TrueAccept'], r['TrueReject'], r['FalseReady'], r['FalseBlock'], r['unmeasured_N']] for r in doc['groups']]))
    if 'supplement.strong_kleene' in extras:
        doc = extras['supplement.strong_kleene']['value']
        out += ['### Table 14 보조 C — 사후 3값 결합 민감도',
            '원본 공간 40개 AI 검토에 대한 별도 strong-Kleene 해석입니다. false AND unknown=false를 허용한 보조 결합이며 primary 동결 all-bool 규칙을 변경하지 않았습니다. Q4의 세 표현은 동일 공간 과제입니다.']
        rows = []
        for m in METHODS:
            v=doc[m]
            rows.append([m, v['frozen_all_bool_EVQSR'], v['posthoc_three_valued_EVQSR'], v['posthoc_with_mandatory_completion']])
        out.append(md_table(['방법', '사후 AI+동결 all-bool', '사후 3값 결합', '필수 작업 완료 추가'], rows))
    if 'supplement.new19_AI_counts' in extras:
        out += ['### 신규19 사후 AI 답안 검토 — primary Table 14 및 인간 정확도와 분리',
                '새 152개 실제 답변의 AI 판정입니다. 이전 144개 라벨을 재사용하지 않았습니다. 원문 기반 근거 지지와 과업 완료를 별도 판정한 결과이며 독립 인간 답안 정확도나 primary EVQSR을 대신하지 않습니다.']
        groups = extras['supplement.new19_AI_counts']['groups']
        out.append(md_table(['방법','의미 정확성 AI','필수 작업 완료 AI','근거 지지 AI','근거 없는 주장 없음 AI'],
            [[m,*[count_label(groups[m][field]) for field in ['semantic_correct','mandatory_task_complete','evidence_correct','no_unsupported_claims']]] for m in METHODS]))
    if 'supplement.new19_AI_rq5' in extras and 'supplement.new19_AI_three_valued' in extras:
        policy=extras['supplement.new19_AI_rq5']['value']['methods']
        sensitivity=extras['supplement.new19_AI_three_valued']['value']['methods']
        out.append('신규19 사후 AI 정책·3값 보조: 제출 계획에 대한 Ready 판단과 전체 사용자 질의 가용성은 같은 평가 대상이 아닙니다. Unknown을 승인/차단으로 바꾸지 않으며 아래 값은 primary가 아닙니다.')
        out.append(md_table(['방법','AI+all-bool EVQSR','AI 정책 False Ready','AI 정책 False Block','3값 True/False/Unknown','3값 보조율'],
            [[m,policy[m]['EVQSR'],policy[m]['False_Ready'],policy[m]['False_Block'],
                f"{sensitivity[m]['true']}/{sensitivity[m]['false']}/{sensitivity[m]['unknown']} (N={sensitivity[m]['eligible']})",sensitivity[m]['value']] for m in METHODS]))
    out += ['Standalone 방법 비용은 공유 생성을 각 방법에 전액 귀속하므로 합산하여 실제 총비용으로 쓰지 않습니다. Allocated 비용은 공유 이벤트를 나눈 작업량이며 사용자 지연 시간이 아닙니다.',
        '## 사후 보조 분석 — primary 표와 별도',
        'tables.json의 supplement.rq2_positive_audit는 전체 fault 시도 중 명시적으로 입증된 검출 성공수와 판정 가능 coverage를 보존합니다. '
        'H의 native branch에 실제 기대 코드가 있어도 frozen 집계가 null인 사례는 단조 positive-only 감사로만 표시하며 primary recall을 바꾸지 않습니다. '
        'supplement.rq5_AI_policy는 AI 판정과 정책 민감도이며 독립 인간 정확도나 primary EVQSR을 대신하지 않습니다. '
        '보조 역할이 바인딩되지 않았다면 해당 결과도 인용할 수 없습니다.',
        '## 출처와 제한', '모든 셀의 원본 파일 SHA256과 JSON 포인터는 field_sources.json 및 tables.json에 있습니다. 사후 AI·동의어·3값·정책 민감도는 primary 표에 덮어쓰지 않습니다. '
        'K1은 반복 실행 변동성, 독립 인간 답안 정확도, 최종 시스템의 외부 일반화를 완료하지 않습니다. 미완료 집합의 결론은 작성하지 않았습니다.']
    out.append('임베딩 재현성의 범위: 이번 질의 embedding 모델 digest와 실험에 사용한 저장 vector·corpus snapshot은 고정했습니다. '
        '그러나 기존 저장 vector를 최초 생성할 당시의 모델 digest를 사후 입증한 것은 아닙니다. 따라서 현재 질의 모델의 동일성과 과거 문서 vector 생성 모델의 동일성을 구분해야 하며, '
        'RAG 효과 차이를 모두 모델 자체 차이로 귀속할 수 없습니다. 운영 임베딩 오류 전체 해결이나 전체 Dataset 지명·좌표 검증 완료도 이 실험으로 주장하지 않습니다.')
    return '\n\n'.join(out) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bindings', required=True)
    ap.add_argument('--output', required=True)
    ap.add_argument('--mode', choices=['preview', 'final'], default='preview')
    args = ap.parse_args()
    b, docs, pins = load_bindings(args.bindings)
    if 'legacy18.manifest' in docs:
        verify_legacy_bundle(docs, pins)
    verify_new_bundle(docs, pins)
    if args.mode == 'final':
        pins.update(gate_final(b, docs))
    tables, extras, fields = build_tables(docs, pins)
    report = render(tables, extras, args.mode)
    for pin in pins.values():
        if sha(Path(pin['path'])) != pin['sha256']:
            raise ValueError('Input mutated while building')
    output = safe_path(args.output, output=True)
    if args.mode == 'final' and output != (RUN_ROOT/'report_final_v1').resolve():
        raise ValueError('Final output must be new master report_final_v1')
    if output.exists():
        raise ValueError('Fresh output directory required')
    output.mkdir(parents=True)
    def save(name, value):
        (output / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    save('tables.json', {'mode': args.mode, 'tables': tables, 'supplements': extras,
        'expected_observations': EXPECTED, 'expected_total': sum(EXPECTED.values()),
        'separate_not_added': {'SQL_diagnostics': 8, 'P09B_supplement': 6, 'operational_API': 7},
        'supplementary_error_mapping_not_aggregated': BROAD_MAPPING})
    save('field_sources.json', fields)
    (output / 'TABLE9_14_KR.md').write_text(report, encoding='utf-8')
    save('manifest.json', {'created_at': datetime.now(timezone.utc).isoformat(), 'mode': args.mode,
        'status': 'PREVIEW_NOT_FINAL' if args.mode == 'preview' else 'ROOT_BOUND_ACTUAL_REPORT',
        'run_id':RUN_ID, 'old_run_observations_reused':False,
        'bindings_sha256': sha(safe_path(args.bindings)), 'builder_sha256': sha(Path(__file__)),
        'input_pins': pins, 'pending_artifacts': sorted(set(REQUIRED) - set(docs)),
        'cohorts_pooled': False, 'scientific_completion': False,
        'outputs': {name: sha(output / name) for name in ['tables.json', 'field_sources.json', 'TABLE9_14_KR.md']}})
    print(json.dumps({'output': str(output), 'mode': args.mode, 'pending': sorted(set(REQUIRED) - set(docs))}))


if __name__ == '__main__':
    main()
