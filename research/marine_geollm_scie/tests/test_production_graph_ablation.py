import asyncio
import copy
import json
import socket
import sys
from types import SimpleNamespace

import pytest

from research.marine_geollm_scie.runners import ablation_profiles as profiles
from research.marine_geollm_scie.runners import production_graph_ablation as adapter
from research.marine_geollm_scie.runners import controlled_ablation as runner


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError('Network/model/DB access forbidden in offline ablation tests')
    monkeypatch.setattr(socket.socket, 'connect', forbidden)


def snapshot():
    return {'status': 'LOADED_VERIFIED', 'db_identity': {'container': 'marine-scie-pilot-db', 'database': 'scie_development_v1'}}


def environment():
    return {'SCIE_MODEL_GRAPH': '1', 'S101_DB_URL': 'postgresql://u:p@marine-scie-pilot-db/scie_development_v1',
            'POSTGIS_URL': 'postgresql://u:p@marine-scie-pilot-db/scie_development_v1',
            'PGOPTIONS': '-c default_transaction_read_only=on',
            'OLLAMA_BASE_URL': 'http://marine-scie-model-proxy:11434'}


@pytest.mark.parametrize('name', list(profiles.PROFILE_MODULE))
def test_exactly_one_scoped_component_differs(name):
    value = profiles.configuration(name)
    assert profiles.validate_configuration(value) == value
    assert sum(not flag for flag in value['modules'].values()) == (name != 'full_p1')
    changed = copy.deepcopy(value); changed['modules']['qec'] = not changed['modules']['qec']
    with pytest.raises(ValueError):
        profiles.validate_configuration(changed)


@pytest.mark.parametrize('key,value', [('SCIE_MODEL_GRAPH', '0'), ('S101_DB_URL', 'postgresql://production/geollm'),
    ('POSTGIS_URL', 'postgresql://u:p@marine-scie-pilot-db/production'), ('PGOPTIONS', ''),
    ('PGOPTIONS', '-c default_transaction_read_only=on -c default_transaction_read_only=off'),
    ('OLLAMA_BASE_URL', 'http://localhost:11434')])
def test_floor_rejects_operational_or_mutable_environment(key, value):
    env = environment(); env[key] = value
    with pytest.raises(RuntimeError):
        adapter.require_isolation(snapshot(), environ=env, in_container=True)


def test_floor_requires_actual_container_and_snapshot_identity():
    assert adapter.require_isolation(snapshot(), environ=environment(), in_container=True)['read_only']
    with pytest.raises(RuntimeError):
        adapter.require_isolation(snapshot(), environ=environment(), in_container=False)
    changed = snapshot(); changed['db_identity']['database'] = 'geollm'
    with pytest.raises(RuntimeError):
        adapter.require_isolation(changed, environ=environment(), in_container=True)


def controller(monkeypatch, name):
    monkeypatch.setattr(adapter, 'require_isolation', lambda *args, **kwargs: {'read_only': True})
    value = adapter.AblationController(profiles.configuration(name), snapshot())
    value.begin_case('D01', 'task-1')
    return value


def original(value):
    return value + 1


def disabled(value):
    return value


def test_bypass_does_not_execute_original_and_observer_chains(monkeypatch):
    c = controller(monkeypatch, 'without_ontology_enrichment')
    owner = SimpleNamespace(operation=original)
    c._bind(owner, 'operation', 'ontology', disabled)
    observed = []
    observer = SimpleNamespace(profile=lambda *args: observed.append(args[1]), complete=True, instrumentation_issues=[])
    c.attach_observer(observer)
    sys.setprofile(observer.profile)
    try:
        assert owner.operation(4) == 4
    finally:
        sys.setprofile(None)
    receipt = c.case_receipt()
    assert observed and receipt['leak_free']
    assert receipt['module_receipts'][0]['status'] == 'REMOVED_AND_REACHED'
    assert receipt['module_receipts'][0]['original_body_calls'] == 0


def test_uncaught_original_alias_is_a_leak(monkeypatch):
    c = controller(monkeypatch, 'without_ontology_enrichment')
    owner = SimpleNamespace(operation=original)
    c._bind(owner, 'operation', 'ontology', disabled)
    observer = SimpleNamespace(profile=lambda *args: None, complete=True, instrumentation_issues=[])
    c.attach_observer(observer)
    sys.setprofile(observer.profile)
    try:
        assert original(4) == 5
    finally:
        sys.setprofile(None)
    assert c.case_receipt()['leak_free'] is False
    assert c.case_receipt()['module_receipts'][0]['status'] == 'LEAK'


