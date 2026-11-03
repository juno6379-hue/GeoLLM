"""Offline response structure audit; never a semantic accuracy score or API caller."""
import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


def terminal(raw):
    if isinstance(raw.get('final_result'), dict):
        return raw['final_result']
    for event in reversed(raw.get('events') or []):
        if isinstance(event, dict) and isinstance(event.get('final_result'), dict):
            return event['final_result']
    if isinstance(raw.get('final_dict'), dict):
        return raw['final_dict']
    return raw if 'structured_result' in raw else {}


def request_query(value):
    if not isinstance(value, dict):
        return ''
    if isinstance(value.get('query'), str):
        return value['query']
    for key in ('request', 'payload', 'body'):
        found = request_query(value.get(key))
        if found:
            return found
    return ''


def load_case(path):
    """Read one terminal artifact; unfinished case folders are not failures."""
    content = path.read_bytes()
    value = json.loads(content.decode('utf-8-sig'))
    if not isinstance(value, dict):
        return None
    hashes = {path.name: hashlib.sha256(content).hexdigest()}
    if path.name == 'final.json':
        request_path = path.with_name('request.json')
        request = {}
        if request_path.is_file():
            data = request_path.read_bytes()
            request = json.loads(data.decode('utf-8-sig'))
            hashes['request.json'] = hashlib.sha256(data).hexdigest()
        # Do not mix progress events with the final graph response or replace
        # the query with a prior case's question.
        value = {'query': request_query(request) or request_query(value),
                 'request': request, 'final_result': terminal(value)}
    elif not any(k in value for k in ('query', 'final_result', 'events')):
        return None
    row = evaluate(value, path)
    row['raw_sha256'] = hashes[path.name]
    row['artifact_hashes'] = hashes
    row['case_id'] = path.parent.name if path.name == 'final.json' else path.stem
    return row


def evaluate(raw, path=''):
    final = terminal(raw)
    query = request_query(raw)
    body = str(final.get('answer_text') or final.get('summary') or '')
    structured = final.get('structured_result') or {}
    obs = (final.get('orchestrator_v2') or {}).get('output_obligations') or []
    missing = [r['output'] for r in obs if r.get('status') == 'UNMET']
    issues = []
    def flag(code, level='REVIEW_REQUIRED', detail=''):
        issues.append({'code': code, 'level': level, 'detail': detail})
    if not final:
        flag('NO_FINAL_PAYLOAD', 'FAIL')
    if final.get('status') == 'COMPLETED' and missing:
        flag('COMPLETED_WITH_UNMET_OUTPUTS', 'FAIL', ','.join(missing))
    if final.get('status') == 'PARTIAL' and missing and not set(missing).issubset(set(structured.get('unmet_outputs') or [])):
        flag('PARTIAL_MISSING_STRUCTURED_REASONS', 'FAIL', ','.join(missing))
    if final.get('status') == 'PARTIAL' and missing and not re.search(r'부족|미충족|미완료|확인.*못|없|partial|missing|unmet|unavailable', body, re.I):
        flag('PARTIAL_REASON_NOT_VISIBLE_IN_BODY')
    passages = structured.get('source_passages') or []
    for i, passage in enumerate(passages):
        quote = passage.get('quote') or ''
        if not quote or quote not in body:
            flag('PASSAGE_NOT_PRESENT_IN_BODY', 'FAIL', str(i))
        if not passage.get('source_id') or not re.fullmatch('[a-fA-F0-9]{64}', str(passage.get('source_sha256') or '')):
            flag('PASSAGE_SOURCE_ID_OR_HASH_MISSING', 'FAIL', str(i))
        if passage.get('page_no') is None and not passage.get('section'):
            flag('PASSAGE_LOCATOR_MISSING', detail=str(i))
    document = structured.get('document_answer') or {}
    for feature in document.get('features') or []:
        if feature.get('definition') and feature['definition'] not in body:
            flag('FC_DEFINITION_NOT_PRESENT_IN_BODY', 'FAIL', feature.get('code'))
    if re.search(r'\bdceg\b', query, re.I) and not re.search(r'without\s+dceg|dceg.*(?:제외|생략)', query, re.I):
        dceg = structured.get('dceg_evidence') or {}
        if final.get('status') == 'COMPLETED' and dceg.get('source_kind') != 'S101_DCEG':
            flag('DCEG_REQUEST_COMPLETED_WITHOUT_DCEG_BINDING', 'FAIL')
    sidecar = final.get('coastal_evidence') or {}
    sidecar_docs = sidecar.get('documents') or []
    if sidecar_docs and not passages and not document:
        flag('SIDECAR_DOCUMENTS_NOT_PROOF_OF_BODY_USAGE', detail='Requires manual claim-to-source review; absence of structured passages is not proof of no usage.')
    if structured.get('answer_scope') == 'source_passages_only':
        if final.get('status') == 'COMPLETED':
            flag('EXCERPTS_ONLY_MARKED_COMPLETED', 'FAIL')
        flag('SOURCE_EXCERPTS_NOT_SYNTHESIS_OR_CURRENTNESS')
    explanation = structured.get('feature_attribute_explanation')
    if explanation:
        flag('OBJECT_ATTRIBUTE_FC_LINK_REQUIRES_INDEPENDENT_CHECK', detail='Check actual object ID/value, field, FC owner/attribute/enum, source hashes; truthy fields alone are insufficient.')
    return {'path': str(path), 'query': query, 'status': final.get('status'),
            'missing_outputs': missing, 'body_passage_count': len(passages),
            'fc_features_in_structure': len(document.get('features') or []),
            'sidecar_document_count': len(sidecar_docs), 'issues': issues,
            'semantic_accuracy': None, 'claim_support_accuracy': None,
            'scope': 'OFFLINE_STRUCTURAL_AUDIT_NOT_SEMANTIC_ACCURACY'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--raw-dir', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--pattern', default='*.json')
    parser.add_argument('--label', default='UNSPECIFIED_RUN')
    args = parser.parse_args()
    rows = []
    root = Path(args.raw_dir)
    case_dirs = sorted(p for p in root.glob('OP*') if p.is_dir())
    paths = sorted(root.glob('OP*/final.json')) if case_dirs else sorted(root.glob(args.pattern))
    unreadable = []
    for path in paths:
        try:
            row = load_case(path)
        except (OSError, UnicodeError, ValueError) as error:
            unreadable.append({'path': str(path), 'reason': type(error).__name__})
            continue
        if row is not None:
            rows.append(row)
    result = {'label': args.label, 'raw_count': len(rows),
              'pending_case_directories': [p.name for p in case_dirs if not (p / 'final.json').is_file()],
              'unreadable_artifacts': unreadable,
              'new_live_verification': False,
              'issue_counts': dict(Counter(i['code'] for r in rows for i in r['issues'])),
              'rows': rows}
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'rows': len(rows), 'issue_counts': result['issue_counts']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
