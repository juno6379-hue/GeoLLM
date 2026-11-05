"""Selection authority is original user context, never a model's available ref.

All geometries, bindings and coverage approvals are synthetic. No network/DB.
"""
import copy
import json
from types import SimpleNamespace

import pytest

from research.marine_geollm_scie.baselines import v2_runtime
from research.marine_geollm_scie.baselines.lossless_qec import compile_plan, validate_without_repair
from services.orchestrator.execution_validator import is_execution_authorized
from services.orchestrator.request_constraints import capture_request_constraints
from services.orchestrator.semantic_request_contract import check_semantic_request_contract
from shared.schemas.agent import DataBinding, ToolBinding

AREA_A = 'POLYGON((129 35,129.1 35,129.1 35.1,129 35.1,129 35))'
AREA_B = 'POLYGON((130 36,130.1 36,130.1 36.1,130 36.1,130 36))'
QUERY = 'Find wrecks intersecting the selected area.'
PLAN = {'action': 'search', 'intent': 'spatial_search', 'target_features': ['Wreck'],
        'attributes': [], 'spatial_relation': 'intersects', 'location_text': None,
        'radius_m': None, 'crs': 'EPSG:4326', 'tool_calls': [{'tool_id': 'spatial.query',
        'arguments': {'source': 's101', 'feature_types': ['Wreck'], 'crs': 'EPSG:4326',
                      'geometry_ref': 'available-area', 'relation': 'intersects',
                      'radius_m': None, 'analysis_type': 'feature_search_by_area'}}],
        'evidence_refs': [], 'missing_inputs': [], 'answer': ''}


@pytest.fixture
def native(monkeypatch):
    adapter = SimpleNamespace(layer_registry={}, build_bindings=lambda *a: SimpleNamespace(
        data_bindings=[DataBinding(dataset_id='s101', relation='synthetic.features', srid=4326,
                                  snapshot_version='test')],
        tool_bindings=[ToolBinding(tool_id='spatial.query', operation='feature_search_by_area')],
        blockers=[], warnings=[], inspected_relations={}))
    monkeypatch.setattr(v2_runtime, 'ResearchBindingAdapter', lambda *a: adapter)
    monkeypatch.setattr('services.orchestrator.spatial_coverage.assess_coverage',
                        lambda *a, **kw: {'status': 'COVERED', 'required': True})
    executor = object.__new__(v2_runtime.V2Executor)
    executor.reference_geometries = {'available-area': {'geometry_wkt': AREA_B,
        'crs': 'EPSG:4326', 'source_sha256': 'f' * 64}}
    return executor


def validate(native, context, query=QUERY, plan=None):
    compiled = compile_plan(copy.deepcopy(plan or PLAN), query=query)[0]
    before = compiled['qec'].slots.model_dump(mode='json')
    result = validate_without_repair(compiled,
        v2_runtime.validator_for(native, query=query, spatial_context=context))
    assert result.slots.model_dump(mode='json') == before
    return result


@pytest.mark.parametrize('count', [0, 1, 2])
@pytest.mark.parametrize('query', [QUERY, '선택한 영역과 교차하는 Wreck를 찾아줘',
                                 '지정된 다각형 안의 Wreck를 찾아줘'])
def test_available_geometry_never_creates_user_selection(native, count, query):
    result = validate(native, {'reference_candidates': [{}] * count}, query)
    assert not is_execution_authorized(result)
    assert result.readiness.value == 'NEEDS_USER_INPUT'
    assert 'NEEDS_USER_INPUT: MISSING_REFERENCE_GEOMETRY' in result.blockers


@pytest.mark.parametrize('count', [0, 1, 2])
def test_bound_reference_must_match_actual_selection(native, count):
    result = validate(native, {'geometry': AREA_A, 'crs': 'EPSG:4326',
                              'reference_candidates': [{}] * count})
    assert not is_execution_authorized(result)
    assert result.readiness.value == 'BLOCKED_CONFIG'
    assert 'BLOCKED_CONFIG: REQUEST_REFERENCE_MISMATCH' in result.blockers


def test_matching_selected_area_remains_executable(native):
    result = validate(native, {'geometry': AREA_B, 'crs': 'EPSG:4326'})
    assert is_execution_authorized(result)


def test_missing_original_reference_stays_unresolved(native):
    plan = copy.deepcopy(PLAN)
    plan['tool_calls'][0]['arguments'].pop('geometry_ref')
    result = validate(native, {}, plan=plan)
    assert not is_execution_authorized(result)


def test_named_reference_does_not_require_map_selection(native):
    result = validate(native, {}, query='Find Wrecks intersecting Alpha harbour boundary.')
    assert is_execution_authorized(result)


def test_definition_only_does_not_require_selected_area():
    qec = compile_plan(copy.deepcopy(PLAN), query=QUERY)[0]['qec']
    qec.route_plan['analysis_type'] = 'public_catalogue_document_lookup'
    blockers, checks = check_semantic_request_contract(qec,
        'Explain the definition of selected area.', {})
    assert blockers == [] and 'reference_selection' not in checks


def test_capture_is_deep_and_does_not_promote_later_binding(native):
    context = {'geometry': {'type': 'Polygon', 'coordinates': [[[129, 35], [129.1, 35],
        [129.1, 35.1], [129, 35.1], [129, 35]]]}, 'crs': 'EPSG:4326'}
    captured = capture_request_constraints(QUERY, context)
    context['geometry']['coordinates'][0][0][0] = 130
    assert json.loads(captured.context_json)['geometry']['coordinates'][0][0][0] == 129
    result = validate(native, json.loads(captured.context_json))
    assert 'BLOCKED_CONFIG: REQUEST_REFERENCE_MISMATCH' in result.blockers


def test_centroid_is_not_selected_full_polygon(native):
    native.reference_geometries['available-area']['geometry_wkt'] = 'POINT(130.05 36.05)'
    result = validate(native, {'geometry': AREA_B, 'crs': 'EPSG:4326'})
    assert 'BLOCKED_CONFIG: REQUEST_REFERENCE_MISMATCH' in result.blockers


@pytest.mark.parametrize('context,expected_calls', [({}, 2),
    ({'geometry': AREA_A, 'crs': 'EPSG:4326'}, 2),
    ({'geometry': AREA_B, 'crs': 'EPSG:4326'}, 4)])
def test_native_gate_preserves_b3_b4_control_and_lossless_treatments(native, tmp_path, context, expected_calls):
    from research.marine_geollm_scie.runners.matched_branches import freeze_initial, run_branches
    initial = tmp_path / 'initial.json'
    freeze_initial(initial, case_id='synthetic-selection', repeat=0, plan=PLAN, generation={})
    called = []
    rows = run_branches(initial, tmp_path / 'branches',
        reviewer=lambda p: {'plan': p, 'call': {'status': 'fixture'}},
        validator=v2_runtime.validator_for(native, query=QUERY, spatial_context=context),
        executor=lambda p: called.append(copy.deepcopy(p)) or {'status': 'fixture_no_sql'},
        query=QUERY, spatial_context=context)
    assert len(called) == expected_calls
    assert all(row['candidate_plan'] == PLAN for row in rows)
    assert rows[0]['execution_callback_invoked'] and rows[1]['execution_callback_invoked']
    for row in rows[2:]:
        assert row['execution_callback_invoked'] is (expected_calls == 4)
        assert row['validated_qecs'][0]['slots']['reference_geometry'] is None
        assert row['validated_qecs'][0]['slots']['geometry_ref'] == 'available-area'
        assert row['status'] == ('EXECUTOR_RETURNED' if expected_calls == 4 else 'VALIDATOR_BLOCKED')
