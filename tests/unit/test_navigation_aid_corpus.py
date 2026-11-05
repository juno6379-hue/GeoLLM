import copy
import hashlib
from types import SimpleNamespace

import pytest

from services.orchestrator import navigation_aid_corpus as corpus


class Cursor:
    description = []
    def __init__(self, rows):
        self.rows = rows
        self.sql = []
    def execute(self, sql):
        self.sql.append(sql)
    def fetchall(self):
        return self.rows


def fixture():
    raw = (corpus.ROOT / corpus.SOURCE_ASSET).read_bytes()
    expected, targets = corpus.inspect_navigation_aid_source(raw)
    rows = []
    for source in expected.values():
        row = {key: value for key, value in source.items() if key != 'source_line'}
        row.update(layer_id=corpus.DATASET_ID, geometry_valid=True,
            provenance=dict(source_asset=corpus.SOURCE_ASSET, source_sha256=corpus.SOURCE_SHA256, encoding='cp949'))
        rows.append(row)
    binding = SimpleNamespace(dataset_id=corpus.DATASET_ID, relation=corpus.RELATION,
                              geometry_column='geometry', srid=4326)
    contract = dict(kind=corpus.KIND, source_asset=corpus.SOURCE_ASSET,
                    source_sha256=corpus.SOURCE_SHA256, target_policy=corpus.POLICY)
    return raw, rows, binding, contract, targets


def test_frozen_source_independent_coordinate_and_selection_policy():
    raw, rows, binding, contract, targets = fixture()
    assert hashlib.sha256(raw).hexdigest() == corpus.SOURCE_SHA256
    assert len(rows) == 314
    assert len(targets) == 49
    assert 'A00030' in {row['aid_no'] for row in targets}
    assert 'A00031' not in {row['aid_no'] for row in targets}  # Same facility's searchlight, not an extra lighthouse.
    first = next(row for row in rows if row['aid_no'] == 'A00026')
    assert first['latitude'] == pytest.approx(35.21488888888889)
    assert first['longitude'] == pytest.approx(129.23072222222222)
    cursor = Cursor(rows)
    result = corpus.verify_navigation_aid_corpus(cursor, binding, contract)
    assert result['status'] == 'VERIFIED'
    assert result['row_count'] == 314 and result['target_count'] == 49
    assert result['absence_certified'] is False
    assert result['geographic_completeness'] is False
    assert all('SELECT' in sql and 'WHERE' not in sql for sql in cursor.sql)


@pytest.mark.parametrize('mutation', ['missing', 'extra', 'name', 'active', 'properties', 'provenance', 'coordinate', 'invalid_geometry', 'layer', 'aid'])
def test_entire_inventory_and_original_content_must_match(mutation):
    _, rows, binding, contract, _ = fixture()
    if mutation == 'missing': rows.pop()
    elif mutation == 'extra': rows.append(copy.deepcopy(rows[0]))
    elif mutation == 'name': rows[0]['name'] = 'other'
    elif mutation == 'active': rows[0]['active'] = False
    elif mutation == 'properties': rows[0]['properties'] = {}
    elif mutation == 'provenance': rows[0]['provenance']['source_sha256'] = 'wrong'
    elif mutation == 'coordinate': rows[0]['longitude'] += .01
    elif mutation == 'invalid_geometry': rows[0]['geometry_valid'] = False
    elif mutation == 'layer': rows[0]['layer_id'] = 'other'
    elif mutation == 'aid': rows[0]['aid_no'] = 'other'
    assert corpus.verify_navigation_aid_corpus(Cursor(rows), binding, contract)['status'] == 'UNVERIFIED'


def test_binding_policy_must_be_declared_and_no_query_on_mismatch():
    _, rows, binding, contract, _ = fixture()
    contract['target_policy'] = 'name_contains_lighthouse'
    cursor = Cursor(rows)
    assert corpus.verify_navigation_aid_corpus(cursor, binding, contract)['status'] == 'UNVERIFIED'
    assert not cursor.sql


@pytest.mark.parametrize('text', ['35-60-00N', '35-00-60N', '91-00-00N', '35-00-00E', 'bad'])
def test_malformed_coordinates_are_not_silently_dropped(text):
    with pytest.raises(ValueError):
        corpus._angle(text, 'latitude')


def test_duplicate_lighthouse_coordinates_fail_closed():
    text = '순번,이름,사용 유무,주소,위치\nA,가등대,Y,가,"35-00-00N, 129-00-00E"\nB,나등대,Y,나,"35-00-00N, 129-00-00E"\n'
    with pytest.raises(ValueError, match='identity ambiguous'):
        corpus.inspect_navigation_aid_source(text.encode('cp949'))
