"""Process-local interventions on the *actual* production graph.

No production files, model outputs or GOLD are rewritten. Install only after
graph_source_scope and require_profile, inside a fresh isolated worker. Every
profile rebuilds the same production build_orchestrator_graph after wrapping
its original functions. The adapter does not supply a replacement pipeline.
"""
from __future__ import annotations

import functools
import hashlib
import importlib
import inspect
import json
import os
from pathlib import Path
import sys
import threading
import time
from urllib.parse import urlsplit

from .ablation_profiles import configuration, validate_configuration

AUTHORITY = 'ResearchAblationTransportOnly'


def require_isolation(snapshot: dict, *, environ=None, in_container=None):
    env = os.environ if environ is None else environ
    container = Path('/.dockerenv').exists() if in_container is None else in_container
    if not container or env.get('SCIE_MODEL_GRAPH') != '1':
        raise RuntimeError('Ablation requires isolated model worker')
    identity = snapshot.get('db_identity') or {}
    database = identity.get('database', '')
    if (snapshot.get('status') != 'LOADED_VERIFIED'
            or identity.get('container') != 'marine-scie-pilot-db'
            or not database.startswith('scie_') or not database.replace('_', '').isalnum()):
        raise RuntimeError('Verified research DB identity required')
    for key in ('S101_DB_URL', 'POSTGIS_URL'):
        url = urlsplit(env.get(key, ''))
        if url.hostname != identity['container'] or url.path != '/' + database:
            raise RuntimeError('Ablation research DB identity mismatch: ' + key)
    options = env.get('PGOPTIONS', '')
    if 'default_transaction_read_only=on' not in options or 'read_only=off' in options:
        raise RuntimeError('Ablation read-only floor required')
    if env.get('OLLAMA_BASE_URL') != 'http://marine-scie-model-proxy:11434':
        raise RuntimeError('Ablation isolated model proxy required')
    return {'db_identity': identity, 'read_only': True, 'model_proxy_only': True,
            'production_authority': False, 'independent_of_removed_component': True}


def _plain_normalization(self, query):
    return {'original_query': query or '', 'normalized_query': (query or '').strip(),
            'canonical_terms': [], 'candidate_contexts': [], 'matched_rules': [],
            'corrections': [], 'term_confidences': [], 'normalization_confidence': None,
            'requires_confirmation': False, 'research_ablation': 'ontology_enrichment_removed'}


def _no_semantic_binding(query, analysis, capabilities):
    return {'contract': 'research.ontology_enrichment_removed', 'term_bindings': [],
            'kg_seed_ids': [], 'kg_relations': [], 'capability_bindings': [],
            'target_features': [], 'maritime_terminology': {'candidates': []},
            'source_s101_mappings': [], 'unresolved_terminology': [],
            'limitations': ['Ontology enrichment disabled in isolated research profile']}


def _native_feature_only(self, input_term, *, purpose='execution'):
    # Exact catalogue vocabulary is source schema, not a learned/alias expansion.
    exact = input_term in self.catalogue_features
    return {'input_term': input_term, 'canonical_term': input_term,
            'resolved_features': ([{'feature_name': input_term, 'confidence': None,
                                    'source': 'native_catalogue_exact'}] if exact else []),
            'selected_feature': input_term if exact else None, 'geometry_types': [],
            'default_query_template': None, 'risk_context': [], 'nftc_codes': [],
            'numeric_code_status': 'UNBOUND_SOURCE_NAMESPACE', 'needs_clarification': False,
            'research_ablation': 'alias_mapping_removed'}


def _no_walk(nodes, edges, seeds):
    # Seed itself survives; no edge expansion is evaluated.
    ids = list(dict.fromkeys(s for s in seeds if s in nodes))
    return {key: 0 for key in ids}, {key: [key] for key in ids}


def _no_path_validation(context):
    return {'status': 'NOT_RUN_RESEARCH_ABLATION', 'path_count': None,
            'invalid_paths': [], 'validation_performed': False}


def _plain_slot_patch(self, patch, *, producer, source_ref=None, reason_code='MERGE', allow_clear=False):
    # Do not invent new fields or values. Retain transport typing but remove the
    # production revision/empty-value/approval-invalidation contract semantics.
    result = self.model_copy(deep=True)
    values = result.slots.model_dump()
    values.update({k: v for k, v in (patch or {}).items() if k in type(result.slots).model_fields})
    result.slots = type(result.slots)(**values)
    result.provenance.setdefault('research_ablation', {})['contract_semantics_removed'] = True
    return result


async def _skip_post_validation(state):
    from shared.schemas.agent import AgentStatus
    return {'status': AgentStatus.MAP_REPORT_GENERATING}


async def _skip_output_obligations(state):
    return {'status': state['status']}


