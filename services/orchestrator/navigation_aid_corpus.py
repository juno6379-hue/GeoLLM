"""Verify a bounded navigation-aid CSV against every ingested source row.

This proves source identity, not geographic/real-world completeness. Lighthouse
selection is a declared source-name policy, not an S-101 facility union.
"""
import csv
import hashlib
import io
import json
import math
import re
from pathlib import Path
from psycopg2 import Error as DatabaseError

ROOT = Path(__file__).resolve().parents[2]
SOURCE_ASSET = 'Dataset/해양수산부 부산지방해양수산청_항로표지정보_20250623.csv'
SOURCE_SHA256 = 'ed296df40e0063008df9fa8521ce666820f20fc0441add388fa8cfaf09c624e6'
RELATION = 'serving.navigation_aid_current'
DATASET_ID = 'navigation_aid_busan'
KIND = 'navigation_aid_csv_identity_v1'
POLICY = 'active_name_endswith_lighthouse_source_record_v1'


def _angle(text, axis):
    match = re.fullmatch(r'\s*(\d+)-(\d+)-(\d+(?:\.\d+)?)([NSEW])\s*', text)
    if not match:
        raise ValueError('invalid source coordinate')
    degree, minute, second, hemisphere = match.groups()
    degree, minute, second = int(degree), int(minute), float(second)
    if hemisphere not in ('NS' if axis == 'latitude' else 'EW') or minute >= 60 or second >= 60:
        raise ValueError('invalid source coordinate axis/range')
    result = degree + minute / 60 + second / 3600
    if result > (90 if axis == 'latitude' else 180):
        raise ValueError('source coordinate out of range')
    return -result if hemisphere in 'SW' else result


def inspect_navigation_aid_source(raw):
    """Independent strict decoder: unlike ingestion, no malformed row is skipped."""
    rows = list(csv.DictReader(io.StringIO(raw.decode('cp949'))))
    if not rows:
        raise ValueError('empty source')
    expected = {}
    ids = set()
    targets = []
    for number, row in enumerate(rows, 2):
        if set(row) != {'순번', '이름', '사용 유무', '주소', '위치'}:
            raise ValueError('source columns changed')
        aid, name = row['순번'], row['이름']
        if not aid or aid in ids or not name or row['사용 유무'] not in ('Y', 'N'):
            raise ValueError('source identity/active flag ambiguous')
        ids.add(aid)
        parts = row['위치'].split(',')
        if len(parts) != 2:
            raise ValueError('source coordinate pair missing')
        latitude, longitude = _angle(parts[0], 'latitude'), _angle(parts[1], 'longitude')
        identity = hashlib.sha256(f"{DATASET_ID}|{aid}|{name}|{row['위치']}".encode()).hexdigest()[:24]
        if identity in expected:
            raise ValueError('duplicate source record')
        item = dict(source_id=identity, aid_no=aid, name=name, active=row['사용 유무'] == 'Y',
                    address=row['주소'], location_text=row['위치'], properties=row,
                    longitude=longitude, latitude=latitude, source_line=number)
        expected[identity] = item
        if item['active'] and name.endswith('등대'):
            targets.append(item)
    # Never silently collapse ambiguous physical facilities by distance/name.
    for key in (lambda item: item['name'], lambda item: (item['longitude'], item['latitude'])):
        if len({key(item) for item in targets}) != len(targets):
            raise ValueError('lighthouse facility identity ambiguous')
    return expected, sorted(targets, key=lambda item: item['aid_no'])


def verify_navigation_aid_corpus(cursor, binding, contract, *, root=ROOT):
    receipt = dict(status='UNVERIFIED', dataset_id=getattr(binding, 'dataset_id', None),
                   relation=getattr(binding, 'relation', None), absence_certified=False,
                   geographic_completeness=False, real_world_complete=False)
    try:
        if (binding.dataset_id != DATASET_ID or binding.relation != RELATION
                or binding.geometry_column != 'geometry' or binding.srid != 4326
                or contract.get('kind') != KIND or contract.get('source_asset') != SOURCE_ASSET
                or contract.get('source_sha256') != SOURCE_SHA256
                or contract.get('target_policy') != POLICY):
            raise ValueError('unsupported source binding/target policy')
        base = Path(root).resolve()
        path = (base / SOURCE_ASSET).resolve()
        if not path.is_relative_to((base / 'Dataset').resolve()):
            raise ValueError('unregistered source path')
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
            raise ValueError('source digest changed')
        expected, targets = inspect_navigation_aid_source(raw)
        cursor.execute('''SELECT source_id, layer_id, aid_no, name, active, address,
            location_text, properties, provenance, ST_X(geometry) AS longitude,
            ST_Y(geometry) AS latitude,
            COALESCE(ST_SRID(geometry)=4326 AND GeometryType(geometry)='POINT'
                AND ST_IsValid(geometry) AND NOT ST_IsEmpty(geometry),false) AS geometry_valid
            FROM serving.navigation_aid_current ORDER BY source_id''')
        names = [column[0] for column in cursor.description]
        actual = [dict(row) if isinstance(row, dict) else dict(zip(names, row)) for row in cursor.fetchall()]
        if len(actual) != len(expected) or {row['source_id'] for row in actual} != set(expected):
            raise ValueError('source membership changed')
        for item in actual:
            source = expected[item['source_id']]
            if any(item.get(key) != source[key] for key in ('aid_no', 'name', 'active', 'address', 'location_text', 'properties')):
                raise ValueError('source attributes changed')
            proof = item.get('provenance') or {}
            if (item.get('layer_id') != DATASET_ID or item.get('geometry_valid') is not True
                    or proof.get('source_asset') != SOURCE_ASSET or proof.get('source_sha256') != SOURCE_SHA256
                    or proof.get('encoding') != 'cp949'):
                raise ValueError('source provenance/geometry changed')
            for axis in ('longitude', 'latitude'):
                value = item.get(axis)
                if not isinstance(value, (float, int)) or not math.isfinite(value) or abs(value-source[axis]) > 1e-10:
                    raise ValueError('source coordinate changed')
        digest = hashlib.sha256(json.dumps(sorted(actual, key=lambda x: x['source_id']),
                    sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()).hexdigest()
        receipt.update(status='VERIFIED', source_asset=SOURCE_ASSET, source_sha256=SOURCE_SHA256,
            row_count=len(actual), target_count=len(targets), target_policy=POLICY,
            target_source_ids=[item['source_id'] for item in targets],
            target_aid_nos=[item['aid_no'] for item in targets], snapshot_version='sha256:'+digest,
            verification='full_csv_membership_attributes_provenance_independent_dms_coordinates',
            facility_identity_scope='UNIQUE_SOURCE_AID_NUMBER_NO_S101_UNION',
            source_scope={'kind': 'SOURCE_BOUND_INVENTORY', 'crs': 'EPSG:4326'},
            limitations=['source_name_policy_not_independent_physical_facility_identity',
                         'not_geographic_or_real_world_completeness'])
    except DatabaseError:
        # The owning adapter must isolate/rollback SQL failure and retain SQLSTATE.
        raise
    except Exception as exc:
        receipt.update(reason='SOURCE_IDENTITY_UNVERIFIED', error_type=type(exc).__name__)
    return receipt
