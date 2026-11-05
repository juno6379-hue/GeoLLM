"""Independent spatial-task checks; fixtures never call DB, model or services."""
import copy
from types import SimpleNamespace

import psycopg2
import pytest
from shapely import wkt

from services.orchestrator.spatial_task_contract import compile_spatial_task, spatial_sql
from services.orchestrator import spatial_task_execution as execution


POLYGON = 'POLYGON((128 34,130 34,130 36,128 36,128 34))'


@pytest.mark.parametrize('query,operator', [
    ('Find the nearest 3 Wrecks from the selected point.', 'nearest'),
    ('Find Wrecks touching the selected area.', 'touches'),
    ('Find Wrecks intersecting the selected polygon.', 'intersects'),
    ('Find Wrecks within the selected polygon.', 'within'),
    ('Find Wrecks covered by the selected polygon.', 'covers'),
    ('Find Wrecks within 2 km.', 'dwithin'),
])
def test_predicates_preserve_requested_relation(query, operator):
    task = compile_spatial_task(query)
    assert task is not None and task['operator'] == operator
    assert task['target_features'] == ['Wreck']
    if operator == 'nearest':
        assert task['k'] == 3 and task['distance_m'] is None
    if operator in ('touches', 'intersects', 'within', 'covers'):
        assert task['requires_polygon'] is True


@pytest.mark.parametrize('query', [
    'Find the nearest 3.5 Wrecks from the selected point.',
    'Find the nearest -3 Wrecks from the selected point.',
    'Find the nearest 0 Wrecks from the selected point.',
    'Find the nearest 101 Wrecks from the selected point.',
])
def test_invalid_nearest_count_never_becomes_valid_default(query):
    task = compile_spatial_task(query)
    assert task is not None
    assert task['unsupported_composition'] or not 1 <= task['k'] <= 100


def test_explicit_word_count_is_preserved_or_requires_input():
    task = compile_spatial_task('Find the nearest three Wrecks from the selected point.')
    assert task is not None
    assert task['unsupported_composition'] or task['k'] == 3


def test_nearest_with_explicit_radius_cannot_ignore_radius():
    task = compile_spatial_task('Find the nearest 3 Wrecks within 5 km.')
    assert task is not None
    assert not task['unsupported_composition']
    assert task['distance_m'] == 5000 and task['k'] == 3
    assert 'ST_DWithin' in spatial_sql(task['operator'])


@pytest.mark.parametrize('query', [
    'Find the nearest 3 Wrecks intersecting the selected polygon.',
    'Find Wrecks within 2 km except Obstruction.',
    'Find Wrecks or RestrictedArea within 2 km.',
    'Find Wrecks within 2 km and explain the definition of RestrictedArea.',
])
def test_unimplemented_composition_retains_guard_instead_of_silent_subset(query):
    task = compile_spatial_task(query)
    assert task is not None and task['unsupported_composition'] is True


def test_explicit_restricted_area_is_never_rewritten_to_a_supported_target():
    task = compile_spatial_task('Find Wrecks and RestrictedArea within 2 km and compare them.')
    assert task['target_features'] == ['RestrictedArea', 'Wreck']
    assert task['comparison_required'] and not task['unsupported_composition']


def test_korean_nearest_count_and_polygon_reference_are_preserved():
    task = compile_spatial_task('선택한 다각형에서 가장 가까운 침선 세 개를 찾아줘')
    assert task['operator'] == 'nearest' and task['k'] == 3
    assert task['requires_polygon'] and not task['unsupported_composition']


@pytest.mark.parametrize('query', [
    'Find nearest Lighthouse and Wreck.',
    'Find Wrecks and Lighthouse within 2 km and compare them.',
    'Find nearest Wrecks and show their photos.',
    'Find Wrecks within 2 km and explain its attributes.',
    '부산항 2km의 침선과 제한구역을 찾아 비교해줘',
])
def test_mixed_facility_and_output_requests_cannot_be_silently_incomplete(query):
    task = compile_spatial_task(query)
    assert task is not None and task['unsupported_composition']
    if 'Lighthouse' in query:
        assert set(task['target_features']) == {'Lighthouse', 'Wreck'}
    if '제한구역' in query:
        assert any(row['literal'] == '제한구역' for row in task['unresolved_targets'])


def test_lighthouse_is_a_facility_concept_never_an_invented_fc_class():
    task = compile_spatial_task('Find nearest Lighthouse.')
    assert task['target_features'] == ['Lighthouse']
    assert task['target_kind'] == 'navigation_aid_source_records'
    assert not task['unsupported_composition']


def test_reference_lighthouse_is_not_an_extra_target():
    task = compile_spatial_task('Find nearest Wrecks from the Lighthouse.')
    assert task['target_features'] == ['Wreck']