def test_missing_observer_cannot_claim_leak_free_or_removal_effect(monkeypatch):
    c = controller(monkeypatch, 'without_contract_semantics')
    c._bind(SimpleNamespace(operation=original), 'operation', 'qec', disabled)
    receipt = c.case_receipt()
    assert receipt['leak_free'] is None
    assert receipt['intervention_identifiability'] == 'NOT_REACHED'


def test_full_profile_preserves_actual_result(monkeypatch):
    c = controller(monkeypatch, 'full_p1')
    owner = SimpleNamespace(operation=original)
    c._bind(owner, 'operation', 'ontology', disabled)
    assert owner.operation(5) == original(5) == 6
    assert c.case_receipt()['intervention_identifiability'] == 'FULL_REFERENCE'


def test_no_bfs_keeps_seed_and_never_expands_edges():
    assert adapter._no_walk({'a': {}, 'b': {}}, [{'subject_id': 'a', 'object_id': 'b'}], ['a', 'missing']) == ({'a': 0}, {'a': ['a']})
    assert adapter._no_path_validation({})['status'] == 'NOT_RUN_RESEARCH_ABLATION'


def test_ontology_ablation_keeps_native_fc_without_alias_invention():
    owner = SimpleNamespace(catalogue_features={'Wreck'})
    assert adapter._native_feature_only(owner, 'Wreck')['selected_feature'] == 'Wreck'
    assert adapter._native_feature_only(owner, '침선')['selected_feature'] is None
    assert adapter._no_semantic_binding('침선', {}, [])['target_features'] == []
    assert adapter._plain_normalization(None, ' 침선 ')['normalized_query'] == '침선'


def test_contract_semantics_removed_but_values_not_repaired():
    from shared.schemas.agent import QueryExecutionContext, ExecutionSlots, PlanStatus
    qec = QueryExecutionContext(slots=ExecutionSlots(distance_m=5000), revision=3,
                               readiness=PlanStatus.EXECUTION_READY, provenance={'execution_validation': {'old': True}})
    result = adapter._plain_slot_patch(qec, {'distance_m': None}, producer='test')
    assert result.slots.distance_m is None and qec.slots.distance_m == 5000
    assert result.revision == 3 and result.provenance['execution_validation'] == {'old': True}
    normal = qec.merge_slot_patch({'distance_m': 2000}, producer='test')
    assert normal.revision == 4 and 'execution_validation' not in normal.provenance


def inputs(tmp_path):
    base = tmp_path / 'base.json'; base.write_text(json.dumps({'model_digests': {'qwen2.5:1.5b': 'model-a'}}))
    snap = tmp_path / 'snapshot.json'; snap.write_text(json.dumps(snapshot()))
    benchmark = tmp_path / 'cases.jsonl'; benchmark.write_text(json.dumps({'case_id': 'D01', 'query': 'native query'}) + '\n')
    return base, snap, benchmark


def prepare(tmp_path):
    base, snap, benchmark = inputs(tmp_path)
    output = tmp_path / 'fresh'
    manifest = runner.prepare(base, snap, benchmark, output, gold_sha256='a'*64,
                              evaluation_contract_sha256='b'*64, budget_sha256='c'*64)
    return output, manifest


def test_preparation_fresh_profiles_same_inputs_and_no_reuse(tmp_path):
    out, manifest = prepare(tmp_path)
    assert len(manifest['profiles']) == 6 and manifest['observations_expected'] == 6
    assert manifest['status'] == 'PREPARED_NOT_EXECUTED'
    profiles_read = [json.loads((out / (name+'.json')).read_text()) for name in profiles.PROFILE_MODULE]
    assert len({p['ablation']['benchmark_sha256'] for p in profiles_read}) == 1
    assert len({p['ablation']['gold_sha256'] for p in profiles_read}) == 1
    with pytest.raises(FileExistsError):
        runner.prepare('unused', 'unused', 'unused', out, gold_sha256='a'*64, evaluation_contract_sha256='b'*64, budget_sha256='c'*64)


def test_holdout_rejected_before_file_read(tmp_path):
    with pytest.raises(ValueError, match='Holdout'):
        runner.prepare('unused', 'unused', tmp_path/'holdout_never_read.jsonl', tmp_path/'out',
                       gold_sha256='a'*64, evaluation_contract_sha256='b'*64, budget_sha256='c'*64)


