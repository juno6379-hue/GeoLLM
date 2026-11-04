"""Bounded standalone ISO8211 geometry audit + pyproj distance crosscheck.

No GeoLLM parser, planner, executor, or prior answer imports are used.
"""
import hashlib,json,math,struct,sys
from pathlib import Path
from shapely.geometry import Point,LineString,Polygon,shape,mapping
from pyproj import Geod

OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2]
db=json.loads((OUT/'db_snapshot_receipt.json').read_text(encoding='utf-8'))
source=ROOT/'data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000'
raw=source.read_bytes();original_sha=hashlib.sha256(raw).hexdigest()
assert db['dataset_lineage'][0]['source_sha256']==original_sha

# Directory sizes/positions come from each ISO8211 leader, not a parser receipt.
records=[];offset=0;crs_fields=[]
while offset<len(raw):
 leader=raw[offset:offset+24];length=int(leader[:5]);start=int(leader[12:17]);size=int(chr(leader[20]));position=int(chr(leader[21]));tagwidth=int(chr(leader[23]))
 assert length>=start>=25 and offset+length<=len(raw)
 directory=raw[offset+24:offset+start-1];width=size+position+tagwidth
 assert len(directory)%width==0
 fields={}
 for i in range(0,len(directory),width):
  entry=directory[i:i+width];tag=entry[:tagwidth].decode('ascii');n=int(entry[tagwidth:tagwidth+size]);p=int(entry[tagwidth+size:])
  value=raw[offset+start+p:offset+start+p+n];assert value[-1:]==b'\x1e'
  fields[tag]=fields.get(tag,b'')+value[:-1]
  if offset and tag=='CRSH':crs_fields.append(value[:-1])
 if offset:records.append(fields)
 offset+=length
assert offset==len(raw)
header=next(r for r in records if 'DSID' in r)
horizontal=[v for v in crs_fields if v[:3]==b'\x01\x01\x01']
assert horizontal==[b'\x01\x01\x01WGS84\x1f4326\x1f\x02\x1f']
origin_x,origin_y,_,scale_x,scale_y,_=struct.unpack('<dddIII',header['DSSI'][:36]);assert scale_x>0 and scale_y>0
lookup={}
for r in records:
 for k in ('FRID','PRID','CRID','CCID','SRID'):
  if k in r:
   ident=(r[k][0],int.from_bytes(r[k][1:5],'little'));assert ident not in lookup;lookup[ident]=r
feature_names={};text=header['FTCS'];pos=0
while pos<len(text):
 end=text.index(b'\x1f',pos);feature_names[int.from_bytes(text[end+1:end+3],'little')]=text[pos:end].decode('utf-8');pos=end+3
def reference(value):return (value[0],int.from_bytes(value[1:5],'little'))
def coordinates(value):
 assert len(value)%8==0
 return [(x/scale_x+origin_x,y/scale_y+origin_y) for y,x in struct.iter_unpack('<ii',value)]
def chain(key,active=frozenset()):
 assert key not in active
 r=lookup[key];kind=key[0]
 if kind==110:return coordinates(r['C2IT'])
 if kind==120:
  ends=r['PTAS']
  if len(ends)==6 and ends[5]==3:
   endpoint=chain(reference(ends),active|{key})
   return endpoint+coordinates(r.get('C2IL',b''))+endpoint
  assert len(ends)==12 and ends[5]==1 and ends[11]==2
  return chain(reference(ends[:6]),active|{key})+coordinates(r.get('C2IL',b''))+chain(reference(ends[6:]),active|{key})
 assert kind==125
 links=r['CUCO'];assert len(links)%6==0
 output=[]
 for p in range(0,len(links),6):
  link=links[p:p+6];coords=chain(reference(link),active|{key});assert link[5] in (1,2)
  if link[5]==2:coords=coords[::-1]
  if output:assert output[-1]==coords[0]
  output.extend(coords[1:] if output else coords)
 return output
