"""Independent checks of source-record identity, not real-world completeness."""
import copy
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from services.orchestrator import navigation_aid_corpus as nav
from services.orchestrator import spatial_task_execution as execution


class Cursor:
    def __init__(self, rows):
        self.rows = rows; self.calls = []; self.description = [(key,) for key in rows[0]]
    def execute(self, statement, params=None): self.calls.append((statement, params))
    def fetchall(self): return self.rows


def fixture():
    expected, targets = nav.inspect_navigation_aid_source((nav.ROOT/nav.SOURCE_ASSET).read_bytes())
    rows = [{**copy.deepcopy(row), 'layer_id':nav.DATASET_ID, 'geometry_valid': True,
             'provenance':{'source_asset':nav.SOURCE_ASSET, 'source_sha256':nav.SOURCE_SHA256, 'encoding':'cp949'}}
            for row in expected.values()]
    binding = SimpleNamespace(dataset_id=nav.DATASET_ID, relation=nav.RELATION, geometry_column='geometry', srid=4326)
    contract = {'kind':nav.KIND, 'source_asset':nav.SOURCE_ASSET, 'source_sha256':nav.SOURCE_SHA256, 'target_policy':nav.POLICY}
    return rows, targets, binding, contract


def test_full_source_membership_is_separate_from_lighthouse_selection():
    rows, targets, binding, contract = fixture()
    cursor = Cursor(rows)
    result = nav.verify_navigation_aid_corpus(cursor,binding,contract)
    assert result['status'] == 'VERIFIED'
    assert result['row_count'] == len(rows) == 314
    assert result['target_count'] == len(targets) == 49
    assert result['target_source_ids'] == [row['source_id'] for row in targets]
    assert result['absence_certified'] is False and result['real_world_complete'] is False
    assert result['facility_identity_scope'] == 'UNIQUE_SOURCE_AID_NUMBER_NO_S101_UNION'


@pytest.mark.parametrize('mutation', ['missing','extra','coordinate','properties','inactive','name',
                                     'provenance','geometry','layer','binding','policy'])
def test_source_or_ingested_identity_change_fails_closed(mutation):
    rows, _, binding, contract = fixture()
    if mutation == 'missing': rows.pop()
    elif mutation == 'extra': rows.append({**rows[0], 'source_id':'injected'})
    elif mutation == 'coordinate': rows[0]['latitude'] += 0.001
    elif mutation == 'properties': rows[0]['properties']['이름'] = 'altered'
    elif mutation == 'inactive': rows[0]['active'] = not rows[0]['active']
    elif mutation == 'name': rows[0]['name'] = 'altered'
    elif mutation == 'provenance': rows[0]['provenance']['source_sha256'] = '0'*64
    elif mutation == 'geometry': rows[0]['geometry_valid'] = False
    elif mutation == 'layer': rows[0]['layer_id'] = 'other'
    elif mutation == 'binding': binding.relation = 'untrusted.source'
    elif mutation == 'policy': contract['target_policy'] = 'all_lights'
    result = nav.verify_navigation_aid_corpus(Cursor(rows),binding,contract)
    assert result['status'] == 'UNVERIFIED'
    assert not result.get('target_source_ids')


def test_changed_original_file_fails_before_database_read(tmp_path):
    rows, _, binding, contract = fixture()
    path = tmp_path/nav.SOURCE_ASSET; path.parent.mkdir(parents=True)
    path.write_bytes(b'changed original')
    cursor = Cursor(rows)
    result = nav.verify_navigation_aid_corpus(cursor,binding,contract,root=tmp_path)
    assert result['status'] == 'UNVERIFIED' and not cursor.calls


@pytest.mark.parametrize('query', ['Find nearest Lighthouse.', '독도에서 가장 가까운 등대를 찾아줘'])
def test_unselected_navigation_source_never_opens_database(monkeypatch,query):
    connect = Mock(side_effect=AssertionError('Source selection must precede database access'))
    monkeypatch.setattr(execution.psycopg2, 'connect', connect)
    result = execution.execute_spatial_task({'task_id':'nav-audit','query':query})
    assert result['error_code'] == 'SOURCE_SELECTION_REQUIRED'
    assert result['search_execution']['execution_attempted'] is False
    connect.assert_not_called()