def test_partial_compound_does_not_publish_one_child_approval_as_whole_request():
    task = compile_spatial_task('Find Wrecks and Obstruction within 2 km and compare them.')
    approved = {'readiness': 'EXECUTION_READY', 'route_plan': {'execution_ready': True},
                'provenance': {'coverage_validation': {'query_scope': 'SOURCE_CORPUS'}}}
    subtasks = [
        {'target': 'Obstruction', 'status': 'COMPLETED', 'qec': approved,
         'execution_attempted': True, 'execution_started': True, 'tool_called': True, 'sql_executed': True},
        {'target': 'Wreck', 'status': 'BLOCKED', 'execution_attempted': False,
         'execution_started': False, 'tool_called': False, 'sql_executed': False},
    ]
    result = execution._base({'task_id': 'partial-scope'}, 'PARTIAL', 'fixture', task, subtasks, [])
    assert result['search_execution']['status'] == 'PARTIAL'
    assert result['orchestrator_v2']['query_execution_context'].get('readiness') != 'EXECUTION_READY'
    assert result['task_results'][0]['qec'] == approved


def test_different_subtask_predicates_never_flatten_to_one():
    task = compile_spatial_task('Find Wrecks intersecting the selected polygon and Obstruction within 2 km.')
    assert task is not None and task['unsupported_composition'] is True


def test_two_targets_shared_predicate_and_comparison_preserved():
    task = compile_spatial_task('Find Wrecks and Obstruction within 2 km and compare them.')
    assert task['target_features'] == ['Obstruction', 'Wreck']
    assert task['operator'] == 'dwithin' and task['distance_m'] == 2000
    assert task['comparison_required'] is True and not task['unsupported_composition']


@pytest.mark.parametrize('query', [
    '부산항 2km의 침선과 장애물을 각각 찾아 차이를 설명해줘',
    'Find Wrecks and Obstruction within 2 km and explain their differences.',
])
def test_difference_request_preserves_comparison_obligation(query):
    task = compile_spatial_task(query)
    assert task['comparison_required'] and not task['unsupported_composition']
    assert set(task['target_features']) == {'Wreck', 'Obstruction'}


@pytest.mark.parametrize('query', ['What is a Wreck?', 'Explain the definition of Obstruction.', 'Find the definition of nearest.'])
def test_definition_request_is_not_spatial_execution(query):
    assert compile_spatial_task(query) is None


def test_sql_uses_full_geometry_and_closed_operator_vocabulary():
    nearest = spatial_sql('nearest')
    assert 'ST_Distance(f.geometry::geography,r.g::geography)' in nearest
    assert 'ST_Centroid' not in nearest
    assert 'ORDER BY distance_m, source_dataset_id, id' in nearest
    assert 'ST_Covers(r.g, f.geometry)' in spatial_sql('covers')
    assert 'ST_Touches(r.g, f.geometry)' in spatial_sql('touches')
    assert 'ST_Within(f.geometry, r.g)' in spatial_sql('within')
    with pytest.raises(ValueError):
        spatial_sql('intersects; DELETE FROM features')


@pytest.mark.parametrize('geometry,crs', [
    ('POINT(129 35)', 'EPSG:4326'),
    (POLYGON, 'EPSG:3857'),
    ('POLYGON((0 0,1 1,1 0,0 1,0 0))', 'EPSG:4326'),
    ('POLYGON((181 0,182 0,182 1,181 1,181 0))', 'EPSG:4326'),
    ('POLYGON EMPTY', 'EPSG:4326'),
])
def test_polygon_contract_rejects_points_crs_invalid_and_empty(geometry, crs):
    with pytest.raises(execution.RadiusProblem):
        execution._geometry(geometry, crs, polygon=True)


class Cursor:
    def __init__(self, conn): self.conn = conn; self.rows = []
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def execute(self, statement, params=None):
        self.conn.statements.append((statement, copy.deepcopy(params)))
        if 'HarbourAreaAdministrative' in statement:
            self.rows = copy.deepcopy(self.conn.boundaries)
        elif 'WITH r AS' in statement:
            target = params['targets'][0]
            if target in self.conn.fail_targets:
                raise psycopg2.OperationalError('fixture transport failure')
            self.rows = copy.deepcopy(self.conn.rows.get(target, []))
    def fetchall(self): return self.rows


class Connection:
    def __init__(self, rows=None, boundaries=None, fail_targets=()):
        self.rows = rows or {}; self.boundaries = boundaries or []
        self.fail_targets = fail_targets; self.statements = []; self.sessions = []
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def cursor(self, **kwargs): return Cursor(self)
    def set_session(self, **kwargs): self.sessions.append(kwargs)


def boundary(identifier='1'):
    return {'id': identifier, 'dataset_id': '7', 'dataset_version_id': '2',
            'geometry': POLYGON, 'geometry_identity': 'fixture_ewkb', 'attributes': {},
            'longitude': 129, 'latitude': 35}