def decode_feature(r):
 links=r['SPAS'];assert len(links)==15
 target=reference(links)
 if target[0]==110:
  points=chain(target);assert len(points)==1;return Point(points[0])
 assert links[5] in (1,2)
 if target[0] in (120,125):return LineString(chain(target))
 assert target[0]==130
 rings=lookup[target]['RIAS'];assert len(rings)%8==0
 shell=None;holes=[]
 for p in range(0,len(rings),8):
  link=rings[p:p+8];coords=chain(reference(link));assert link[5] in (1,2)
  if link[5]==2:coords=coords[::-1]
  assert coords[0]==coords[-1]
  if link[6]==1:assert shell is None;shell=coords
  elif link[6]==2:holes.append(coords)
  else:raise ValueError('Unsupported ring usage')
 assert shell is not None
 return Polygon(shell,holes)
original=[]
for key,r in lookup.items():
 if key[0]!=100:continue
 name=feature_names[int.from_bytes(r['FRID'][5:7],'little')]
 if name not in ('Obstruction','DataCoverage'):continue
 g=decode_feature(r);assert g.is_valid and not g.is_empty
 original.append({'record_name':100,'record_id':key[1],'feature_type':name,'geometry':mapping(g),'geometry_sha256':hashlib.sha256(g.wkb).hexdigest(),'foid_field_hex':r.get('FOID',b'').hex()})
matches=[]
for row in db['source_rows']+db['coverage_rows']:
 g=shape(row['geometry']);candidates=[r for r in original if r['feature_type']==row['feature_type_name'] and shape(r['geometry']).equals(g)]
 matches.append({'feature_instance_id':row['feature_instance_id'],'matches_original_record_ids':[r['record_id'] for r in candidates],'geometry_equal':bool(candidates),'source_srid':row['srid'],'source_valid':row['valid'],'source_empty':row['empty']})
assert all(r['geometry_equal'] and r['source_srid']==4326 and r['source_valid'] and not r['source_empty'] for r in matches)
assert sum(r['feature_type']=='Obstruction' for r in original)==len(db['source_rows'])

geod=Geod(ellps='WGS84')
MAX_SEGMENT=25.0
def ring_dense(ring):
 output=[]
 for a,b in zip(ring,ring[1:]):
  az,_,length=geod.inv(a[0],a[1],b[0],b[1]);n=max(1,math.ceil(length/MAX_SEGMENT))
  output.extend([a]+geod.npts(a[0],a[1],b[0],b[1],n-1) if n>1 else [a])
 output.append(ring[-1]);return output
def minimum_distance(point,geometry,consider_inside=True):
 x,y=point
 if geometry['type']=='Point':return abs(geod.inv(x,y,*geometry['coordinates'][:2])[2]),0.0
 if geometry['type']!='Polygon':raise ValueError('Unsupported independent distance geometry')
 rings=[ring_dense(r) for r in geometry['coordinates']]
 # Geodesic edges are densified before a containment check; no centroid used.
 if consider_inside and Polygon(rings[0],rings[1:]).covers(Point(point)):return 0.0,MAX_SEGMENT/2
 best=float('inf');sample_best=float('inf')
 for ring in rings:
  distances=[abs(geod.inv(x,y,*v[:2])[2]) for v in ring];i=min(range(len(ring)),key=distances.__getitem__);sample_best=min(sample_best,distances[i])
  for j in {max(0,i-1),min(len(ring)-2,i)}:
   a,b=ring[j],ring[j+1];az,_,length=geod.inv(*a[:2],*b[:2]);left,right=0.0,length
   def f(t):
    px,py,_=geod.fwd(a[0],a[1],az,t);return abs(geod.inv(x,y,px,py)[2])
   for iteration in range(42):
    p=left+(right-left)*0.38196601125;q=right-(right-left)*0.38196601125
    if f(p)<=f(q):right=q
    else:left=p
   best=min(best,distances[i],f((left+right)/2))
 return best,MAX_SEGMENT/2
