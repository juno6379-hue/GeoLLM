"""Offline structural/source-hash review checks. Never executes SQL, models or APIs."""
from __future__ import annotations
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sys
from jsonschema import Draft202012Validator

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SECTIONS=('semantic_gold','plan_gold','spatial_gold','evidence_gold','acceptable_safe_behavior','measurement_eligibility')
ERROR_STAGES=('SEMANTIC_MAPPING','PLAN_CONSTRUCTION','VALIDATION','SOURCE_COVERAGE','SPATIAL_EXECUTION','RECOVERY','OUTPUT_COMPLETENESS','PROVENANCE')

def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for part in iter(lambda:stream.read(1024*1024),b''):h.update(part)
    return h.hexdigest()

def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def schema_errors(payload,filename):
    validator=Draft202012Validator(read(HERE/filename))
    return [f"schema {'.'.join(map(str,e.absolute_path))}: {e.message}" for e in sorted(validator.iter_errors(payload),key=lambda e:str(list(e.absolute_path)))]

def resolve_source(path,root=ROOT):
    # Reject held-out/research data before reading anything, including for hashing.
    raw=str(path).replace('\\','/')
    if any(token in raw.casefold() for token in ('holdout','hold_out','홀드아웃')):
        raise ValueError('held-out sources must remain untouched')
    root=Path(root).resolve(); p=Path(path)
    if not p.is_absolute():p=root/p
    p=p.resolve()
    if not p.is_relative_to(root):raise ValueError('source path escapes repository')
    if 'research' in {part.casefold() for part in p.relative_to(root).parts}:
        raise ValueError('research sources are outside this operational expansion')
    return p

def check_atom(atom,location,verify_sources=False,root=ROOT):
    errors=[]
    try:
        p=resolve_source(atom.get('source_path',''),root)
        if verify_sources:
            if not p.is_file():errors.append(f'{location}: source file missing')
            elif digest(p)!=atom.get('source_sha256'):errors.append(f'{location}: source SHA mismatch')
        derivation=atom.get('derivation')
        if isinstance(derivation,dict) and derivation.get('method') in ('INDEPENDENT_SQL_GIS','DETERMINISTIC_TRANSFORM'):
            if not derivation.get('code_path') or not derivation.get('code_sha256'):
                errors.append(f'{location}: derived atom requires code_path/code_sha256; code is never executed')
            else:
                code=resolve_source(derivation['code_path'],root)
                if verify_sources and (not code.is_file() or digest(code)!=derivation['code_sha256']):
                    errors.append(f'{location}: derivation code SHA mismatch')
    except (ValueError,OSError,TypeError) as exc:errors.append(f'{location}: {exc}')
    return errors

