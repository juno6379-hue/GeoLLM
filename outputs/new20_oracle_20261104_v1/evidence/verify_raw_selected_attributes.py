"""Original ENC ATTR oracle using its own ISO8211 DDR, not production parser."""
import json,hashlib,struct
from pathlib import Path
base=Path('outputs/new20_oracle_20261104_v1/evidence')
identity=json.loads((base/'selected_raw_identity.json').read_text(encoding='utf8'))
source=Path('data/source_inventory/s101_busan_west_20261103/101KR005G3A44.000')
raw=source.read_bytes();source_hash=hashlib.sha256(raw).hexdigest()
assert source_hash==next(r['source_sha256'] for r in identity['datasets'] if r['dataset_id']==286)
records=[];offset=0
while offset<len(raw):
    header=raw[offset:offset+24];length=int(header[:5]);base_address=int(header[12:17]);lw=int(chr(header[20]));pw=int(chr(header[21]));tw=int(chr(header[23]));width=lw+pw+tw
    fields={};locators={};directory=raw[offset+24:offset+base_address-1]
    assert len(directory)%width==0 and offset+length<=len(raw)
    for i in range(0,len(directory),width):
        entry=directory[i:i+width];tag=entry[:tw].decode();n=int(entry[tw:tw+lw]);relative=int(entry[tw+lw:]);start=offset+base_address+relative
        value=raw[start:start+n];assert value[-1:]==b'\x1e'
        fields[tag]=fields.get(tag,b'')+value[:-1];locators.setdefault(tag,[]).append({'offset':start,'length_excluding_terminator':n-1})
    records.append((offset,fields,locators));offset+=length
assert offset==len(raw)
ddr=records[0][1];descriptor=ddr['ATTR'].decode('latin1')
assert '*NATC!ATIX!PAIX!ATIN!ATVL' in descriptor and '(3b12,b11,A)' in descriptor
assert 'AGEN!FIDN!FIDS' in ddr['FOID'].decode('latin1') and '(b12,b14,b12)' in ddr['FOID'].decode('latin1')
dataset=next(fields for _,fields,_ in records[1:] if 'DSID' in fields)
def dictionary(value):
    found={};i=0
    while i<len(value):
        end=value.index(b'\x1f',i);key=value[i:end].decode('utf8');code=int.from_bytes(value[end+1:end+3],'little');assert code not in found;found[code]=key;i=end+3
    assert i==len(value);return found
attrs=dictionary(dataset['ATCS']);types=dictionary(dataset['FTCS'])
selected=next(r for r in identity['selected'] if r['feature_instance_id']==923647)
matches=[]
for offset,fields,locators in records[1:]:
    if 'FOID' not in fields:continue
    foid=struct.unpack('<HIH',fields['FOID'])
    if foid[1]!=selected['foid_fidn']:continue
    record_kind,record_id,feature_code,revision,ruin=struct.unpack('<BIHHB',fields['FRID'])
    if types[feature_code]!=selected['feature_type_name']:continue
    assert len(locators.get('ATTR',[]))==1
    value=fields.get('ATTR',b'');i=0;decoded=[]
    while i<len(value):
        begin=i;natc,atix,paix,atin=struct.unpack_from('<HHHB',value,i);i+=7;end=value.index(b'\x1f',i);text=value[i:end].decode('utf8');i=end+1
        decoded.append({'attribute':attrs[natc],'NATC':natc,'ATIX':atix,'PAIX':paix,'ATIN':atin,'raw_value':text,
                        'file_offset':locators['ATTR'][0]['offset']+begin,'raw_attribute_hex':value[begin:i].hex()})
    assert i==len(value)
    simple={r['attribute']:r['raw_value'] for r in decoded if r['PAIX']==0}
    matches.append({'feature_record_kind':record_kind,'original_FRID':record_id,'feature_type':types[feature_code],
        'record_file_offset':offset,'FOID':{'AGEN':foid[0],'FIDN':foid[1],'FIDS':foid[2]},'raw_FOID_hex':fields['FOID'].hex(),
        'attributes':decoded,'all_actual_db_attributes_match':simple==selected['attributes'],
        'actual_valueOfSounding_matches':simple.get('valueOfSounding')==selected['attributes']['valueOfSounding']})
assert len(matches)==1 and matches[0]['all_actual_db_attributes_match']
report={'scope':'ORIGINAL_ENC_ATTR_VS_READ_ONLY_DATABASE_NOT_EXECUTOR_OUTPUT','source_path':source.as_posix(),'source_sha256':source_hash,
    'DDR_ATTR_descriptor':descriptor,'field_dictionary_source':'DSID.ATCS','feature_dictionary_source':'DSID.FTCS',
    'feature_instance_id':923647,'matches':matches,'partial_DB_identity_note':'DB AGEN/FIDS are NULL. Original complete FOID is retained; source SHA+FIDN+owner+unique match binds this record.',
    'Wreck518587':{'status':'SOURCE_DB_ONLY','database_value':'16.5','original_source_name':'101KR001B0000.000',
        'original_source_sha256':next(r['source_sha256'] for r in identity['datasets'] if r['dataset_id']==2),
        'source_file_located':False,'search_scope':'Operational repository direct filename search, excluding research/holdout; no archive-unavailability claim.',
        'reason':'DB source_uri points to another machine; current host direct operational source file was not found.',
        'remaining_action':'Obtain original source matching stored SHA; independently decode raw Wreck FOID/ATTR and compare16.5 before claiming original ENC verification.'}}
(base/'original_selected_attribute_receipt.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'original_obstruction_matches':matches,'wreck_status':report['Wreck518587']['status']},ensure_ascii=False))