cross=[]
by_id={r['feature_instance_id']:r for r in db['source_rows']}
for p in db['reference_points']:
 coords=p['reference_wkt'].removeprefix('POINT(').removesuffix(')').split();origin=tuple(map(float,coords));rows=[]
 for distance in p['distances_all_source_objects']:
  item=by_id[distance['feature_instance_id']];value,bound=minimum_distance(origin,item['geometry']);delta=abs(value-distance['distance_m'])
  rows.append({'feature_instance_id':item['feature_instance_id'],'geometry_type':item['geometry_type'],'postgis_distance_m':distance['distance_m'],'pyproj_full_geometry_distance_m':value,'absolute_difference_m':delta,'sample_upper_bound_error_m':bound,'within_0_05m':delta<=0.05})
 radius_checks=[]
 for radius in (1000,3000,5000):
  independently_found=sorted(r['feature_instance_id'] for r in rows if r['pyproj_full_geometry_distance_m']<=radius)
  sql_found=sorted(r['feature_instance_id'] for r in p['radius_results'][str(radius)]['rows'])
  radius_checks.append({'radius_m':radius,'pyproj_ids':independently_found,'postgis_ids':sql_found,'exact_set_match':independently_found==sql_found,'minimum_threshold_margin_m':min(abs(r['pyproj_full_geometry_distance_m']-radius) for r in rows)})
 nearest=sorted(rows,key=lambda r:(r['pyproj_full_geometry_distance_m'],r['feature_instance_id']))[:3]
 coverage_check=[]
 for coverage in db['coverage_rows']:
  boundary,_=minimum_distance(origin,coverage['geometry'],False)
  sql_boundary=next(r['boundary_distance_m'] for r in p['coverage'] if r['feature_instance_id']==coverage['feature_instance_id'])
  densified=[ring_dense(r) for r in coverage['geometry']['coordinates']]
  coverage_check.append({'coverage_feature_id':coverage['feature_instance_id'],'pyproj_boundary_distance_m':boundary,'postgis_boundary_distance_m':sql_boundary,'difference_m':abs(boundary-sql_boundary),'densified_geodesic_domain_covers_reference':Polygon(densified[0],densified[1:]).covers(Point(origin))})
 cross.append({'reference_wkt':p['reference_wkt'],'rows':rows,'radius_checks':radius_checks,'nearest3_ids':[r['feature_instance_id'] for r in nearest],'nearest3_exact_order_match':[r['feature_instance_id'] for r in nearest]==[r['feature_instance_id'] for r in p['nearest_k3']],'coverage_checks':coverage_check,'max_difference_m':max(r['absolute_difference_m'] for r in rows),'all_within_0_05m':all(r['within_0_05m'] for r in rows)})
result={'input_receipt_sha256':hashlib.sha256((OUT/'db_snapshot_receipt.json').read_bytes()).hexdigest(),'original_source_path':source.relative_to(ROOT).as_posix(),'original_source_sha256':original_sha,'database_source_sha256_matches':True,'original_crs':'EPSG:4326','original_crs_raw_hex':horizontal[0].hex(),'standalone_decoder_scope':'ISO8211 base-cell explicit Point/Curve/Surface geometry only. No full attribute semantics, updates, multiple SPAS, or external parser certification. No production parser import.','original_features':original,'original_vs_db_geometry':matches,'crosschecks':cross,'distance_method':'pyproj.Geod WGS84 point inverse; polygon full geodesic rings densified <=25m then nearest segment bounded golden-section minimization. Densified containment; never centroid. Sampling gives at most12.5m nearest-vertex upper-bound gap, numerical SQL agreement tested at0.05m; not a proof for every global geodesic polygon.','independent_of_executor':True}
(OUT/(sys.argv[1] if len(sys.argv)>1 else 'original_and_gis_check.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'original_matches':len(matches),'raw_obstructions':sum(r['feature_type']=='Obstruction' for r in original),'crosschecks':[{'origin':r['reference_wkt'],'max_error_m':r['max_difference_m'],'within_0_05m':r['all_within_0_05m']} for r in cross]},ensure_ascii=False))
