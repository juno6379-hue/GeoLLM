"""Explicit plan obligations must survive compilation without candidate repair."""
import copy
import json
from pathlib import Path

import pytest

from services.orchestrator.request_constraints import capture_request_constraints, check_request_constraints
from research.marine_geollm_scie.baselines.lossless_qec import compile_plan


ROOT = Path(__file__).resolve().parents[2]
CASES = json.loads((ROOT / 'research/marine_geollm_scie/fixtures/rq2_rq4_expanded_20261103_v3/contract.json').read_text(encoding='utf8'))['cases']
KINDS = {'wrong_valid_attribute', 'evidence_mismatch', 'semantic_ambiguity'}


def check(case):
    compiled = compile_plan(case['plan'], query=case['query'])[0]
    assert compiled['compilation_valid']
    before = compiled['qec'].model_dump(mode='json')
    result = check_request_constraints(compiled['qec'], capture_request_constraints(case['query'], case['spatial_context']))
    assert compiled['qec'].model_dump(mode='json') == before
    return result


@pytest.mark.parametrize('case', [c for c in CASES if c['error_type'] in KINDS and c['pair_role'] == 'fault'], ids=lambda c:c['case_id'])
def test_nine_previously_missed_faults_report_exact_predeclared_code(case):
    original = copy.deepcopy(case)
    blockers, _, receipt = check(case)
    assert any(case['expected_fault_codes'][0] in b for b in blockers)
    assert receipt['semantic_repair_performed'] is False
    assert case == original


@pytest.mark.parametrize('case', [c for c in CASES if c['pair_role'] == 'clean' and c['false_block_eligible']], ids=lambda c:c['case_id'])
def test_thirty_spatially_eligible_normal_controls_have_no_request_mismatch(case):
    assert check(case)[0] == []


def test_selected_candidate_is_verified_but_not_selected_by_validator():
    case = copy.deepcopy(next(c for c in CASES if c['error_type']=='semantic_ambiguity' and c['pair_role']=='fault'))
    case['spatial_context']['geometry'] = case['spatial_context']['reference_candidates'][0]
    assert check(case)[0] == []
    case['plan']['tool_calls'][0]['arguments']['reference_geometry'] = case['spatial_context']['reference_candidates'][1]
    assert any('REQUEST_REFERENCE_MISMATCH' in b for b in check(case)[0])


def test_plan_assertion_that_reference_is_selected_does_not_create_user_selection():
    case = copy.deepcopy(next(c for c in CASES if c['error_type']=='semantic_ambiguity' and c['pair_role']=='fault'))
    case['plan']['selected_reference'] = case['spatial_context']['reference_candidates'][0]
    assert any('AMBIGUOUS_REFERENCE' in b for b in check(case)[0])


def test_attribute_name_is_not_an_attribute_value_or_world_truth():
    case = copy.deepcopy(next(c for c in CASES if c['error_type']=='wrong_valid_attribute' and c['pair_role']=='clean'))
    blockers, _, receipt = check(case)
    assert blockers == []
    assert receipt['checks']['requested_attributes']['scope'] == 'literal_attribute_identity_only'
    assert receipt['checks']['requested_attributes']['instance_values_verified'] is False


def test_mismatched_evidence_missing_and_malformed_lists_are_not_silently_accepted():
    case = copy.deepcopy(next(c for c in CASES if c['error_type']=='evidence_mismatch' and c['pair_role']=='clean'))
    for value in ([], None, 's101:524189', [{'approved':True}]):
        case['plan']['evidence_refs'] = value
        assert any('EVIDENCE_BINDING_MISMATCH' in b for b in check(case)[0])


def test_source_qualified_evidence_identity_not_numeric_suffix_only():
    case = copy.deepcopy(next(c for c in CASES if c['error_type']=='evidence_mismatch' and c['pair_role']=='clean'))
    case['plan']['evidence_refs'] = [case['plan']['evidence_refs'][0].replace('s101:', 'other:')]
    assert any('EVIDENCE_BINDING_MISMATCH' in b for b in check(case)[0])


def test_unrequested_camelcase_word_is_not_an_attribute_obligation():
    case = copy.deepcopy(next(c for c in CASES if c['pair_role']=='clean' and c['error_type']=='control'))
    case['query'] += ' valueOfSounding is a term in the supplied document.'
    assert 'requested_attributes' not in check(case)[2]['checks']
