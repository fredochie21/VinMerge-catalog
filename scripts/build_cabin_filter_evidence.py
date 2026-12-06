#!/usr/bin/env python3
"""Manually audited exact model-heading cabin filter applications from MANN 2024–26."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]/'enrichment/research';ix=json.loads((R/'coverage-index-825.json').read_text())
source='mann-cabin-2024-26'
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-035',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Explicit passenger and EV cabin filter applications, catalogue heading scope only',production_eligible=False,notes=['All models refers only to the stated catalogue heading and restrictions, not every vehicle in a master model family. Year ranges are heading ranges, not exact vehicle production dates. Open ranges limited to source edition.'],sources={source:{'publisher':'MANN+HUMMEL / MANN-FILTER','url':'https://www.mann-filter.com/content/dam/mann-filter/communication-media/brochures-catalogs/mann-filter-catalog-cars-transporters-2024-26-interactive.pdf','locator':'2024–26 catalogue / model heading and cabin air filter column; PDF page in each row'}},profiles=[],fitments=[],images=[],maintenance=[])
rows=[
('BMW_I3',102,'i3 (I01)','2013 onward','CU 23 005-2','Through 2016-01',None,'2016-01',None),
('BMW_I4',102,'i4 (G26)','2021 onward','CU 30 007'),
('BMW_IX',102,'iX (I20)','2021 onward','CUK 33 006'),
('BMW_IX3',102,'iX3 (G08)','2020 onward','CUK 30 007'),
('BMW_X2',104,'X2 (F39)','2018 onward','CU 23 015-2'),
('CADILLAC_ATS',116,'ATS','2013 onward','CUK 24 003'),
('CADILLAC_SRX',117,'SRX II','2009 onward','CU 2442'),
('CADILLAC_XT4',117,'XT4','2018 onward','CUK 24 003'),
('CADILLAC_XT5',117,'XT5','2016 onward','CUK 24 003'),
('CADILLAC_XTS',117,'XTS','2012 onward','CUK 24 003'),
('CHEVROLET_CAPTIVA',118,'Captiva',None,'CUK 2622'),
('DACIA_DUSTER',143,'Duster II','2018 onward','CU 22 011'),
('DACIA_JOGGER',143,'Jogger','2022 onward','CU 22 011'),
('DACIA_LOGAN',145,'Logan III','2021 onward','CU 22 011'),
('DACIA_SANDERO',146,'Sandero III','2021 onward','CU 22 011'),
('DACIA_SPRING',147,'Spring','2020 onward','CUK 21 025'),
('DODGE_CHALLENGER',149,'Challenger','2011 onward','CU 28 003'),
('FORD_EXPLORER',168,'Explorer IV','2019 onward','CU 28 009'),
('JAGUAR_I_PACE',218,'I-PACE (X590)','2018 onward','CU 1919'),
('NISSAN_LEAF',313,'Leaf II (ZE1/ZE1E)','2017 onward','CU 15 001'),
('OPEL_GRANDLAND',331,'Grandland X','2017 onward','CU 29 003-2'),
('PEUGEOT_306',342,'306','1993 onward','CU 3435','Without air conditioning'),
('PEUGEOT_4007',346,'4007','2007–2013','CU 2141'),
('PORSCHE_TAYCAN',355,'Taycan','2019 onward','FP 32 007'),
('RENAULT_ALASKAN',360,'Alaskan (U3)','2017 onward','CU 22 028'),
('TESLA_MODEL_3',425,'Model 3','2017 onward','FP 25 015','2 pieces',None,None,2),
('TESLA_MODEL_S',425,'Model S',None,'CUK 25 044','Through 2016-03',None,'2016-03',None),
('TESLA_MODEL_X',425,'Model X',None,'CUK 33 007'),
('VAUXHALL_GRANDLAND',446,'Grandland X','2017 onward','CU 29 003-2'),
]
for row in rows:
    i,page,head,years,part,*rest=row
    cond,fm,tm,qty=(rest+[None]*4)[:4]
    key=f'MANN-CABIN-{i}-035'; loc=f'PDF page {page}; {head}; {years or "year not specified"}; All models within heading; {cond or "no further restriction on row"}; CA column'
    b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=head,engine=None,market='SUPPLIER_APPLICATION_MARKET_AS_LISTED',document_scope='Exact model heading and catalogue conditions only',source_ids=[source],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims={'source_locator':loc,'heading_year_range_as_reported':years,'application_condition':cond}))
    b['fitments'].append(dict(model_id=i,profile_key=key,frame_codes=[],engine=None,model_heading_as_reported=head,variant_as_reported='All models under heading',category='Cabin air filter',brand='MANN-FILTER',manufacturer_part_number=part,oe_reference=None,from_month=fm,to_month=tm,quantity=qty,source_id=source,source_locator=loc,status='PENDING_REVIEW',production_eligible=False,commercial_data_reuse_status='NOT_ASSESSED',notes='Check exact cabin HVAC system, date, region, steering position, OE reference, supersession and VIN before ordering. Review-only application.'))
(R/'master-evidence-2026-12-06-035.json').write_text(json.dumps(b,indent=2,ensure_ascii=False)+'\n')
print(len(rows))
