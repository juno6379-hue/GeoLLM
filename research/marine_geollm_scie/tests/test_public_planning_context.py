import copy
import hashlib
import json

import pytest

from research.marine_geollm_scie.baselines.public_planning_context import (
    REFERENCE_INPUT, build_public_context, verified_anchor_references)
from research.marine_geollm_scie.baselines.tool_obligations import spatial_tool_obligation
from research.marine_geollm_scie.baselines.v2_runtime import V2Executor
from research.marine_geollm_scie.baselines.execution_dsl import ToolBlocked


def write_json(root, name, value):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding='utf-8')
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def pinned(tmp_path):
    source = {'places': [{'place_id': 'publisher:alpha', 'label': 'Alpha',
                          'aliases': ['Alpha East'], 'longitude': 129.1, 'latitude': 35.2,
                          'coordinate_role': 'published_reference_point'}]}
    source_hash = write_json(tmp_path, 'data/public_place_anchors.json', source)
    policy = {'version': 'public_reference_inputs.v1', 'contains_gold_answers': False,
              'source_path': 'data/public_place_anchors.json', 'source_sha256': source_hash,
              'entries': [{'source_id': 'publisher:alpha', 'crs': 'EPSG:4326',
                           'crs_basis': 'Explicit approved input CRS, not inferred.',
                           'selection_policy': 'Available, never selected automatically.'}],
              'approval_scope': 'Reference input only.'}
    policy_hash = write_json(tmp_path, REFERENCE_INPUT, policy)
    snapshot = {'files': [{'path': 'data/public_place_anchors.json', 'sha256': source_hash},
                          {'path': REFERENCE_INPUT, 'sha256': policy_hash}]}
    anchors = [{'source_id': 'publisher:alpha', 'name': 'Alpha', 'aliases': ['Alpha East'],
                'geometry': {'type': 'Point', 'coordinates': [129.1, 35.2]}}]
    return tmp_path, snapshot, anchors, source, policy


def repin_policy(fixture):
    root, snapshot, _, _, policy = fixture
    snapshot['files'][1]['sha256'] = write_json(root, REFERENCE_INPUT, policy)


def test_public_point_can_be_explicitly_bound_without_inventing_coordinates(pinned):
    root, snapshot, anchors, _, _ = pinned
    before = copy.deepcopy(anchors)
    references, policy = verified_anchor_references(root, snapshot, anchors)
    executor = object.__new__(V2Executor)
    executor.reference_geometries = references
    executor.catalogue = {'features': []}
    call = {'source': 'marine_places', 'feature_types': [], 'crs': 'EPSG:4326',
            'geometry_ref': 'source_anchor:publisher:alpha', 'relation': 'dwithin',
            'radius_m': 1300}
    actual = executor.spatial_arguments(call)
    assert actual['reference_geometry'] == 'POINT(129.1 35.2)'
    assert actual['radius_m'] == 1300 and actual['feature_types'] == []
    assert anchors == before and 'reference_geometry' not in call
    assert policy['path'] == REFERENCE_INPUT
    assert 'not target dataset coverage' in references[call['geometry_ref']]['coverage_scope']


def test_missing_selection_stays_missing_even_with_available_reference(pinned):
    root, snapshot, anchors, _, _ = pinned
    references, _ = verified_anchor_references(root, snapshot, anchors)
    context = build_public_context({'reference_geometries': references},
                                   {'spatial_context': None})
    assert context['map'] == {}
    record = context['reference_geometry_registry']['source_anchor:publisher:alpha']
    assert record['selection_status'] == 'AVAILABLE_REFERENCE_NOT_USER_SELECTION'
    assert 'geometry_wkt' not in record and record['geometry_type'] == 'POINT'
    executor = object.__new__(V2Executor)
    executor.reference_geometries = references
    with pytest.raises(ToolBlocked, match='MISSING_REFERENCE_GEOMETRY'):
        executor.reference({})


def test_no_crs_is_inferred_from_valid_longitude_latitude(pinned):
    pinned[4]['entries'][0]['crs'] = None
    repin_policy(pinned)
    with pytest.raises(ValueError, match='CRS policy'):
        verified_anchor_references(*pinned[:3])


def test_source_change_cannot_be_authorized_by_repinning_snapshot_only(pinned):
    root, snapshot, _, source, _ = pinned
    source['places'][0]['longitude'] += 0.01
    snapshot['files'][0]['sha256'] = write_json(root, 'data/public_place_anchors.json', source)
    with pytest.raises(ValueError, match='differs from approved input'):
        verified_anchor_references(*pinned[:3])