def test_boundary_candidates_never_auto_select_even_single_candidate():
    conn = Connection(boundaries=[boundary()])
    with pytest.raises(execution.RadiusProblem) as raised:
        execution.resolve_boundary('항계 안의 Wreck', {'base_location': 'fixture port'}, conn)
    assert raised.value.code == 'REFERENCE_POLYGON_REQUIRED'
    assert len(raised.value.candidates) == 1
    assert raised.value.candidates[0]['requires_confirmation'] is True


def test_selected_polygon_reloaded_with_version_and_identity():
    row = boundary(); conn = Connection(boundaries=[row])
    spatial = {'place_id': 's101-boundary:1', 'place_version': execution._sha(row),
               'geometry': POLYGON, 'crs': 'EPSG:4326'}
    geom, _, resolution = execution.resolve_boundary('Find Wrecks within the selected polygon.', spatial, conn)
    assert geom.equals(wkt.loads(POLYGON)) and resolution['status'] == 'CONFIRMED_SELECTION'
    assert resolution['geometry_role'] == 'source_harbour_polygon_not_legal_boundary'


@pytest.mark.parametrize('change', [
    {'place_version': 'stale'},
    {'geometry': 'POLYGON((128 34,129 34,129 35,128 35,128 34))'},
    {'place_id': 's101-boundary:1 OR 1=1'},
])
def test_selected_boundary_tamper_never_executes(change):
    row = boundary(); conn = Connection(boundaries=[row])
    spatial = {'place_id': 's101-boundary:1', 'place_version': execution._sha(row),
               'geometry': POLYGON, 'crs': 'EPSG:4326', **change}
    with pytest.raises(execution.RadiusProblem):
        execution.resolve_boundary('Find Wrecks within the selected polygon.', spatial, conn)
    assert not any('WITH r AS' in sql for sql, _ in conn.statements)


def test_missing_area_remains_unresolved_with_no_candidate_selected():
    conn = Connection()
    with pytest.raises(execution.RadiusProblem) as raised:
        execution.resolve_boundary('Find Wrecks intersecting the selected area.', {}, conn)
    assert raised.value.code == 'MISSING_REFERENCE_GEOMETRY'
    assert conn.statements == []


def observed_row(target='Wreck', identifier='fixture:1', count=1):
    return {'id': identifier, 'feature_type_name': target, 'feature_type_code': 1,
            'source_dataset_id': '7', 'dataset_version_id': '2', 'attributes': {},
            'geometry': {'type': 'Point', 'coordinates': [129, 35]},
            'distance_m': 15, 'matched_count': count}


@pytest.fixture
def task_runtime(monkeypatch):
    conn = Connection()
    monkeypatch.setattr(execution.psycopg2, 'connect', lambda *a, **kw: conn)
    monkeypatch.setattr(execution, 'resolve_reference', lambda *a: ('POINT(129 35)', 'fixture', 'EPSG:4326', {'status': 'CONFIRMED_INPUT'}))
    layer = {'corpus_contract': {'source_dataset_ids': [7]}}
    monkeypatch.setattr(execution, 'SchemaBindingAdapter', lambda **kw: SimpleNamespace(layer_registry={'layers': {'fixture_layer': layer}}))
    monkeypatch.setattr(execution, 'assess_registered_radius_sources', lambda *a, **kw: {'selected': ('fixture_layer', layer), 'candidates': []})
    monkeypatch.setattr(execution, 'validate_execution_context', lambda qec, **kw: qec)
    monkeypatch.setattr(execution, 'is_execution_authorized', lambda qec: True)
    return conn, layer


def state(query='Find Wrecks within 2 km.'):
    return {'task_id': 'fixture-task', 'query': query, 'spatial_context': {}}


def test_normal_radius_receipt_and_empty_result_are_distinct(task_runtime):
    conn, _ = task_runtime
    conn.rows['Wreck'] = [observed_row()]
    result = execution.execute_spatial_task(state())
    assert result['status'] == 'COMPLETED' and result['structured_result']['count'] == 1
    assert result['search_execution']['sql_executed'] is True
    assert conn.sessions == [{'readonly': True, 'isolation_level': 'REPEATABLE READ'}]
    assert result['structured_result']['absence_certified'] is False
    conn.rows['Wreck'] = []
    empty = execution.execute_spatial_task(state())
    assert empty['status'] == 'COMPLETED' and empty['structured_result']['count'] == 0
    assert empty['search_execution']['sql_executed'] is True


