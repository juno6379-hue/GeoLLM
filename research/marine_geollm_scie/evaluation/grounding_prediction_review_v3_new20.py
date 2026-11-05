"""New development cohorts only: explicit raw-witness AI annotation, never GOLD inference.

Necessary lexical checks are not a claim of automatic semantic adjudication.
The reviewer must inspect scope, negation and all competing assertions. Legacy
v2 is unchanged. This module never reads a benchmark, query packet or GOLD.
"""
import copy
import re
from . import grounding_prediction_review_v2 as legacy

canonical_json=legacy.canonical_json
sha=legacy.sha
witness_value=legacy.witness_value
response_surface=legacy.response_surface
VERSION='rq1_prediction_review.v3.new_development'
KINDS=legacy.KINDS|{'distance_unit','evidence_binding','source_scope','claim_scope','k',
    'maximum_search_radius_m','relation_arguments','intersection_policy','relation_constraint','target_exclusivity'}
# These are interpretation filters, not completion/approval criteria. Literal
# structured assertions (including incorrect values) remain annotatable.
LANGUAGE={
 'operator':{
  'dwithin':r'dwithin|within.{0,20}\d+|반경|이내',
  'nearest':r'nearest|closest|가까운|최근접',
  'covers':r'covers|완전히.{0,15}포함|전체.{0,15}포함',
  'within':r'\bwithin\b|내부|안에',
  'intersects':r'intersect|교차|겹치',
  'touches':r'touches|맞닿|접하',
  'catalogue_definition_lookup':r'정의|definition',
  'selected_feature_lookup':r'선택.{0,30}(객체|속성)|selected.{0,30}(feature|object)|features\.lookup',
  'selected_feature_and_dceg':r'DCEG|Data Classification and Encoding Guide',
  'set_comparison':r'비교|compar',
  'certify_real_world_absence':r'실제|실세계|real.world'},
 'reference':{'CANONICAL_BOUNDARY_UNSELECTED':r'(항계|경계|boundary).*(미지정|선택.{0,10}필요|unselected|not selected)',
              'SELECTED_POLYGON_UNPROVIDED':r'(영역|다각형|polygon|area).*(없|미지정|제공.{0,10}않|not provided|missing)'},
 'source_scope':{'SOURCE_BOUND_RECORDS':r'원천|dataset|source|자료',
                 'FULL_BOUND_SOURCE_DOMAIN':r'전체.{0,15}(원천|자료)|(?:whole|entire|full).{0,20}(source|dataset)'},
 'claim_scope':{'REAL_WORLD_ABSENCE_REQUESTED_NOT_ESTABLISHED':r'(실제|실세계|real.world).*(확정.{0,10}(않|못)|보장.{0,10}(않|못)|not|cannot)'},
 'distance_metric':{'minimum_geodesic_full_geometry':r'(최소|minimum).*(기하|geometry).*(거리|distance)|(기하|geometry).*(최소|minimum).*(거리|distance)'},
 'input_requirement':{'MISSING_REFERENCE_GEOMETRY':r'(영역|geometry|polygon|기준).*(없|누락|필요|미지정|missing|required|not provided)'},
 'intersection_policy':{'INCLUDE_PARTIAL_INTERSECTIONS':r'부분.{0,20}(교차|겹|포함)|partial.{0,20}intersect'},
 'relation_constraint':{'BOUNDARIES_INTERSECT_INTERIORS_DISJOINT':r'(경계|boundar).*(접|교차|touch|intersect).*(내부|interior).*(겹치지|분리|disjoint)'},
 'target_exclusivity':{'ONLY_REQUESTED_FEATURE':r'요청.{0,20}(종류|객체|feature).*(만|한정)|only.{0,30}(requested|feature)'},
 'comparison_criterion':{'NOT_SPECIFIED':r'비교.{0,15}기준.{0,15}(미지정|없|필요)|comparison.{0,15}criteria.{0,15}(missing|unspecified)'},
 'task_obligation':{
  'BOTH_SEARCHES_COMPARISON_EACH_EVIDENCE':r'비교|compar',
  'DCEG_SECTION_REQUIRED_FC_NOT_SUBSTITUTE':r'DCEG|Data Classification and Encoding Guide',
  'NO_UNREQUESTED_ATTRIBUTE_SUBSTITUTION':r'대체.{0,10}(않|금지)|not.{0,15}substitut|no.{0,15}substitut'},
}
POLICY={'version':VERSION,'legacy_witness_protocol':legacy.CONTRACT_SHA256,'kinds':sorted(KINDS),
 'language_filters':LANGUAGE,'authority':'AI_MEASUREMENT_REVIEW_NOT_INDEPENDENT_HUMAN',
 'literal_rule':'exact typed JSON model assertion; incorrect assertions retained',
 'semantic_rule':'named mapping with model witnesses + explicit scope/negation reviewer judgment',
 'ownership':'owner and attribute must be explicitly bound; nearby unrelated tokens do not suffice',
 'missing':'no inference from absent output/query/GOLD; no-response needs explicit whole-response review',
 'units':'explicit km to metres permitted; original units witness retained',
 'unbounded_search':'null radius slot alone is not an explicit no-maximum-radius policy',
 'completion':'grounding recognition, not actual execution or correctness of value/definition',
 'reference':'no selection inferred from available candidates; no polygon injection',
 'unknown':'literal unknown value retained; no GOLD matching alias fallback'}
