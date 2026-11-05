"""Matched hook reachability is a prerequisite, not a component-effect score."""


def paired_intervention_coverage(reference_rows, intervention_rows, component):
    full = {row['case_id']: row for row in reference_rows}
    removed = {row['case_id']: row for row in intervention_rows}
    if len(full) != len(reference_rows) or len(removed) != len(intervention_rows) or full.keys() != removed.keys():
        raise ValueError('Paired ablation case membership mismatch')
    cases = []
    for case_id in full:
        original = full[case_id].get('ablation_receipt') or {}
        altered = removed[case_id].get('ablation_receipt') or {}
        known = all(receipt.get('instrumentation_complete') is True and receipt.get('leak_free') is True
                    for receipt in (original, altered))
        hooks = lambda receipt: {item['hook']: item for item in receipt.get('module_receipts', [])
                                 if item.get('component') == component and item.get('role') == 'intervention'}
        before, after = hooks(original), hooks(altered)
        paired, not_reached, unpaired, changed = [], [], [], []
        for hook in sorted(before.keys() | after.keys()):
            left, right = before.get(hook), after.get(hook)
            if left is None or right is None:
                unpaired.append(hook)
            elif (not left.get('source_sha256') or left['source_sha256'] != right.get('source_sha256')
                  or left.get('enabled') is not True or right.get('enabled') is not False):
                changed.append(hook)
            elif left.get('status') == 'ACTIVE_AND_REACHED' and right.get('status') == 'REMOVED_AND_REACHED':
                paired.append(hook)
            elif left.get('status') == right.get('status') == 'NOT_REACHED':
                not_reached.append(hook)
            else:
                unpaired.append(hook)
        measurable = known and bool(before) and bool(after) and not changed
        eligible = bool(measurable and paired and not unpaired)
        cases.append({'case_id': case_id, 'effect_eligible': eligible if measurable else None,
                      'paired_reached_hooks': paired, 'not_reached_hooks': not_reached,
                      'unpaired_reachability_hooks': unpaired, 'changed_or_unpinned_hooks': changed,
                      'status': 'PAIRED_REACHABLE' if eligible else 'NOT_REACHED' if measurable and not paired and not unpaired
                                else 'UNPAIRED_PATH' if measurable else 'UNMEASURED',
                      'scope': 'Observed hooks only; no claim that every implementation of the component was removed'})
    eligible = sum(c['effect_eligible'] is True for c in cases)
    unknown = sum(c['effect_eligible'] is None for c in cases)
    return {'version': 'paired_ablation_identifiability_v1', 'component': component,
            'all_case_count': len(cases), 'paired_effect_eligible_count': eligible,
            'not_reached_count': sum(c['status'] == 'NOT_REACHED' for c in cases),
            'unpaired_path_count': sum(c['status'] == 'UNPAIRED_PATH' for c in cases),
            'unmeasured_count': unknown,
            'effect_evaluation_ready': eligible > 0 and unknown == 0,
            'performance_effect': None, 'cases': cases,
            'denominator_policy': 'Report all-case operational outcomes separately; component-effect estimates use only paired reachable cases, preserving exclusions'}
