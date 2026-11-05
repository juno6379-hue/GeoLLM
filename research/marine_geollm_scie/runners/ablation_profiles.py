"""Explicitly scoped production-graph ablations (research only)."""
from __future__ import annotations

MODULES = ('ontology', 'bounded_kg', 'qec', 'validator', 'post_validation_recovery')
PROFILE_MODULE = {
    'full_p1': None,
    'without_ontology_enrichment': 'ontology',
    'without_bounded_kg': 'bounded_kg',
    'without_contract_semantics': 'qec',
    'without_native_validator': 'validator',
    'without_postvalidation': 'post_validation_recovery',
}
SCOPES = {
    'ontology': 'QueryNormalizer synonym/derived normalization, semantic-slot enrichment and FeatureResolver alias mapping; native FC exact feature remains',
    'bounded_kg': 'bounded BFS expansion and graph-path consistency check; direct one-hop seed bindings, raw documents, source catalogue and schema binding remain',
    'qec': 'merge_slot_patch empty-value protection, revision increment and approval invalidation; typed transport schema remains',
    'validator': 'validate_execution_context decision and readiness receipt; common prepare_lookup_bindings (including FC attribute provenance), source/schema binding and isolated read-only floor remain',
    'post_validation_recovery': 'graph validate_node and final output-obligation audit; no automatic production recovery loop exists at this freeze',
}
LIMITATIONS = [
    'These are bounded implementation interventions, not deletion of every ontology/QEC/validation-related line.',
    'Zero disabled-hook hits mean NOT_REACHED, not evidence of no component effect.',
    'Downstream guards and typed transports remain; blocked/runtime results can reflect component coupling.',
    'No automatic production recovery loop is removed; the joint postvalidation/recovery label is legacy evaluator taxonomy only.',
    'Research authorization receipts never represent production ExecutionValidator approval.',
]


def configuration(name: str) -> dict:
    if name not in PROFILE_MODULE:
        raise ValueError('Unknown ablation profile: ' + str(name))
    disabled = PROFILE_MODULE[name]
    return {
        'version': 'production_graph_scoped_ablation.v2',
        'configuration_id': name,
        'execution_kind': 'MODULE_ABLATION',
        'modules': {key: key != disabled for key in MODULES},
        'disabled_component': disabled,
        'intervention_scope': SCOPES.get(disabled, 'Unmodified production graph semantics; observation wrappers only'),
        'limitations': list(LIMITATIONS),
    }


def validate_configuration(payload: dict) -> dict:
    expected = configuration(payload.get('configuration_id'))
    for key in ('version', 'execution_kind', 'modules', 'disabled_component', 'intervention_scope'):
        if payload.get(key) != expected[key]:
            raise ValueError('Ablation configuration mismatch: ' + key)
    return expected