def test_composite_keeps_each_target_and_comparison(task_runtime):
    conn, _ = task_runtime
    conn.rows = {'Wreck': [observed_row()], 'Obstruction': [observed_row('Obstruction', 'fixture:2')]}
    result = execution.execute_spatial_task(state('Find Wrecks and Obstruction within 2 km and compare them.'))
    assert result['status'] == 'COMPLETED'
    assert {s['target'] for s in result['structured_result']['subtasks']} == {'Wreck', 'Obstruction'}
    assert result['structured_result']['comparison']['status'] == 'COMPLETED'
    assert result['structured_result']['count'] == 2


def test_partial_source_preserves_success_and_unexecuted_target(task_runtime, monkeypatch):
    conn, layer = task_runtime; conn.rows['Wreck'] = [observed_row()]
    monkeypatch.setattr(execution, 'assess_registered_radius_sources', lambda layers, geom, targets, **kw: {
        'selected': ('fixture_layer', layer) if targets == ['Wreck'] else None, 'candidates': []})
    result = execution.execute_spatial_task(state('Find Wrecks and Obstruction within 2 km and compare them.'))
    assert result['status'] == 'PARTIAL' and result['structured_result']['count'] is None
    subtasks = {s['target']: s for s in result['structured_result']['subtasks']}
    assert subtasks['Wreck']['count'] == 1 and subtasks['Wreck']['sql_executed'] is True
    assert subtasks['Obstruction']['count'] is None and subtasks['Obstruction']['sql_executed'] is False
    assert result['structured_result']['comparison']['status'] == 'NOT_COMPLETED'


def test_validator_denial_has_no_target_sql(task_runtime, monkeypatch):
    conn, _ = task_runtime
    monkeypatch.setattr(execution, 'is_execution_authorized', lambda qec: False)
    result = execution.execute_spatial_task(state())
    assert result['status'] == 'BLOCKED' and result['structured_result']['count'] is None
    assert result['search_execution']['execution_attempted'] is False
    assert not any('WITH r AS' in sql for sql, _ in conn.statements)


def test_original_selection_is_captured_before_resolver_and_forwarded(task_runtime, monkeypatch):
    import json
    conn, _ = task_runtime
    original = state('Find Wrecks intersecting the selected polygon.')
    original['spatial_context'] = {'geometry': POLYGON, 'crs': 'EPSG:4326'}
    other = 'POLYGON((130 36,131 36,131 37,130 37,130 36))'
    captured = []

    def resolver(query, spatial, connection):
        spatial['geometry'] = other
        return wkt.loads(other), 'fixture candidate', {'status': 'CONFIRMED_INPUT'}

    def validator(qec, **kwargs):
        constraints = kwargs['request_constraints']
        captured.append(json.loads(constraints.context_json))
        assert constraints.query == original['query']
        assert captured[-1]['geometry'] == POLYGON
        return qec

    monkeypatch.setattr(execution, 'resolve_boundary', resolver)
    monkeypatch.setattr(execution, 'validate_execution_context', validator)
    monkeypatch.setattr(execution, 'is_execution_authorized', lambda qec: False)
    result = execution.execute_spatial_task(original)
    assert len(captured) == 1
    assert result['status'] == 'BLOCKED'
    for flag in ('execution_attempted', 'execution_started', 'tool_called', 'sql_executed'):
        assert result['search_execution'][flag] is False
    assert not any('WITH r AS' in sql for sql, _ in conn.statements)


def test_failed_sql_submission_preserves_attempt_and_unknown_server_execution(task_runtime):
    conn, _ = task_runtime; conn.fail_targets = {'Wreck'}
    result = execution.execute_spatial_task(state())
    assert result['status'] == 'FAILED'
    assert result['structured_result']['count'] is None
    assert result['search_execution']['execution_attempted'] is True
    assert result['search_execution']['tool_called'] is True
    assert result['search_execution']['sql_executed'] is None
    assert result['search_execution']['status'] != 'COMPLETED'


def test_truncated_non_nearest_results_are_partial(task_runtime):
    conn, _ = task_runtime; conn.rows['Wreck'] = [observed_row(count=1001)]
    result = execution.execute_spatial_task(state())
    assert result['status'] == 'PARTIAL'
    assert result['structured_result']['subtasks'][0]['truncated'] is True
    assert result['structured_result']['count'] is None


def test_failed_composite_retains_previous_success_and_failure_attempt(task_runtime):
    conn, _ = task_runtime
    conn.rows['Obstruction'] = [observed_row('Obstruction')]; conn.fail_targets = {'Wreck'}
    result = execution.execute_spatial_task(state('Find Wrecks and Obstruction within 2 km and compare them.'))
    assert result['status'] in ('FAILED', 'PARTIAL')
    subtasks = {s['target']: s for s in result['structured_result']['subtasks']}
    assert subtasks['Obstruction']['status'] == 'COMPLETED'
    assert subtasks['Wreck']['execution_attempted'] is True
    assert subtasks['Wreck']['sql_executed'] is None
    assert result['structured_result']['count'] is None
