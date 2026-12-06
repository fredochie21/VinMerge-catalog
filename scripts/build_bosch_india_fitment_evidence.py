#!/usr/bin/env python3
"""Selected explicit Bosch India source application cells. Do not infer engine codes."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'enrichment/research'
ix=json.loads((R/'coverage-index-825.json').read_text()); ids={r['model_id'] for r in ix['records']};pending={r['model_id'] for r in ix['records'] if not r['fitment_evidence_count']}
# source id, PDF page, canonical ID, verbatim application subset, filter type, part.
rows=[
('pc',20,'TATA_ACE','Ace 0.7D','Oil filter','F 002 H20 264'),
('pc',20,'TATA_SUPER_ACE','Super Ace Mint','Oil filter','F 002 H23 434'),
('pc',23,'TATA_INDICA','Indica 1.4 Diesel','Oil filter','F 002 H20 264'),
('pc',25,'TATA_INDIGO','Indigo 1.4 Turbodiesel','Oil filter','F 002 H60 001'),
('pc',24,'TATA_NANO','Nano 0.6i CNG','Oil filter','F 002 H24 495'),
('pc',23,'TATA_SAFARI','Safari 2.0 Turbodiesel','Fuel filter assembly','F 002 H20 113'),
('pc',24,'TATA_SUMO','Sumo 3.0 Diesel','Oil filter','F 002 H24 411'),
('pc',24,'TATA_WINGER','Winger 1.9 Diesel','Oil filter','F 002 H23 566'),
('pc',20,'TATA_XENON','Xenon 3.0D','Fuel filter','9 451 037 407'),
('pc',25,'TATA_TIAGO','Tiago (Diesel); shared Tiago / Tigor(Diesel) row','Air filter','F 002 H26 395'),
('pc',25,'TATA_TIGOR','Tigor(Diesel); shared Tiago / Tigor(Diesel) row','Air filter','F 002 H26 395'),
('pc',20,'MAHINDRA_GENIO','Genio 2.5D','Oil filter','F 002 H23 439'),
('pc',24,'MAHINDRA_BOLERO','Bolero 2.5 BS III','Oil filter','F 002 H23 439'),
('pc',20,'MAHINDRA_PIK_UP','Pik up 2.5 Diesel 4x4','Fuel filter','F 002 H24 496'),
('pc',22,'MAHINDRA_QUANTO','Quanto 1.5D','Fuel filter','1 457 434 314'),
('pc',24,'MAHINDRA_SCORPIO','Scorpio 2.2 TD 4WD','Oil filter','F 002 H23 439'),
('pc',24,'MAHINDRA_THAR','Thar 2.5D 4x4','Air filter','F 002 H60 012'), # PDF p25 actual corrected below
('pc',24,'MAHINDRA_XUV500','XUV500 2.2D 4x4','Oil filter','F 002 H23 439'),
('pc',24,'MAHINDRA_XYLO','Xylo 2.2 TD mHawk','Oil filter','F 002 H23 439'),
('pc',24,'MARUTI_SUZUKI_ALTO','Alto 0.8i 12V','Oil filter','F 002 H23 550'),
('pc',23,'MARUTI_SUZUKI_BALENO','Baleno 1.6i','Oil filter','F 002 H20 377'),
('pc',24,'MARUTI_SUZUKI_CIAZ','Ciaz 1.4 Generation I','Oil filter','F 002 H23 550'),
('pc',24,'MARUTI_SUZUKI_DZIRE','Dzire Tour S CNG 1.2','Cabin air filter','F 002 H24 939'),
('pc',24,'MARUTI_SUZUKI_ERTIGA','Ertiga 1.4 CNG Generation I','Oil filter','F 002 H23 550'),
('pc',24,'MARUTI_SUZUKI_SWIFT','Swift 1.2i','Oil filter','F 002 H23 550'),
('pc',24,'MARUTI_SUZUKI_VITARA_BREZZA','Vitara Brezza 1.2','Cabin air filter','F 002 H24 940'),
('pc',24,'MARUTI_SUZUKI_WAGON_R','Wagon R 1.1i 16V','Cabin air filter','F 002 H24 943'),
('pc',20,'FORCE_MOTORS_TRAVELLER','Traveller 3350/3700 mm WB 2.6 Diesel','Oil filter','F 002 H23 437'),
('pc',23,'FORCE_MOTORS_TRAX','Trax 2.4D Tempo','Oil filter','9 451 037 445'),
('pc',24,'CHEVROLET_AVEO','Aveo 1.4i','Oil filter','F 002 H23 488'),
('pc',25,'CHEVROLET_CRUZE','Cruze 1.6','Oil filter','F 026 407 006'),
('pc',24,'CHEVROLET_SPARK','Spark 1.0 i','Oil filter','F 002 H23 523'),
('pc',25,'RENAULT_KWID','Kwid','Oil filter','F 002 H26 501'),
('pc',23,'SUZUKI_CELERIO','Celerio 1.0','Oil filter','F 002 H23 550'), # actual p24 and Maruti not Suzuki canonical: exclude below
('cv',13,'ASHOK_LEYLAND_BOSS','Boss 1112 LE','Oil filter','F 002 H23 572'),
('cv',13,'ASHOK_LEYLAND_CAPTAIN','Captain 2518 BS IV (D) 134 Kw (2014.12-->)','Fuel filter','F 002 H26 310'),
('cv',15,'ASHOK_LEYLAND_DOST','Dost 1.5TD Plus','Air filter','F 002 H24 999'),
('cv',17,'ASHOK_LEYLAND_ECOMET','eComet 1212 (D) 88 Kw (2010.10-->)','Oil filter','F 002 H20 241'),
('cv',12,'ASHOK_LEYLAND_LYNX','Lynx (D) 88 Kw (2005.05 -2010.10)','Air filter','F 002 H60 010'),
('cv',14,'ASHOK_LEYLAND_VIKING','Viking BS IV (D) 123 Kw (2016.12-->)','Oil filter','F 002 H23 572'),
('cv',25,'TATA_PRIMA','Prima 2528 K 6x4','Oil filter','F 002 H24 519'),
('cv',25,'TATA_LPT','LPT 909 EX (D) 66 Kw (2005.03 -2010.10)','Air filter','F 002 H23 564'),
('cv',26,'TATA_ULTRA','Ultra 3021.S BS6','Fuel filter','F 002 H25 960'),
]
sources={
'pc':dict(publisher='Bosch Automotive Aftermarket India',url='https://www.boschaftermarket.com/xrm/media/images/country_specific/in/parts_11/pdf_8/bosch-automotive-filters-india-catalogue.pdf',locator='Passenger and light commercial application chart; PDF page and exact application subset retained'),
'cv':dict(publisher='Bosch Automotive Aftermarket India',url='https://www.boschaftermarket.com/xrm/media/images/country_specific/in/services_and_support_1/downloads_10/pdf_5/cv_filter_catalogue.pdf',locator='Commercial vehicle brand-wise application chart; PDF page, model descriptor and filter column retained')}
profiles=[];fitments=[]
for s,page,i,v,cat,part in rows:
 assert i in ids,i
 if i not in pending or i=='SUZUKI_CELERIO':continue
 if i=='MAHINDRA_THAR':page=25
 # No universal claim where the source does not provide engine or date.
 key='BOSCH-IN-'+i+'-033';loc=f'PDF page {page}; {i.split("_")[0]}; {v}; {cat} application'
 profiles.append(dict(profile_key=key,canonical_model_id_candidate=i,model=v,engine=None,market='INDIA_BOSCH_CATALOGUE',document_scope='Explicit named catalogue application; engine code and date not inferred',source_ids=[s],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(pdf_page=page,application_as_reported=v,engine_code_status='NOT_SUPPLIED',build_interval_status='SEE_EXACT_SOURCE_DESCRIPTOR')))
 fitments.append(dict(model_id=i,profile_key=key,frame_codes=[],engine=None,variant_as_reported=v,category=cat,brand='Bosch',manufacturer_part_number=part,oe_reference=None,from_month=None,to_month=None,source_id=s,source_locator=loc,status='PENDING_REVIEW',production_eligible=False,commercial_data_reuse_status='NOT_ASSESSED',notes='India list only; confirm exact engine/frame/build date, OE number and variant. Some listed model descriptors are broad; no universal applicability or VIN match.'))
batch=dict(batch_id='MASTER-EVIDENCE-2026-12-06-033',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Selected exact India-market Bosch applications for previously uncovered models',production_eligible=False,notes=['Model and variant descriptors are as source-listed; engine codes, dates, fitment count and OE references are not invented. Commercial reuse not cleared.'],sources=sources,profiles=profiles,fitments=fitments,images=[])
(R/'master-evidence-2026-12-06-033.json').write_text(json.dumps(batch,ensure_ascii=False,indent=2)+'\n')
print(len(fitments))
