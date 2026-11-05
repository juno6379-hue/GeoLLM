"""Literal spatial task compilation. No coordinates, sources or facts are inferred."""
import re
from functools import lru_cache
from pathlib import Path
import yaml
from services.orchestrator.request_constraints import _query_features, _feature_literals
from services.orchestrator.request_semantics import requires_execution
from services.orchestrator.slot_evidence import radius_quantities


def _nearest_count(query):
    """Parse count literals as counts, never truncate decimals or drop a sign."""
    number = r'[+-]?\d+(?:\.\d+)?'
    values = [a or b for a, b in re.findall(
        rf'\b(?:nearest|closest)\s+({number})(?![\d.])|(?<![\d.])({number})\s*(?:개|곳)', query, re.I)]
    words = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
             'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}
    values.extend(str(words[word.lower()]) for word in re.findall(
        r'\b(?:nearest|closest)\s+(' + '|'.join(words) + r')\b', query, re.I))
    korean = {'한': 1, '두': 2, '세': 3, '네': 4, '다섯': 5, '여섯': 6, '일곱': 7, '여덟': 8, '아홉': 9, '열': 10}
    values.extend(str(korean[word]) for word in re.findall('(' + '|'.join(korean) + r')\s*(?:개|곳)', query))
    counts = set()
    for value in values:
        try:
            numeric = float(value)
            if not numeric.is_integer() or not 1 <= numeric <= 100:
                return 0, True, values
            counts.add(int(numeric))
        except (ValueError, OverflowError):
            return 0, True, values
    return (next(iter(counts)) if len(counts) == 1 else 1), len(counts) > 1, values


def _guard_targets(query):
    """Collect exact aliases ONLY to retain a rejected composition as a task.

    Do not use this to compile executable targets. It deliberately includes both
    sides of a negation/alternative, which must remain unsupported.
    """
    aliases, _ = _feature_literals()
    return {feature for alias, feature in aliases.items() if re.search(
        r'(?<![A-Za-z0-9가-힣])' + re.escape(alias) +
        r'(?:s(?=$|[^A-Za-z]))?(?=$|[^A-Za-z0-9가-힣]|[를을의은는와과이]|에서|만)', query, re.I)}


@lru_cache(maxsize=1)
def _ambiguous_aliases():
    path = Path(__file__).resolve().parents[2] / 'data/s101_feature_dictionary.yaml'
    entries = (yaml.safe_load(path.read_text(encoding='utf8')) or {}).get('s101_features') or {}
    return {alias: row['feature_candidates'] for alias, row in entries.items()
            if len(row.get('feature_candidates', [])) > 1}


def _literal_target(query, literal):
    for match in re.finditer(r'(?<![A-Za-z0-9가-힣])' + re.escape(literal)
                            + r'(?:s(?=$|[^A-Za-z]))?(?=$|[^A-Za-z0-9가-힣]|[를을의은는와과이]|에서|만)', query, re.I):
        before, after = query[max(0, match.start()-25):match.start()], query[match.end():match.end()+12]
        if not (re.search(r'\b(?:near|around|from|at)\s+(?:the\s+)?$', before, re.I)
                or re.match(r'\s*(?:주변|부근|근처|기준)', after)):
            return True
    return False