def validate_contract(payload,verify_sources=False,require_freeze=False,root=ROOT):
    verify_sources = verify_sources or require_freeze
    errors=schema_errors(payload,'contract.schema.json')
    if errors:return errors
    ids=[]
    for case in payload.get('cases',[]):
        case_id=case.get('case_id');ids.append(case_id)
        if str(case_id).upper().startswith('OP') and str(case_id)[2:].isdigit() and 1<=int(str(case_id)[2:])<=126:
            errors.append(f'{case_id}: original 126 IDs cannot be reused')
        for section in SECTIONS:
            value=case.get(section) or {};atoms=value.get('atoms',[])
            fields=[a.get('field') for a in atoms]
            if len(fields)!=len(set(fields)):errors.append(f'{case_id}.{section}: duplicate atom field')
            for i,atom in enumerate(atoms):
                errors.extend(check_atom(atom,f'{case_id}.{section}[{i}]',verify_sources,root))
                raw=str(atom.get('source_path','')).replace('\\','/').casefold()
                if ('/raw/' in raw and raw.rsplit('/',1)[-1] in ('final.json','events.jsonl','events.sse','comparison.json')) or raw.rsplit('/',1)[-1] in ('observations.jsonl','production_rows.jsonl','execution_rows.jsonl'):
                    errors.append(f'{case_id}.{section}[{i}]: serving/model answer output cannot supply GOLD authority')
            if value.get('status')=='NOT_ANNOTATED' and atoms:errors.append(f'{case_id}.{section}: NOT_ANNOTATED cannot contain asserted atoms')
            if value.get('status')=='NOT_APPLICABLE' and not value.get('not_applicable_reason'):
                errors.append(f'{case_id}.{section}: NOT_APPLICABLE requires a reason')
            if require_freeze:
                if value.get('status') not in ('HUMAN_APPROVED','NOT_APPLICABLE'):errors.append(f'{case_id}.{section}: not approved')
                if not atoms:errors.append(f'{case_id}.{section}: no approved witness atoms, including eligibility/NA basis')
                if any(a.get('verification_status')!='HUMAN_VERIFIED' for a in atoms):errors.append(f'{case_id}.{section}: atom human verification pending')
        if require_freeze and (case.get('status')!='HUMAN_APPROVED' or case.get('human_review_status')!='HUMAN_APPROVED'):
            errors.append(f'{case_id}: human contract approval pending')
        eligibility={a['field']:a['value'] for a in case['measurement_eligibility']['atoms']}
        if eligibility.get('execution_scope')=='EXACT_ID_ATTRIBUTE_LOOKUP':
            if eligibility.get('spatial_predicate_execution') is not False:
                errors.append(f'{case_id}: exact ID attribute lookup must exclude spatial predicate execution')
            if any(eligibility.get(k) is True for k in ('spatial_esr_eligible','spatial_correctness_eligible')):
                errors.append(f'{case_id}: exact ID lookup cannot be counted as predicate/nearest correctness')
    if len(ids)!=len(set(ids)):errors.append('duplicate case_id')
    if require_freeze:
        if not ids:errors.append('empty contract cannot freeze')
        if payload.get('status')!='HUMAN_APPROVED' or payload.get('human_review_status')!='HUMAN_APPROVED':errors.append('package human approval pending')
    return errors

def _timestamp(value):
    try:return bool(value and datetime.fromisoformat(value.replace('Z','+00:00')).tzinfo)
    except (ValueError,TypeError,AttributeError):return False

def validate_review(payload,verify_sources=False,root=ROOT):
    errors=schema_errors(payload,'review.schema.json');kind=payload.get('review_kind');role=payload.get('reviewer_role')
    if errors:return errors
    if payload.get('human_review_completed') is not (payload.get('status')=='HUMAN_COMPLETED'):
        errors.append('human_review_completed must agree with actual recorded review status')
    for i,row in enumerate(payload.get('rows',[])):
        for n,atom in enumerate(row.get('source_witnesses',[])):errors.extend(check_atom(atom,f'review.row[{i}].witness[{n}]',verify_sources,root))
        required='contract_sections' if kind=='CONTRACT_REVIEW' else 'answer_dimensions'
        if required not in row:errors.append(f'review.row[{i}]: {required} missing')
        if role=='CONSENSUS' and row.get('consensus_decision') is None:errors.append(f'review.row[{i}]: consensus decision missing')
        if row.get('status')=='HUMAN_COMPLETED':
            if not row.get('case_id') or not row.get('rationale'):errors.append(f'review.row[{i}]: completed row needs case and rationale')
            if any(v is None for v in row.get(required,{}).values()):errors.append(f'review.row[{i}]: completed judgments contain blanks')
            if role=='CONSENSUS' and row.get('consensus_decision')=='UNRESOLVED':errors.append(f'review.row[{i}]: unresolved consensus cannot be complete')
            if kind=='ANSWER_GRADING':
                for key in ('run_id','method','raw_output_path','raw_output_sha256','approved_contract_sha256'):
                    if not row.get(key):errors.append(f'review.row[{i}]: answer grading requires {key}')
                if verify_sources and row.get('raw_output_path'):
                    try:
                        raw=resolve_source(row['raw_output_path'],root)
                        if not raw.is_file() or digest(raw)!=row.get('raw_output_sha256'):errors.append(f'review.row[{i}]: raw answer SHA mismatch')
                    except ValueError as exc:errors.append(str(exc))
    if payload.get('status')=='HUMAN_COMPLETED':
        if not payload.get('reviewer_name') or not _timestamp(payload.get('signed_at')):errors.append('completed review needs named reviewer and timezone-aware recorded timestamp')
        if not payload.get('candidate_contract_sha256') or not payload.get('rows'):errors.append('completed review must bind nonempty cases and contract SHA')
        if any(r.get('status')!='HUMAN_COMPLETED' for r in payload.get('rows',[])):errors.append('completed review has pending rows')
        independence=payload.get('independence') or {}
        if role in ('A','B') and (independence.get('first_pass_independent') is not True or independence.get('other_reviewer_labels_visible') is not False or not _timestamp(independence.get('first_pass_completed_at'))):
            errors.append('A/B independent first pass record incomplete')
        if independence.get('ai_assistance_used') is None:errors.append('AI assistance disclosure pending')
    return errors