def test_profile_reference_cannot_switch_to_nearby_curated_point(pinned):
    pinned[2][0]['geometry']['coordinates'][0] += 0.01
    with pytest.raises(ValueError, match='differs from pinned source'):
        verified_anchor_references(*pinned[:3])


def test_source_receipt_and_new_policy_must_both_be_frozen(pinned):
    pinned[1]['files'].pop()
    with pytest.raises(ValueError, match='included in the source freeze'):
        verified_anchor_references(*pinned[:3])


def test_unapproved_anchor_not_silently_promoted(pinned):
    pinned[2][0]['source_id'] = 'publisher:unapproved'
    with pytest.raises(ValueError, match='no approved public reference'):
        verified_anchor_references(*pinned[:3])


def test_duplicate_source_or_profile_identity_rejected(pinned):
    pinned[2].append(copy.deepcopy(pinned[2][0]))
    with pytest.raises(ValueError, match='Duplicate profile'):
        verified_anchor_references(*pinned[:3])


@pytest.mark.parametrize('field', ['object_ids', 'distances', 'gold', 'expected_behavior'])
def test_policy_refuses_answer_fields(pinned, field):
    pinned[4][field] = ['answer']
    repin_policy(pinned)
    with pytest.raises(ValueError, match='answer-free'):
        verified_anchor_references(*pinned[:3])


@pytest.mark.parametrize('geometry', [
    'POINT(129.4 35.5)',
    'POLYGON((129 35,129.2 35,129.2 35.2,129 35.2,129 35))'])
def test_supplied_query_geometry_and_crs_preserved_without_centroid_conversion(geometry):
    case = {'spatial_context': {'geometry': geometry, 'crs': 'EPSG:4326',
                               'selected_feature': {'id': 101}, 'reference_geometries': {'unused': {}}}}
    before = copy.deepcopy(case)
    context = build_public_context({'coverage': {'s101': {'scope_verified': False}}}, case)
    assert context['map']['geometry'] == geometry
    assert context['map']['crs'] == 'EPSG:4326'
    assert context['source_scope']['s101']['scope_verified'] is False
    assert 'reference_geometries' not in context['map'] and case == before


def test_available_polygon_kept_as_exact_symbol_and_not_selected():
    polygon = 'POLYGON((129 35,130 35,130 36,129 36,129 35))'
    profile = {'reference_geometries': {'port-boundary': {
        'name': 'Example Port', 'geometry_wkt': polygon, 'crs': 'EPSG:4326',
        'object_ids': ['never expose'], 'distances': [100]}}}
    context = build_public_context(profile, {'spatial_context': {}})
    record = context['reference_geometry_registry']['port-boundary']
    assert record['geometry_type'] == 'POLYGON'
    assert context['map'] == {} and 'object_ids' not in record and 'distances' not in record
    executor = object.__new__(V2Executor)
    executor.reference_geometries = profile['reference_geometries']
    assert executor.reference({'geometry_ref': 'port-boundary'}) == polygon


def test_same_named_candidates_remain_separate_without_first_item_selection():
    refs = {key: {'name': 'Shared Harbour', 'geometry_wkt': f'POINT({lon} 35)',
                  'crs': 'EPSG:4326'} for key, lon in [('north', 129), ('south', 130)]}
    context = build_public_context({'reference_geometries': refs}, {'spatial_context': {}})
    assert set(context['reference_geometry_registry']) == {'north', 'south'}
    assert all(r['selection_status'] == 'AVAILABLE_REFERENCE_NOT_USER_SELECTION'
               for r in context['reference_geometry_registry'].values())
    assert context['map'] == {}


def test_bad_document_plan_is_still_rejected_not_rewritten_into_spatial_plan():
    plan = {'action': 'search', 'spatial_relation': 'dwithin',
            'tool_calls': [{'tool_id': 'catalogue.search', 'arguments': {'term': 'Example Harbour'}}]}
    original = copy.deepcopy(plan)
    assert spatial_tool_obligation('Find wrecks within 1300m of Example Harbour', plan)['status'] == 'REQUESTED_SPATIAL_TOOL_MISSING'
    assert plan == original
    assert spatial_tool_obligation('Find the definition of Wreck', {
        'action': 'explain', 'spatial_relation': 'none', 'tool_calls': plan['tool_calls']})['status'] == 'CHECKED'