def test_actual_runner_uses_six_fresh_launches_and_requires_receipts(tmp_path):
    out, manifest = prepare(tmp_path)
    launched = []
    def fake_launcher(destination, snapshot_path, profile_path, benchmark):
        name = json.loads(open(profile_path).read())['ablation']['configuration_id']
        launched.append(name)
        path = __import__('pathlib').Path(destination); path.mkdir()
        receipt = {'configuration_id': name, 'case_id': 'D01', 'instrumentation_complete': True,
                   'leak_free': True, 'disabled_component_reached': name != 'full_p1', 'module_receipts': [{'hook': 'actual'}]}
        (path/'production_rows.jsonl').write_text(json.dumps({'case_id': 'D01', 'ablation_receipt': receipt})+'\n')
        (path/'model_graph_manifest.json').write_text(json.dumps({'worker_status': 'EXECUTION_OBSERVED', 'source_unchanged_after': True,
                                                               'source_hashes': {'services/graph.py': 'fixed'}}))
    result = runner.execute(out, launcher=fake_launcher)
    assert launched == list(profiles.PROFILE_MODULE)
    assert result['status'] == 'COLLECTED_PENDING_PAIRED_EVALUATION'
    with pytest.raises(ValueError, match='No reuse'):
        runner.execute(out, launcher=fake_launcher)


def test_missing_observation_receipt_fails_preserving_raw(tmp_path):
    out, manifest = prepare(tmp_path)
    def fake_launcher(destination, *args):
        path = __import__('pathlib').Path(destination); path.mkdir()
        (path/'production_rows.jsonl').write_text('{"case_id":"D01"}\n')
    with pytest.raises(RuntimeError, match='receipt'):
        runner.execute(out, launcher=fake_launcher)
    assert (out/'full_p1'/'production_rows.jsonl').read_text() == '{"case_id":"D01"}\n'
    assert json.loads((out/'manifest.json').read_text())['status'] == 'FAILED_PRESERVED'


def test_native_validator_removed_receipt_is_not_production_authority(monkeypatch):
    from shared.schemas.agent import QueryExecutionContext, ExecutionSlots
    import services.orchestrator as package
    c = controller(monkeypatch, 'without_native_validator')
    calls = []
    def bind(plan, slots):
        calls.append((plan, slots))
        return SimpleNamespace(data_bindings=[], tool_bindings=[], blockers=[], warnings=[])
    fake = SimpleNamespace(schema_binding_adapter=SimpleNamespace(build_bindings=bind),
        _input_hash=lambda value: str(value.slots.distance_m))
    monkeypatch.setattr(package, 'execution_validator', fake, raising=False)
    qec = QueryExecutionContext(slots=ExecutionSlots(distance_m=-1),
                               provenance={'execution_validation': {'authority': 'ExecutionValidator'}})
    result = c._without_validator(qec)
    assert calls and result.slots.distance_m == -1  # no semantic correction
    assert 'execution_validation' not in result.provenance
    assert result.provenance['research_ablation_authorization']['authority'] == adapter.AUTHORITY
    assert c._research_authorized(result)
    result.slots.distance_m = 100
    assert not c._research_authorized(result)  # common receipt-binding floor remains
    assert not c._research_authorized(qec)
    from shared.schemas.agent import PlanStatus
    retained = QueryExecutionContext(slots=ExecutionSlots(distance_m=3000), readiness=PlanStatus.EXECUTION_READY,
        provenance={'execution_validation': {'authority': 'ExecutionValidator', 'input_hash': '3000.0'}})
    assert c._research_authorized(retained)
    assert 'research_ablation_authorization' not in retained.provenance


def test_schema_failure_remains_floor_and_environment_change_fails_closed(monkeypatch):
    from shared.schemas.agent import QueryExecutionContext
    import services.orchestrator as package
    c = controller(monkeypatch, 'without_native_validator')
    fake = SimpleNamespace(schema_binding_adapter=SimpleNamespace(build_bindings=lambda *a: SimpleNamespace(
        data_bindings=[], tool_bindings=[], blockers=['SCHEMA_UNAVAILABLE'], warnings=[])), _input_hash=lambda q: 'hash')
    monkeypatch.setattr(package, 'execution_validator', fake, raising=False)
    result = c._without_validator(QueryExecutionContext())
    assert result.blockers == ['SCHEMA_UNAVAILABLE'] and not c._research_authorized(result)
    def reject(*args, **kwargs):
        raise RuntimeError('environment changed')
    monkeypatch.setattr(adapter, 'require_isolation', reject)
    with pytest.raises(RuntimeError, match='environment changed'):
        c._research_authorized(result)


