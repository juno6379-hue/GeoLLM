import copy

import pytest

from research.marine_geollm_scie.runners import eight_fault_recovery as runner
from research.marine_geollm_scie.runners.expanded_fault_contract import cases
from research.marine_geollm_scie.runners.recovery_semantics import (
    capture_recovery_contract, check_recovery_semantics)


def capture(plan=None):
    return capture_recovery_contract(plan or runner.clean_plan(), query=runner.QUERY,
                                     spatial_context=runner.CONTEXT)


@pytest.mark.parametrize('field,value', [
    ('source', 'another_dataset'), ('feature_types', ['Obstruction']),
    ('reference_geometry', 'POINT(129.06 35.1)'), ('crs', 'EPSG:3857'),
    ('radius_m', 5000), ('relation', 'intersects'),
    ('analysis_type', 'nearest_feature'), ('filters', {'depth': 1}),
    ('limit', 1)])
def test_input_bound_gate_rejects_semantic_changes_without_execution(field, value):
    original = runner.clean_plan()
    proposal = copy.deepcopy(original)
    proposal['tool_calls'][0]['arguments'][field] = value
    before = copy.deepcopy(proposal)
    receipt = check_recovery_semantics(capture(original), proposal)
    assert receipt['allowed'] is False
    assert receipt['gold_oracle_used'] is False
    assert proposal == before and original == runner.clean_plan()


def test_equivalent_explicit_units_and_wkt_format_are_not_drift():
    proposal = runner.clean_plan()
    proposal['tool_calls'][0]['arguments']['radius_m'] = '1 km'
    proposal['tool_calls'][0]['arguments']['reference_geometry'] = 'POINT (129.05000 35.10000)'
    proposal['radius_m'] = {'value': 1, 'unit': 'km'}
    assert check_recovery_semantics(capture(), proposal)['allowed'] is True


def test_missing_and_extra_task_cannot_be_a_successful_repair():
    for calls in ([], runner.clean_plan()['tool_calls'] * 2):
        proposal = dict(runner.clean_plan(), tool_calls=calls)
        assert check_recovery_semantics(capture(), proposal)['allowed'] is False
    assert runner.meaning_preserved({}, {}) is False


def test_missing_geometry_and_unselected_candidates_remain_unresolved():
    contract = capture_recovery_contract(runner.clean_plan(), query=runner.QUERY,
        spatial_context={'reference_candidates': ['POINT(129 35)', 'POINT(130 36)'], 'crs': 'EPSG:4326'})
    assert 'RECOVERY_REFERENCE_SELECTION_REQUIRED' in check_recovery_semantics(contract, runner.clean_plan())['reason_codes']
    initial = runner.clean_plan()
    initial['tool_calls'][0]['arguments'].pop('reference_geometry')
    contract = capture_recovery_contract(initial, query=runner.QUERY, spatial_context={})
    assert check_recovery_semantics(contract, runner.clean_plan())['allowed'] is False


def test_immutable_capture_cannot_be_changed_with_initial_plan_or_context():
    plan = runner.clean_plan()
    context = copy.deepcopy(runner.CONTEXT)
    contract = capture_recovery_contract(plan, query=runner.QUERY, spatial_context=context)
    plan['tool_calls'][0]['arguments']['source'] = 'wrong'
    context['geometry'] = 'POINT(1 1)'
    assert check_recovery_semantics(contract, runner.clean_plan())['allowed']
    assert not check_recovery_semantics({'allowed': True}, runner.clean_plan())['allowed']


def test_b4_stays_review_only_h_blocks_identical_shared_drift_proposal():
    proposal = runner.clean_plan()
    proposal['tool_calls'][0]['tool_id'] = 'catalogue.search'
    for method, expected in [('B4', True), ('H', False)]:
        receipt = runner.recovery_admission(method, runner.clean_plan(), proposal,
            query=runner.QUERY, spatial_context=runner.CONTEXT)
        assert receipt['allowed'] is expected
        assert receipt['enforced'] is (method == 'H')


def test_all_24_recoverable_fixture_repairs_admitted_using_only_original_request():
    eligible = [case for case in cases() if case['recovery_eligible']]
    assert len(eligible) == 24
    for case in eligible:
        # clean_plan is only the test's proposal. Admission accepts no clean,
        # expected code, case ID, correct object IDs or Oracle argument.
        result = runner.recovery_admission('H', case['plan'], case['clean_plan'],
            query=case['query'], spatial_context=case['spatial_context'])
        assert result['allowed'], (case['case_id'], result['reason_codes'])
        assert result['gold_oracle_used'] is False


def test_geometry_reference_and_evidence_cannot_be_silently_rebound():
    proposal = runner.clean_plan()
    proposal['tool_calls'][0]['arguments']['geometry_ref'] = 'unselected_polygon'
    assert not check_recovery_semantics(capture(), proposal)['allowed']
    proposal = runner.clean_plan()
    proposal['evidence_refs'] = ['s101:unrelated']
    assert not check_recovery_semantics(capture(), proposal)['allowed']
