#!/usr/bin/env python3
"""Build review-only scoped maintenance references from OEM manuals."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]/'enrichment/research'
ix=json.loads((R/'coverage-index-825.json').read_text())
b={'batch_id':'MASTER-EVIDENCE-2026-12-06-034','collected_on':'2026-12-06','baseline_lfs_sha256':ix['baseline']['lfs_sha256'],'scope':'India OEM owner manual maintenance and tyre specifications','production_eligible':False,'notes':['Manual-specific values only; actual vehicle/manual and service conditions must be confirmed. No automatic substitutions or fitment approval. Capacity does not imply refill amount.'],'sources':{},'profiles':[],'fitments':[],'images':[],'maintenance':[]}
base='https://mvault-cloudfront.mahindra.com/2025/08/26/Owners-Manuals/'
def add(id,model,engine,url,locator,values,publisher='Mahindra'):
    key=f'OEM-IN-{id}-{len(b["profiles"])+1:02}-034'; sid=key.lower()
    b['sources'][sid]={'publisher':publisher,'url':url,'locator':locator}
    b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=id,model=model,engine=engine,market='INDIA_OEM_MANUAL',document_scope='Exact manual version scope; no individual VIN',source_ids=[sid],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims={'source_locator':locator,'frame_codes_as_reported':[]}))
    for cat,fields in values:
        b['maintenance'].append(dict(model_id=id,profile_key=key,category=cat,source_id=sid,source_locator=locator,market='INDIA_OEM_MANUAL',frame_codes=[],engine=engine,status='PENDING_REVIEW',production_eligible=False,notes='Match vehicle variant and correct manual before use. Confirm OEM procedure and final fluid level or tyre placard; not release approved.',**fields))
def oil(n):return ('ENGINE_OIL_CAPACITY_REFERENCE',{'capacity_l':n,'service_condition':'Capacity table; filter replacement condition not established'})
def coolant(n):return ('COOLANT_CAPACITY_REFERENCE',{'capacity_l':n,'approximate':True})
def trans(n):return ('MANUAL_TRANSMISSION_CAPACITY_REFERENCE',{'capacity_l':n})
add('MAHINDRA_THAR','Thar CRDe','NEF CRDe',base+'Thar/owners-manual-thar.html','Lubrication and capacities, CRDe manual',[oil(6),coolant(8),trans(1.75)])
add('MAHINDRA_SCORPIO','Scorpio LCCR S2',None,base+'SCORPIO-LCCR/owners-manual-SCORPIO-LCCR.html','Lubrication and capacities, LCCR S2 manual',[oil(7),coolant(7.5),trans(2)])
add('MAHINDRA_BOLERO','Bolero ZLX/SLX/SLE/LX',None,base+'BOLERO-ZLX-SLX-SLE-LX/owners-manual-BOLERO-ZLX-SLX-SLE-LX.html','Lubrication and capacities; this manual only; other Bolero manual versions report different values',[oil(6),coolant(5)])
add('MAHINDRA_XUV500','XUV500 W6/W8',None,base+'XUV500-W6-W8/owners-manual-XUV500-W6-W8.html','Lubrication and capacities, W6/W8 manual',[oil(6),coolant(8)])
add('MAHINDRA_XYLO','Xylo H series',None,base+'Xylo-H-Series/owners-manual-XYLO-H-SERIES.html','Lubrication and capacities, H series manual',[oil(6),coolant(8),trans(2.25)])
add('MAHINDRA_QUANTO','Quanto',None,base+'QUANTO/owners-manual-QUANTO.html','Section 2.3, Lubrication and Capacities',[oil(5),coolant(7),trans(2.25)])
for engine in ['mFalcon D75 (diesel)','mFalcon G80 (petrol)','mFalcon G80 (bi-fuel)']:
    add('MAHINDRA_KUV100','KUV100 NXT',engine,base+'KUVNXT/KUV100Trip.html','Lubrication and capacities; '+engine,[oil(3.5)])
add('MAHINDRA_XUV700','XUV700',None,base+'XUV700/XUV700-Owners-Manual.html','Wheel and tyre technical specifications',[('TYRE_SIZE_REFERENCE',{'sizes_as_reported':['235/65 R17','235/60 R18'],'scope_note':'Alternative by variant; verify exact tyre rating and vehicle placard'})])
add('MAHINDRA_SCORPIO_N','Scorpio N',None,'https://mvault-cloudfront.mahindra.com/Owner%27s-Manual/Scorpio%20N_HTML_31Aug2026_Z111/file3Dc405Busers5B500103205Bdownloads5B-z111-scorpio-n_om.ditamap.html','Section 10.1.2, tyre ratings',[('TYRE_SIZE_REFERENCE',{'sizes_as_reported':['245/65 R17 107H','255/60 R18 108H'],'scope_note':'Alternative by variant; verify exact vehicle placard'})])
add('MARUTI_SUZUKI_DZIRE','Dzire Tour S',None,'https://www.marutisuzuki.com/-/media/files/maruti/owners-mannual-pdfs/tour-s-owners-manual-_99011m74l53-74e.ashx?hash=9417EE4C088B2435D68B0F3CE4BCABEE5FD7FC08&la=en&modified=20180509133340#page=156','PDF page 156, specifications, Tour S only',[('TYRE_SIZE_REFERENCE',{'sizes_as_reported':['165/80 R14'],'rim_as_reported':'14 x 5J'})],publisher='Maruti Suzuki')
(R/'master-evidence-2026-12-06-034.json').write_text(json.dumps(b,indent=2,ensure_ascii=False)+'\n')
print(len(set(p['canonical_model_id_candidate'] for p in b['profiles'])),len(b['maintenance']))
