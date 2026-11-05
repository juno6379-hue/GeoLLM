"""Typed public tool interface for plan generation, never slot completion.

The same candidate is frozen before B3/B4/P0/H branch. This schema describes
syntax, not an execution approval or a semantic correctness oracle.
"""
import copy
from .plan_comparison import PLAN_SCHEMA

VERSION = 'typed_tool_plan_v4_public_source_contract'


def tool(tool_id, arguments):
    return {'type': 'object', 'required': ['tool_id', 'arguments'],
            'additionalProperties': False,
            'properties': {'tool_id': {'const': tool_id}, 'arguments': arguments}}


def arguments(properties, required):
    return {'type': 'object', 'properties': properties, 'required': required,
            'additionalProperties': False}


TEXT = {'type': 'string', 'minLength': 1}
SPATIAL_ARGUMENTS = arguments({
    'source': {'enum': ['s101', 'marine_places', 'navigation_aids'],
               'description': 'Instance source namespace: S-101 feature objects, marine geographical names, or published navigation-aid records. Not an FC catalogue source.'},
    'feature_types': {'type': 'array', 'items': TEXT,
                      'description': 'Exact FC codes for s101. Empty array for unfiltered marine_places/navigation_aids; these sources do not support FC feature filtering.'},
    'crs': {'type': ['string', 'null']},
    'reference_geometry': {'type': ['string', 'null'], 'description': 'WKT copied from input, not a registry key'},
    'geometry_ref': {'type': ['string', 'null'], 'description': 'Exact key from supplied reference registry'},
    'relation': {'enum': ['dwithin', 'within', 'covers', 'intersects', 'touches', 'nearest']},
    'k': {'type': 'integer', 'minimum': 1, 'maximum': 100, 'description': 'Only for nearest; omitted means one result, never inferred from the query'},
    'radius_m': {'type': ['number', 'null']},
    'analysis_type': {'enum': ['feature_search_by_radius', 'feature_within_area',
                              'feature_search_by_area', 'nearest_feature']},
}, ['source', 'feature_types', 'crs', 'relation', 'radius_m', 'analysis_type'])
TOOL_SCHEMAS = [
    tool('catalogue.search', arguments({'term': dict(TEXT, description='Requested S-101 class or attribute concept, never a reference place name. This tool cannot search spatial instances.'),
        'source': {'const': 's101_feature_catalogue_v2'},
        'analysis_type': {'const': 'public_catalogue_document_lookup'}},
        ['term', 'source', 'analysis_type'])),
    tool('documents.search', arguments({'term': TEXT}, ['term'])),
    tool('places.resolve', arguments({'name': TEXT}, ['name'])),
    tool('spatial.query', SPATIAL_ARGUMENTS),
    tool('features.lookup', arguments({
        'source': {'const': 's101'},
        'feature_id': {'type': ['integer', 'string']},
        'feature': TEXT,
        'attributes': {'type': 'array', 'minItems': 1, 'uniqueItems': True, 'items': TEXT},
        'analysis_type': {'const': 'selected_feature_lookup'},
    }, ['source', 'feature_id', 'feature', 'attributes', 'analysis_type'])),
]
TOOL_PLAN_SCHEMA = copy.deepcopy(PLAN_SCHEMA)
TOOL_PLAN_SCHEMA['properties']['spatial_relation']['enum'].append('covers')
TOOL_PLAN_SCHEMA['properties']['spatial_relation']['enum'].append('touches')
TOOL_PLAN_SCHEMA['properties']['tool_calls']['items'] = {'oneOf': TOOL_SCHEMAS}

TOOL_INSTRUCTIONS = '''These are optional tool interfaces, not example argument values or a required call sequence.
Choose only the tool needed by the request. source is ONE enum string, never a list.
PUBLIC TOOL/SOURCE CAPABILITIES (syntax support is not execution approval):
- Definitions/allowed attributes: catalogue.search; source=s101_feature_catalogue_v2; term is the requested FC concept.
- Source passage retrieval: documents.search; term is the requested document topic.
- Unresolved place candidates: places.resolve; this does NOT execute a later spatial call or select a candidate.
- Geographic instances/names/distances: spatial.query; source is s101, marine_places, or navigation_aids.
- Actual attributes of an explicitly selected S-101 object: features.lookup; keep its supplied instance ID.
marine_places contains named geographic records, not S-101 FC classes: use feature_types=[].
navigation_aids contains published aid records; feature_types does not filter these by facility type.
Do not equate every navigation-aid record with a Lighthouse or claim facility deduplication.
s101 requires verified FC feature codes in feature_types; translated labels or place names are not FC codes.
Separate class knowledge from geographic instances before selecting tools:
catalogue.search returns FC class definitions, permitted attributes and enumeration values ONLY.
It never returns objects at a location, measured instance attributes, distance, absence, or navigation safety.
documents.search returns source passages ONLY; places.resolve returns reference candidates ONLY.
For a request to FIND spatial objects (radius, nearest, inside, intersection or boundary contact),
plan spatial.query with the requested predicate and source. Catalogue/document lookup cannot replace it.
For a definition-only request, use catalogue.search; do not add an unsolicited spatial search.
For a search AND explanation/comparison request, keep each requested subtask distinct.
One successful catalogue call does not complete a spatial or composite request.
When an actual instance value is requested for an explicitly selected object, use features.lookup;
an FC allowed value or category is not an observed value of that object.
All spatial arguments belong in the individual call; top-level slots are not inherited.
Copy an explicitly supplied INPUT.map.geometry WKT into the call's reference_geometry and INPUT.map.crs into crs.
Alternatively copy an explicitly applicable reference_geometry_registry key into geometry_ref, preserving its CRS.
Registry metadata is available input, not a selected area. A request saying selected area needs actual selected map input.
reference_geometry contains supplied WKT; geometry_ref contains a supplied registry key. Never exchange them.
An available reference candidate is not a user selection. Never choose the first of multiple candidates.
An area/port boundary is a polygon, not its centroid or a representative point with an invented radius.
No geometry or CRS may be invented. If a required input is absent, clarify and list missing_inputs; no calls.
Use exact feature codes available in public evidence; do not copy schema descriptions as values.
Operator to analysis_type: dwithin=feature_search_by_radius; within/covers=feature_within_area;
intersects/touches=feature_search_by_area; nearest=nearest_feature. nearest radius_m is null.
For nearest, explicit integer k is 1..100; omission means 1. Do not silently change a requested k.
Nearest is distance ranking over the declared source scope, not a radius query. Do not invent a maximum radius.
within excludes boundary; covers includes boundary. No automatic result chaining is supported.
touches requires shared boundary without shared interiors; it is not intersects.
features.lookup copies the explicitly selected feature_id and source; feature is the exact requested FC code.
attributes are the literal requested attribute names, including unknown names: never replace them with available attributes.
This exact-ID attribute SQL is not a spatial predicate search. It returns actual-value presence and FC binding separately.
Native Validator support can differ by tool; an unsupported binding remains explicitly blocked, not implicitly approved.
Catalogue terms are actual requested feature codes, document terms actual requested substrings,
and place names actual requested names. Do not execute every listed tool.
Coverage is a common executor safety floor; out-of-scope is not empty. Preserve independent document subtasks.
action clarify/unsupported executes no calls. Answers precede execution and cannot claim returned objects.
'''
