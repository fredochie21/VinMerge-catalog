#!/usr/bin/env python3
"""GM 2024 TechLink U.S./Canada oil quantities with filter and ACDelco references."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]/'enrichment/research'
ix=json.loads((R/'coverage-index-825.json').read_text())
sid='gm-techlink-2024-oil'
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-041',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='GM TechLink 2024 U.S. and Canada: oil capacities with filter and ACDelco PNs',production_eligible=False,notes=['Manufacturer document, October 2024 revision B. Model-year, engine RPO, applicable drivetrain and pan retained. Verify actual service procedure and oil level; no cross-region or later-year substitution.'],sources={sid:dict(publisher='General Motors TechLink',url='https://gm-techlink.com/wp-content/uploads/2024/11/TechLink-engine-oil-capacities-2024_B.pdf',locator='2024 engine oil capacities (with filter), US and Canada only, PDF pp.1–3')},profiles=[],fitments=[],images=[],maintenance=[])
def add(id,model,engine,desc,cap,grade,pn,page):
 key=f'GM-{id}-{len(b["profiles"])+1:02}-041';loc=f'PDF page {page}; {model}; model year 2024; {desc}; RPO {engine}; oil capacity with filter and ACDelco PN'
 b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=id,model=model,engine=engine,market='US_CANADA',document_scope='Manufacturer table; model year 2024 only; exact configuration as stated',source_ids=[sid],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(source_locator=loc,model_year=2024,engine_description_as_reported=desc)))
 b['maintenance'].append(dict(model_id=id,profile_key=key,category='ENGINE_OIL_REFILL_REFERENCE',source_id=sid,source_locator=loc,market='US_CANADA',frame_codes=[],engine=engine,model_year=2024,oil_and_filter_l=cap,oil_specification_as_reported=grade,service_condition='Oil capacity with filter as documented; '+desc,status='PENDING_REVIEW',production_eligible=False,notes='Confirm RPO, drivetrain, oil pan and appropriate owner manual. Follow specified procedure and verify final level.'))
 b['fitments'].append(dict(model_id=id,profile_key=key,frame_codes=[],engine=engine,variant_as_reported=model+' '+desc,category='Oil filter',brand='ACDelco',manufacturer_part_number=pn,oe_reference=None,from_month=None,to_month=None,model_year=2024,source_id=sid,source_locator=loc,status='PENDING_REVIEW',production_eligible=False,commercial_data_reuse_status='NOT_ASSESSED',notes='Manufacturer table part number; no implied other applications.'))
for model in ['CT4','CT5','XT6']:add('CADILLAC_'+model,model,'LSY','2.0L L4',5.0,'dexos1 0W-20','PF66',3)
for brand,model,page in [('CHEVROLET','Colorado',1),('GMC','Canyon',2)]:
 for pan,l in [('aluminum pan',5.2),('plastic pan',5.7)]:add(brand+'_'+model.upper(),model,'L3B','2.7L L4 with '+pan,l,'dexos1 5W-30','PF66',page)
for brand,model,page in [('CHEVROLET','Equinox',1),('GMC','Terrain',2)]:
 for drive,l in [('FWD',4.0),('AWD',5.0)]:add(brand+'_'+model.upper(),model,'LSD','1.5L L4 '+drive,l,'dexos1 0W-20','PF64',page)
for id,model,page in [('CHEVROLET_SILVERADO','Silverado 1500',1),('CHEVROLET_SUBURBAN','Tahoe/Suburban',1),('GMC_SIERRA','Sierra 1500',2),('GMC_YUKON','Yukon/XL',2)]:add(id,model,'L84','5.3L V8',7.6,'dexos1 0W-20','PF63',page)
add('GMC_ACADIA','Acadia','LK0','2.5L L4',5.2,'dexos1 0W-20','PF66',2)
(R/'master-evidence-2026-12-06-041.json').write_text(json.dumps(b,indent=2,ensure_ascii=False)+'\n')
print(len(set(r['model_id'] for r in b['maintenance'])),len(b['maintenance']))