class AblationController:
    def __init__(self, payload, snapshot):
        self.config = validate_configuration(payload)
        self.snapshot = snapshot
        self.floor = require_isolation(snapshot)
        self.hooks = {}
        self.events = []
        self._case = None
        self._lock = threading.Lock()
        self._original_codes = {}
        self._observed_frames = set()
        self._restore = []
        self._configured = False
        self._observer = None

    def begin_case(self, case_id, task_id):
        with self._lock:
            self._case = {'case_id': case_id, 'task_id': task_id}
            self.events = []
            self._observed_frames = set()
            self._observer = None

    def _event(self, hook, action, **extra):
        with self._lock:
            self.events.append({**(self._case or {}), 'hook': hook, 'action': action,
                                'monotonic_ns': time.monotonic_ns(), **extra})

    def _bind(self, owner, name, component, replacement=None, *, role='intervention'):
        original = getattr(owner, name)
        identifier = original.__module__ + '.' + original.__qualname__
        enabled = self.config['modules'][component]
        if identifier in self.hooks:
            raise RuntimeError('Duplicate ablation hook: ' + identifier)
        self.hooks[identifier] = {'component': component, 'enabled': enabled,
                                  'owner': getattr(owner, '__name__', str(owner)), 'attribute': name,
                                  'role': role,
                                  'source_sha256': hashlib.sha256(inspect.getsource(original).encode()).hexdigest()}
        if hasattr(original, '__code__'):
            self._original_codes[original.__code__] = identifier
        target = original if enabled else replacement
        if target is None:
            raise RuntimeError('Missing intervention for ' + identifier)
        def enter():
            self._event(identifier, 'ORIGINAL_DISPATCH' if enabled else 'BYPASS')
        if inspect.iscoroutinefunction(original):
            @functools.wraps(original)
            async def wrapped(*args, **kwargs):
                enter()
                return await target(*args, **kwargs)
        else:
            @functools.wraps(original)
            def wrapped(*args, **kwargs):
                enter()
                return target(*args, **kwargs)
        self._restore.append((owner, name, original))
        setattr(owner, name, wrapped)
        # Production modules use both module calls and from-import aliases.
        # Patch only exact identity aliases, never names or unrelated packages.
        for module_name, module in list(sys.modules.items()):
            if module is None or not module_name.startswith(('services.', 'shared.')):
                continue
            for key, value in list(vars(module).items()):
                if value is original:
                    self._restore.append((module, key, value))
                    setattr(module, key, wrapped)

    def _without_validator(self, qec, *, binding_adapter=None, request_constraints=None):
        require_isolation(self.snapshot)  # fail closed even if environment changed after warmup
        from shared.schemas.agent import PlanStatus
        from services.orchestrator import execution_validator as native
        adapter = binding_adapter or native.schema_binding_adapter
        current = qec.model_copy(deep=True)
        operation = current.route_plan.get('analysis_type')
        if operation in getattr(native, 'LOOKUP_OPERATIONS', ()):
            # FC definition/attribute source resolution used to disappear with
            # the decision function. Keep the exact production binding stage;
            # it resolves evidence but never grants native execution approval.
            current, blockers, warnings = native.prepare_lookup_bindings(current, adapter)
            current.blockers, current.warnings = list(blockers), list(warnings)
            binding_stage = 'prepare_lookup_bindings'
        else:
            binding = adapter.build_bindings(current.route_plan, current.slots.model_dump())
            current.data_bindings = binding.data_bindings
            current.tool_bindings = binding.tool_bindings
            current.blockers = list(binding.blockers)
            current.warnings = list(binding.warnings)
            binding_stage = 'schema_binding_adapter.build_bindings'
        # Source/schema binding remains a common floor. Never invent data/tool bindings.
        current.readiness = PlanStatus.BLOCKED_CONFIG if current.blockers else PlanStatus.EXECUTION_READY
        current.provenance.pop('execution_validation', None)
        current.provenance.pop('execution_scope_validation', None)
        current.provenance['research_ablation_authorization'] = {
            'authority': AUTHORITY, 'profile': self.config['configuration_id'],
            'input_hash': native._input_hash(current), 'production_authority': False,
            'retained_floor': 'source/schema bindings + isolated read-only DB',
            'binding_stage': binding_stage,
            'native_validator_called': False}
        current.route_plan.update(execution_ready=not current.blockers,
                                  status=current.readiness.value, route_plan_status=current.readiness.value)
        current.route_plan.pop('execution_validation', None)
        return current

    def _research_authorized(self, qec):
        require_isolation(self.snapshot)
        from shared.schemas.agent import PlanStatus, QueryExecutionContext
        from services.orchestrator import execution_validator as native
        if not isinstance(qec, QueryExecutionContext):
            return False
        receipt = qec.provenance.get('research_ablation_authorization') or {}
        if not receipt:
            # Place-resolution/agent-admission paths are explicitly retained
            # guards. Respect their real native decisions; do not relabel them
            # as research approval or create an unrelated denial side-effect.
            native_receipt = qec.provenance.get('execution_validation') or {}
            return (native_receipt.get('authority') == 'ExecutionValidator'
                    and native_receipt.get('input_hash') == native._input_hash(qec)
                    and not qec.blockers and qec.readiness == PlanStatus.EXECUTION_READY)
        return (receipt.get('authority') == AUTHORITY
                and receipt.get('profile') == self.config['configuration_id']
                and receipt.get('production_authority') is False
                and receipt.get('input_hash') == native._input_hash(qec)
                and not qec.blockers and qec.readiness == PlanStatus.EXECUTION_READY)

    def configure_graph(self, graph):
        if self._configured or graph.__name__ != 'services.orchestrator.graph':
            raise RuntimeError('Fresh actual production graph required')
        self._configured = True
        normalizer = importlib.import_module('services.orchestrator.query_normalizer')
        semantic = importlib.import_module('services.orchestrator.semantic_slot_binding')
        resolver = importlib.import_module('services.orchestrator.feature_resolver')
        kg = importlib.import_module('services.orchestrator.graph_rag_retriever')
        validation = importlib.import_module('services.validation_agent.agent')
        schemas = importlib.import_module('shared.schemas.agent')
        validator = importlib.import_module('services.orchestrator.execution_validator')
        for owner, name, component, replacement in [
            (normalizer.QueryNormalizer, 'normalize_with_debug', 'ontology', _plain_normalization),
            (semantic, 'bind_semantic_slots', 'ontology', _no_semantic_binding),
            (resolver.FeatureResolver, 'resolve', 'ontology', _native_feature_only),
            (kg, '_walk', 'bounded_kg', _no_walk),
            (validation, 'validate_graph_paths', 'bounded_kg', _no_path_validation),
            (schemas.QueryExecutionContext, 'merge_slot_patch', 'qec', _plain_slot_patch),
            (validator, 'validate_execution_context', 'validator', self._without_validator),
            (validator, 'is_execution_authorized', 'validator', self._research_authorized),
            (graph, 'validate_node', 'post_validation_recovery', _skip_post_validation),
            (graph, 'verify_output_obligations_node', 'post_validation_recovery', _skip_output_obligations),
        ]:
            self._bind(owner, name, component, replacement,
                       role='supporting_gate' if name == 'is_execution_authorized' else 'intervention')
        # Same builder/topology and original production node implementations.
        # Rebuilding is necessary because compiled LangGraph captures callables.
        graph.orchestrator_graph = graph.build_orchestrator_graph()
        return graph.orchestrator_graph

    def attach_observer(self, observer):
        """Chain the existing SQL/model observer, without replacing its telemetry."""
        original_profile = observer.profile
        self._observer = observer
        controller = self
        def profile(frame, action, arg):
            if action == 'call' and frame.f_code in controller._original_codes:
                with controller._lock:
                    first = frame not in controller._observed_frames
                    if first:
                        controller._observed_frames.add(frame)
                if first:
                    hook = controller._original_codes[frame.f_code]
                    controller._event(hook, 'ORIGINAL_BODY_ENTERED',
                                      disabled_leak=not controller.hooks[hook]['enabled'])
            return original_profile(frame, action, arg)
        observer.profile = profile
        return observer

    def case_receipt(self):
        rows = []
        for key, meta in self.hooks.items():
            events = [e for e in self.events if e['hook'] == key]
            bypass = sum(e['action'] == 'BYPASS' for e in events)
            invoked = sum(e['action'] == 'ORIGINAL_BODY_ENTERED' for e in events)
            dispatch = sum(e['action'] == 'ORIGINAL_DISPATCH' for e in events)
            status = ('LEAK' if not meta['enabled'] and invoked else
                      'REMOVED_AND_REACHED' if bypass else
                      'ACTIVE_AND_REACHED' if invoked or dispatch else 'NOT_REACHED')
            rows.append({'hook': key, **meta, 'bypass_calls': bypass,
                         'original_body_calls': invoked, 'original_dispatch_calls': dispatch, 'status': status})
        removed = [r for r in rows if not r['enabled'] and r['role'] == 'intervention']
        complete = bool(self._observer is not None and self._observer.complete
                        and not self._observer.instrumentation_issues)
        return {**(self._case or {}), 'configuration_id': self.config['configuration_id'],
                'module_receipts': rows, 'instrumentation_complete': complete,
                'leak_free': not any(r['status'] == 'LEAK' for r in rows) if complete else None,
                'disabled_component_reached': any(r['bypass_calls'] for r in removed),
                'intervention_identifiability': ('FULL_REFERENCE' if not removed else
                    'NOT_REACHED' if not any(r['bypass_calls'] for r in removed) else
                    'SCOPED_INTERVENTION_OBSERVED_COUPLING_REQUIRES_REVIEW'),
                'events': list(self.events), 'floor': self.floor,
                'recovery_removal_measured': False}

    def manifest(self):
        return {**self.config, 'actual_graph': 'services.orchestrator.graph.build_orchestrator_graph',
                'same_production_topology': True, 'hooks': self.hooks, 'floor': self.floor,
                'external_services_called_by_installer': False,
                'residual_guards': ['source/schema binding', 'readonly database', 'native data types',
                                    'agent admission', 'executor preflight', 'map/place validation'],
                'automatic_recovery_loop': 'NOT_IMPLEMENTED_IN_PRODUCTION_GRAPH'}


def install(profile: dict, snapshot: dict):
    """Return controller only when profile explicitly contains ablation config."""
    payload = profile.get('ablation')
    return None if payload is None else AblationController(payload, snapshot)
