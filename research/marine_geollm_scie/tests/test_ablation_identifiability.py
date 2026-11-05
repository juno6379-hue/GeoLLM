import copy

import pytest

from research.marine_geollm_scie.evaluation.ablation_identifiability import paired_intervention_coverage


def row(disabled=False, reached=True):
    return {'case_id': 'C01', 'ablation_receipt': {'instrumentation_complete': True, 'leak_free': True,
        'module_receipts': [{'hook': 'qec.merge', 'component': 'qec', 'role': 'intervention',
            'source_sha256': 'fixed', 'enabled': not disabled,
            'status': ('REMOVED_AND_REACHED' if disabled else 'ACTIVE_AND_REACHED') if reached else 'NOT_REACHED'}]}}


def test_same_hook_reached_in_both_branches_is_effect_eligible_not_a_performance_score():
    result = paired_intervention_coverage([row()], [row(True)], 'qec')
    assert result['effect_evaluation_ready'] is True
    assert result['paired_effect_eligible_count'] == 1
    assert result['performance_effect'] is None


def test_unreached_case_does_not_count_as_zero_module_effect():
    result = paired_intervention_coverage([row(reached=False)], [row(True, False)], 'qec')
    assert not result['effect_evaluation_ready']
    assert result['not_reached_count'] == 1
    assert result['paired_effect_eligible_count'] == 0


def test_different_path_is_separate_from_unreached_pair():
    result = paired_intervention_coverage([row()], [row(True, False)], 'qec')
    assert result['unpaired_path_count'] == 1
    assert not result['effect_evaluation_ready']


@pytest.mark.parametrize('field,value', [('source_sha256', 'changed'), ('enabled', True), ('source_sha256', None)])
def test_changed_or_unknown_hook_identity_is_unmeasured(field, value):
    altered = row(True)
    altered['ablation_receipt']['module_receipts'][0][field] = value
    result = paired_intervention_coverage([row()], [altered], 'qec')
    assert result['unmeasured_count'] == 1
    assert result['cases'][0]['effect_eligible'] is None


def test_leak_or_missing_telemetry_never_proves_component_effect():
    for key, value in [('leak_free', False), ('instrumentation_complete', False)]:
        altered = row(True)
        altered['ablation_receipt'][key] = value
        assert paired_intervention_coverage([row()], [altered], 'qec')['unmeasured_count'] == 1


def test_membership_and_duplicates_rejected():
    other = copy.deepcopy(row(True)); other['case_id'] = 'C02'
    with pytest.raises(ValueError):
        paired_intervention_coverage([row()], [other], 'qec')
    with pytest.raises(ValueError):
        paired_intervention_coverage([row(), row()], [row(True)], 'qec')