def compile_spatial_task(query):
    query = str(query or '')
    targets, registry_hash = _query_features(query)
    unresolved = [{'literal': alias, 'candidates': candidates, 'reason': 'AMBIGUOUS_TARGET_MAPPING'}
                  for alias, candidates in _ambiguous_aliases().items() if _literal_target(query, alias)]
    lighthouse = any(_literal_target(query, word) for word in ('Lighthouse', '등대'))
    unsupported = bool(re.search(r'제외|빼고|없으면|대신|각각.*(?:다른|상이)|\b(?:except|exclud\w*|unless|instead|if|without|or)\b|또는', query, re.I))
    if not targets and unsupported:
        targets = _guard_targets(query)
    targets = set(targets or [])
    if lighthouse:
        targets.add('Lighthouse')  # Literal facility concept, never an inferred S-101 class.
    explicit_action = bool(re.search(r'찾|검색|조회|표시|보여|\b(?:find|search|show|list|retrieve|locate)\b', query, re.I))
    explicit_area_relation = bool(re.search(r'항계|영역\s*안|\b(?:covers?|covered\s+by|inside|touch\w*)\b', query, re.I))
    if not (targets or unresolved) or not (requires_execution(query) or explicit_action and explicit_area_relation):
        return None
    nearest = bool(re.search(r'\b(?:nearest|closest)\b|최근접|가장\s*가까', query, re.I))
    area = bool(re.search(r'선택.*(?:영역|다각형)|항계|영역\s*안|경계.*접|교차|겹치|\b(?:intersect\w*|touch\w*|covers?|covered\s+by|inside|selected\s+(?:area|polygon))\b', query, re.I))
    quantities = radius_quantities(query)
    distances = set()
    attribute_filter = False
    for item in quantities:
        start, end = item['span']
        before, after = query[max(0, start-32):start], query[end:end+20]
        if (re.search(r'(?:\b(?:depth|draft|draught|height|length|width|altitude)|수심|흘수|높이|길이|폭|고도)\s*(?:of\s*)?$', before, re.I)
                or re.match(r'\s*(?:deep|tall|high|wide|long)\b', after, re.I)):
            attribute_filter = True
            continue
        if item['validation_status'] == 'GROUNDED':
            distances.add(item['normalized_value'])
    if not (nearest or area or distances):
        return None
    # A radius and a port boundary define polygon-buffer distance, but explicit
    # intersects/touches/within plus distance define different predicates.
    touch = bool(re.search(r'닿|접하|\btouch\w*\b', query, re.I))
    intersect = bool(re.search(r'교차|겹치|\bintersect\w*\b', query, re.I))
    within = bool(re.search(r'\binside\b|\bwithin\s+(?:the\s+)?(?:selected\s+)?(?:area|polygon|boundary)\b|경계\s*제외.*내부', query, re.I))
    covers = bool(re.search(r'\bcovers?\b|\bcovered\s+by\b|경계\s*포함', query, re.I))
    explicit_predicates = sum((touch, intersect, within, covers))
    unsupported = (unsupported or bool(unresolved) or (lighthouse and len(targets) > 1)
                   or attribute_filter or explicit_predicates > 1
                   or (bool(distances) and explicit_predicates > 0)
                   or (nearest and explicit_predicates > 0))
    # Independent FC explanation is not a second spatial target. This compiler
    # does not split mixed document/spatial tasks, so never silently flatten it.
    comparison_required = bool(re.search(r'비교|차이|\b(?:compar(?:e|ison|ing)|differences?)\b', query, re.I))
    output_query = re.sub(r'\band\s+explain\s+(?:(?:their|the)\s+)?differences?\b', '', query, flags=re.I)
    mixed_document = bool(re.search(r'\b(?:and\s+explain|and\s+define|photos?|pictures?|images?)\b|사진|이미지|찾.*(?:정의|속성).*(?:설명|알려)', output_query, re.I))
    unsupported = unsupported or mixed_document
    operator = ('nearest' if nearest else 'touches' if touch else 'intersects' if intersect
                else 'within' if within else 'dwithin' if distances else 'covers')
    count, invalid_count, count_literals = _nearest_count(query) if nearest else (1, False, [])
    return {'version': 'spatial_task.v1', 'target_features': sorted(targets),
            'target_kind': 'navigation_aid_source_records' if targets == {'Lighthouse'} else 's101_feature',
            'unresolved_targets': unresolved,
            'operator': operator, 'distance_m': next(iter(distances)) if len(distances) == 1 else None,
            'k': count, 'invalid_count': invalid_count, 'count_literals': count_literals,
            'requires_polygon': area,
            'comparison_required': comparison_required,
            'unsupported_composition': unsupported or len(distances) > 1 or invalid_count,
            'feature_registry_sha256': registry_hash,
            'distance_method': 'minimum_geometry_geodesic',
            'tie_policy': 'distance_then_source_object_id',
            'identity_policy': 'source_object_id_no_facility_merge'}


def spatial_sql(operator):
    """Closed operator vocabulary; values always remain query parameters."""
    predicates = {'nearest': '(%(distance)s::double precision IS NULL OR ST_DWithin(f.geometry::geography, r.g::geography, %(distance)s::double precision))',
                  'dwithin': 'ST_DWithin(f.geometry::geography, r.g::geography, %(distance)s)',
                  'covers': 'ST_Covers(r.g, f.geometry)',
                  'within': 'ST_Within(f.geometry, r.g)',
                  'intersects': 'ST_Intersects(r.g, f.geometry)',
                  'touches': 'ST_Touches(r.g, f.geometry)'}
    if operator not in predicates:
        raise ValueError('Unsupported spatial operator')
    return '''WITH r AS (SELECT ST_GeomFromText(%(reference)s,4326) AS g), matches AS (
        SELECT f.feature_instance_id::text AS id, f.feature_type_name,
               f.feature_type_code, f.dataset_id::text AS source_dataset_id,
               f.dataset_version_id::text AS dataset_version_id, f.attributes,
               ST_AsGeoJSON(f.geometry)::json AS geometry,
               ST_Distance(f.geometry::geography,r.g::geography) AS distance_m
        FROM projection.s101_feature_current f CROSS JOIN r
        WHERE f.feature_type_name = ANY(%(targets)s)
          AND (%(dataset_ids)s::bigint[] IS NULL OR f.dataset_id = ANY(%(dataset_ids)s::bigint[]))
          AND ''' + predicates[operator] + ''')
        SELECT *, count(*) OVER() AS matched_count FROM matches
        ORDER BY distance_m, source_dataset_id, id LIMIT %(limit)s'''