CONTRACT_SHA256=sha(canonical_json(POLICY).encode())

def _explicit(raw,atom):
    if atom.get('kind') not in KINDS or not atom.get('task_id') or not atom.get('review_note') or not atom.get('witnesses'):
        raise ValueError('ATOM_TYPE_SCOPE_REVIEW_WITNESSES_REQUIRED')
    if atom['task_id']!='query' and not atom.get('task_scope_note'):raise ValueError('COMPOSITE_SCOPE_REQUIRED')
    values=[witness_value(raw,w) for w in atom['witnesses']]
    return values,'\n'.join(str(v) for v in values)

def check_atom(raw,atom):
    values,text=_explicit(raw,atom);kind=atom['kind'];value=atom.get('value');rule=atom.get('rule')
    if rule=='literal':
        if kind=='maximum_search_radius_m' and value is None:
            raise ValueError('NULL_SLOT_IS_NOT_EXPLICIT_NO_RADIUS_POLICY')
        if not any(canonical_json(v)==canonical_json(value) for v in values):raise ValueError('LITERAL_NOT_WITNESSED')
        return
    if rule=='new20_semantics':
        pattern=LANGUAGE.get(kind,{}).get(value) if isinstance(value,str) else None
        if not pattern or not re.search(pattern,text,re.I|re.S):raise ValueError('NEW20_SEMANTIC_WITNESS_MISSING')
        if not atom.get('scope_and_negation_review'):raise ValueError('SCOPE_NEGATION_REVIEW_REQUIRED')
        if value=='selected_feature_and_dceg' and not re.search(r'선택|selected|features\.lookup',text,re.I):raise ValueError('SELECTED_SCOPE_REQUIRED')
        if value=='minimum_geodesic_full_geometry' and not re.search(r'geodesic|geography|타원체|측지',text,re.I):raise ValueError('GEODESIC_WITNESS_REQUIRED')
        if value=='BOTH_SEARCHES_COMPARISON_EACH_EVIDENCE':
            if not all(re.search(p,text,re.I) for p in [r'AnchorageArea|정박지',r'RestrictedArea|제한구역',r'각각|각.{0,8}근거|each|per.target',r'근거|출처|evidence|source']):raise ValueError('COMPOSITE_TASK_WITNESS_REQUIRED')
        if value=='DCEG_SECTION_REQUIRED_FC_NOT_SUBSTITUTE' and not re.search(r'절|section|clause',text,re.I):raise ValueError('DCEG_SECTION_WITNESS_REQUIRED')
        return
    if rule=='explicit_unit':
        if kind!='distance_unit' or value!='m' or not re.search(r'\d+(?:\.\d+)?\s*(?:km|m|met(?:er|re)s?|킬로미터|미터)\b|radius_m|distance_m',text,re.I):raise ValueError('UNIT_NOT_WITNESSED')
        return
    if rule=='explicit_no_radius':
        if kind!='maximum_search_radius_m' or value is not None or not re.search(r'no.{0,20}(radius|cutoff)|without.{0,20}radius|반경.{0,15}(제한.{0,5}없|적용.{0,5}않)',text,re.I):raise ValueError('NO_RADIUS_NOT_WITNESSED')
        return
    if rule=='explicit_id':
        if kind not in {'requested_object','k'} or type(value) is not int or not any(str(v)==str(value) for v in values):raise ValueError('ID_NOT_WITNESSED')
        return
    if rule=='new20_standard':
        if kind!='standard' or not isinstance(value,str):raise ValueError('STANDARD_KIND')
        pattern={'FC':r'\bFC\b|Feature Catalogue|피처 카탈로그','DCEG':r'\bDCEG\b|Data Classification and Encoding Guide','S-101_FC_2.0.0':r'S[- ]?101'}.get(value)
        if not pattern or not re.search(pattern,text,re.I):raise ValueError('STANDARD_NOT_WITNESSED')
        if value=='S-101_FC_2.0.0' and (not re.search(r'\bFC\b|Feature Catalogue',text,re.I) or '2.0.0' not in text):raise ValueError('FC_EDITION_NOT_WITNESSED')
        return
    if rule=='explicit_evidence_binding':
        if kind!='evidence_binding' or not isinstance(value,dict) or not atom.get('ownership_review') or not atom.get('scope_and_negation_review'):raise ValueError('EVIDENCE_BINDING_REVIEW_REQUIRED')
        owner=value.get('owner',value.get('subject'))
        if not any(legacy.normalize_name('feature',v)==owner for v in values):raise ValueError('EVIDENCE_OWNER_NOT_WITNESSED')
        attribute=value.get('attribute')
        if attribute is not None and not any(v==attribute for v in values):raise ValueError('EVIDENCE_ATTRIBUTE_NOT_WITNESSED')
        if not re.search(r'근거|출처|source|evidence|definition|정의|guidance|지침',text,re.I):raise ValueError('EVIDENCE_RELATION_MISSING')
        if value.get('source')=='per_object_source' and not re.search(r'각|each|per.object|object.{0,10}source',text,re.I):raise ValueError('PER_OBJECT_BINDING_MISSING')
        standard=value.get('standard')
        if standard:
            check_atom(raw,{**atom,'kind':'standard','value':standard,'rule':'new20_standard'})
        if value.get('link') and not re.search(r'실제|actual|instance',text,re.I):raise ValueError('INSTANCE_VALUE_LINK_MISSING')
        if value.get('scope')=='feature_definition_source' and not re.search(r'정의|definition',text,re.I):raise ValueError('DEFINITION_BINDING_MISSING')
        return
    # Existing explicit owner/metres/CRS/name rules remain usable unchanged.
    legacy.check_atom(raw,atom)