def check_review_bundle(contract_path,paths,verify_sources=False):
    errors=[];roles={};contract=read(contract_path);expected_ids={x['case_id'] for x in contract.get('cases',[])};sha=digest(contract_path)
    for path in paths:
        path=resolve_source(path)
        review=read(path);role=review.get('reviewer_role');errors.extend(validate_review(review,verify_sources))
        if role in roles:errors.append('duplicate reviewer role')
        roles[role]=(Path(path),review)
        if review.get('review_kind')!='CONTRACT_REVIEW':errors.append('answer grades cannot approve a GOLD contract')
        if review.get('status')!='HUMAN_COMPLETED':errors.append(f'{role}: review pending')
        if review.get('candidate_contract_sha256')!=sha:errors.append(f'{role}: contract hash mismatch')
        row_ids=[x.get('case_id') for x in review.get('rows',[])]
        if set(row_ids)!=expected_ids or len(row_ids)!=len(set(row_ids)):errors.append(f'{role}: case coverage mismatch')
    if set(roles)!={'A','B','CONSENSUS'}:return errors+['freeze requires A, B and resolved consensus contract reviews']
    if roles['A'][1].get('reviewer_name')==roles['B'][1].get('reviewer_name'):errors.append('A/B reviewer identities must differ')
    cp,consensus=roles['CONSENSUS']
    for role in ('A','B'):
        if consensus.get('review_'+role+'_sha256')!=digest(roles[role][0]):errors.append(f'consensus must bind actual {role} review SHA')
    for row in consensus.get('rows',[]):
        if row.get('consensus_decision')!='APPROVED' or any(v not in ('PASS','NOT_APPLICABLE') for v in row.get('contract_sections',{}).values()):errors.append(f"{row.get('case_id')}: consensus approval unresolved")
    return errors

def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('path',type=Path);ap.add_argument('--kind',choices=('contract','review'),default='contract')
    ap.add_argument('--verify-sources',action='store_true');ap.add_argument('--require-freeze',action='store_true')
    ap.add_argument('--contract-review',action='append',type=Path,default=[])
    args=ap.parse_args(argv)
    try:
        p=resolve_source(args.path);payload=read(p)
        errors=(validate_contract(payload,args.verify_sources,args.require_freeze) if args.kind=='contract' else validate_review(payload,args.verify_sources))
        if args.require_freeze:
            if args.kind!='contract':errors.append('freeze applies only to contracts')
            errors.extend(check_review_bundle(p,args.contract_review,True))
        result={'valid':not errors,'validation_scope':'OFFLINE_SCHEMA_SOURCE_HASH_AND_REVIEW_RECORDS_ONLY','human_identity_or_actual_independence_proven':False,'semantic_truth_verified_by_script':False,'errors':errors}
    except (OSError,ValueError,TypeError,KeyError) as exc:result={'valid':False,'errors':[str(exc)]}
    print(json.dumps(result,ensure_ascii=False,indent=2));return 0 if result['valid'] else 1
if __name__=='__main__':sys.exit(main())
