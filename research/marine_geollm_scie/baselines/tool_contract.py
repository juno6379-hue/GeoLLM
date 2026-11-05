"""Typed public tool interface for plan generation, never slot completion.

The same candidate is frozen before B3/B4/P0/H branch. This schema describes
syntax, not an execution approval or a semantic correctness oracle.
"""
import copy
from .plan_comparison import PLAN_SCHEMA

VERSION = 'typed_tool_plan_v3'


def tool(tool_id, arguments):
    return {'type': 'object', 'required': ['tool_id', 'arguments'],
            'additionalProperties': False,
            'properties': {'tool_id': {'const': tool_id}, 'arguments': arguments}}


def arguments(properties, required):
    return {'type': 'object', 'properties': properties, 'required': required,
            'additionalProperties': False}


TEXT = {'type': 'string', 'minLength': 1}
SPATIAL_ARGUMENTS = arguments({
    'source': {'enum': ['s101', 'marine_places', 'navigation_aids']},
    'feature_types': {'type': 'array', 'items': TEXT},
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
    tool('catalogue.search', arguments({'term': TEXT,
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
