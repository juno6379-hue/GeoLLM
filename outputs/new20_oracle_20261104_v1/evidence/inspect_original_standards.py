"""Parse original FC XML and original DCEG PDF; no execution-system helpers."""
import json,hashlib,re
from pathlib import Path
import xml.etree.ElementTree as ET
import fitz
out=Path('outputs/new20_oracle_20261104_v1/evidence')
xml=Path('outputs/staging/s101_feature_catalogue_2_0_0/S-101/CATALOGUES/101_Feature_Catalogue_2.0.0.xml')
raw=xml.read_bytes();root=ET.fromstring(raw)
local=lambda e:e.tag.rsplit('}',1)[-1]
direct=lambda e,name:next((c.text or '' for c in e if local(c)==name),'')
features={};attributes={}
for e in root.iter():
    kind=local(e);code=direct(e,'code')
    if kind=='S100_FC_FeatureType' and code in {'Wreck','Obstruction'}:
        bindings=[]
        for b in e:
            if local(b)!='attributeBinding':continue
            attr=next((c.get('ref') for c in b if local(c)=='attribute'),None)
            bindings.append({'attribute':attr,'permitted_values':[c.text for c in b.iter() if local(c)=='value'],
                             'raw_xml':ET.tostring(b,encoding='unicode')})
        features[code]={'definition':direct(e,'definition'),'bindings':bindings,
            'locator':f"//*[local-name()='S100_FC_FeatureType'][*[local-name()='code']='{code}']"}
        (out/f'original_FC_{code}.xml').write_text(ET.tostring(e,encoding='unicode'),encoding='utf8')
    if kind in {'S100_FC_SimpleAttribute','S100_FC_ComplexAttribute'}:
        attributes[code]={'definition':direct(e,'definition'),'value_type':direct(e,'valueType'),
            'listed_values':[{'code':direct(v,'code'),'label':direct(v,'label'),'definition':direct(v,'definition')} for v in e.iter() if local(v)=='listedValue'],
            'uom':next((' '.join(c.itertext()).strip() for c in e if local(c)=='uom'),None),
            'locator':f"//*[local-name()='{kind}'][*[local-name()='code']='{code}']"}
        if code in {'valueOfSounding','surroundingDepth','waterLevelEffect','qualityOfVerticalMeasurement','categoryOfObstruction'}:
            (out/f'original_FC_{code}.xml').write_text(ET.tostring(e,encoding='unicode'),encoding='utf8')
wanted={'valueOfSounding','surroundingDepth','waterLevelEffect','qualityOfVerticalMeasurement','categoryOfObstruction','inventedDepthAttribute'}
fc={'source_ref':xml.as_posix(),'source_sha256':hashlib.sha256(raw).hexdigest(),'features':features,
    'attributes':{k:attributes[k] for k in sorted(wanted) if k in attributes},
    'inventedDepthAttribute_absent': 'inventedDepthAttribute' not in attributes,
    'total_attribute_codes':len(attributes),'all_attribute_codes_sha256':hashlib.sha256(json.dumps(sorted(attributes)).encode()).hexdigest(),
    'invented_owner_binding_absence':{k:not any(b['attribute']=='inventedDepthAttribute' for b in v['bindings']) for k,v in features.items()}}
(out/'original_fc_evidence.json').write_text(json.dumps(fc,ensure_ascii=False,indent=2),encoding='utf8')
pdf=Path('Dataset/S-101_Annex_A_DCEG_Ed_2.0.0.pdf');doc=fitz.open(pdf)
matches=[]
for i,page in enumerate(doc):
    text=page.get_text('text')
    if re.search(r'Obstruction',text) and (re.search(r'valueOfSounding|value of sounding',text,re.I)):
        (out/f'dceg_pdf_page_{i+1}.txt').write_text(text,encoding='utf8')
        matches.append({'pdf_page_1based':i+1,'text_sha256':hashlib.sha256(text.encode()).hexdigest(),
                        'preview':text[:140]})
dceg={'source_ref':pdf.as_posix(),'source_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'page_count':len(doc),'matches':matches}
(out/'dceg_page_inventory.json').write_text(json.dumps(dceg,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'fc_attributes':fc['attributes'],'invented_absent':fc['inventedDepthAttribute_absent'],'pdf_matches':matches},ensure_ascii=False))