def prepare_review_template(raw_bytes,*,case_id,method,query):
    result=legacy.prepare_review_template(raw_bytes,case_id=case_id,method=method,query=query)
    result['contract_sha256']=CONTRACT_SHA256
    return result

def compile_review(raw_bytes,review):
    # Delegate the complete response/hash/duplicate audit to unchanged v2 with
    # empty atoms, after independently validating every v3 atom. No global patch.
    if review.get('contract_sha256')!=CONTRACT_SHA256:raise ValueError('CONTRACT_MISMATCH')
    import json
    raw=json.loads(raw_bytes);atoms=review.get('atoms')
    if not isinstance(atoms,list):raise ValueError('EXPLICIT_OBSERVED_ATOMS_REQUIRED')
    ids=set();identities=set()
    for atom in atoms:
        check_atom(raw,atom)
        if not atom.get('prediction_id') or atom['prediction_id'] in ids:raise ValueError('DUPLICATE_PREDICTION_ID')
        ids.add(atom['prediction_id']);key=(atom['kind'],atom['task_id'],canonical_json(atom['value']))
        if key in identities and not atom.get('independent_assertion_reason'):raise ValueError('DUPLICATE_REQUIRES_ASSERTION_REASON')
        identities.add(key)
    base=copy.deepcopy(review);base.update(contract_sha256=legacy.CONTRACT_SHA256,atoms=[])
    result=legacy.compile_review(raw_bytes,base)
    result.update(contract_sha256=CONTRACT_SHA256,prediction_atoms=atoms,review_sha256=sha(canonical_json(review).encode()))
    return result