def test_fc_attribute_binding_survives_removal_with_same_native_source_and_no_native_approval(monkeypatch):
    from shared.schemas.agent import QueryExecutionContext
    from services.orchestrator import execution_validator as native
    c = controller(monkeypatch, 'without_native_validator')
    def generic_must_not_be_used(*args):
        raise AssertionError('Special FC binding must not fall through generic schema binding')
    binder = SimpleNamespace(tool_registry={'tools': {'catalogue.attribute_lookup': {
        'operation': 'public_catalogue_attribute_lookup', 'source': 'data/s101_feature_catalogue_v2_parsed.json'}}},
        build_bindings=generic_must_not_be_used)
    qec = QueryExecutionContext(original_query='Explain colour attribute codes of LightAllAround.',
        route_plan={'analysis_type': 'public_catalogue_attribute_lookup'})
    full = native.validate_execution_context(qec, binding_adapter=binder)
    assert native.is_execution_authorized(full)
    removed = c._without_validator(qec, binding_adapter=binder)
    assert removed.data_bindings == full.data_bindings
    assert removed.tool_bindings == full.tool_bindings
    assert removed.provenance['catalogue_attribute'] == full.provenance['catalogue_attribute']
    assert removed.provenance['catalogue_attribute']['attribute_code'] == 'colour'
    assert removed.provenance['catalogue_attribute']['locators']
    assert removed.provenance['research_ablation_authorization']['binding_stage'] == 'prepare_lookup_bindings'
    assert 'execution_validation' not in removed.provenance
    assert not native.is_execution_authorized(removed)
    assert c._research_authorized(removed)
    assert qec.data_bindings == [] and qec.provenance == {}


def test_removed_validator_still_rejects_missing_fc_source_binding(monkeypatch):
    from shared.schemas.agent import QueryExecutionContext
    from services.orchestrator import execution_validator as native
    c = controller(monkeypatch, 'without_native_validator')
    binder = SimpleNamespace(tool_registry={'tools': {}})
    qec = QueryExecutionContext(original_query='Explain colour attribute codes of LightAllAround.',
        route_plan={'analysis_type': 'public_catalogue_attribute_lookup'})
    removed = c._without_validator(qec, binding_adapter=binder)
    assert removed.blockers and not removed.data_bindings
    assert not c._research_authorized(removed)
    assert not native.is_execution_authorized(removed)


def test_graph_builder_uses_intercepted_nodes_not_an_alternative_pipeline(monkeypatch):
    c = controller(monkeypatch, 'without_postvalidation')
    # Exercise the real adapter configuration/rebuild protocol without importing
    # production singleton dependencies or making model/DB calls.
    class Normalizer:
        def normalize_with_debug(self, query): return {'normalized_query': query}
    class Resolver:
        def resolve(self, query): return query
    class QEC:
        def merge_slot_patch(self, patch, **kwargs): return self
    def binding(*args): return {'target_features': []}
    def walk(*args): return ({}, {})
    def paths(*args): return {'status': 'PASS'}
    def validate(qec, **kwargs): return qec
    def authorized(qec): return True
    async def validate_node(state): return {'status': 'ORIGINAL_VALIDATION'}
    async def verify_output_obligations_node(state): return {'status': 'ORIGINAL_AUDIT'}
    graph = SimpleNamespace(__name__='services.orchestrator.graph', validate_node=validate_node,
                            verify_output_obligations_node=verify_output_obligations_node)
    builders = []
    def build():
        builders.append(True)
        return (graph.validate_node, graph.verify_output_obligations_node)
    graph.build_orchestrator_graph = build
    fake_modules = {
        'services.orchestrator.query_normalizer': SimpleNamespace(QueryNormalizer=Normalizer),
        'services.orchestrator.semantic_slot_binding': SimpleNamespace(bind_semantic_slots=binding),
        'services.orchestrator.feature_resolver': SimpleNamespace(FeatureResolver=Resolver),
        'services.orchestrator.graph_rag_retriever': SimpleNamespace(_walk=walk),
        'services.validation_agent.agent': SimpleNamespace(validate_graph_paths=paths),
        'shared.schemas.agent': SimpleNamespace(QueryExecutionContext=QEC),
        'services.orchestrator.execution_validator': SimpleNamespace(validate_execution_context=validate, is_execution_authorized=authorized),
    }
    monkeypatch.setattr(adapter.importlib, 'import_module', fake_modules.__getitem__)
    compiled = c.configure_graph(graph)
    assert builders == [True] and len(c.hooks) == 10
    # These adapters contain no IO/await suspension. Drive the coroutine directly
    # so Windows event-loop socketpair creation does not weaken the no-network fixture.
    coroutine = compiled[1]({'status': 'FAILED'})
    with pytest.raises(StopIteration) as returned:
        coroutine.send(None)
    assert returned.value.value == {'status': 'FAILED'}
    assert c.case_receipt()['disabled_component_reached'] is True
    with pytest.raises(RuntimeError, match='Fresh'):
        c.configure_graph(graph)
