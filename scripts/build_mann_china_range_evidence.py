#!/usr/bin/env python3
"""Curated exact model-series matches from MANN-FILTER Chinese range; no VIN inference."""
import json
from pathlib import Path
from lxml import html
R=Path(__file__).resolve().parents[1]/'enrichment/research';C=R.parents[1]/'source-cache';ix=json.loads((R/'coverage-index-825.json').read_text())
s='mann-chinese-range';t='mann-tesla-model-y'
url='https://www.mann-filter.com/en/news-stories/chinese-range.html'
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-038',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='MANN-FILTER official Chinese-vehicle series application and Model Y prefilter evidence',production_eligible=False,notes=['Range page gives model series and shared OE reference lists, not specific engine/build intervals. OE references are row-level only and must not be interpreted as per-model assignments. Exact variant, date, component and VIN checks required.'],sources={s:{'publisher':'MANN+HUMMEL / MANN-FILTER','url':url,'locator':'Chinese model range tables, explicit model-series row, product type and MANN part number'},t:{'publisher':'MANN+HUMMEL / MANN-FILTER','url':'https://www.mann-filter.com/uk-en/catalogue/search-results/product.html/cuk46025_mann-filter.html','locator':'Model Y, EV motor code 4D1, 220 kW, 09/22–01/25; prefilter, 2 pieces'}},profiles=[],fitments=[],images=[],maintenance=[])
# Curated coordinate plus expected part safeguards against shifted tables; not a substring match.
rows=[
('BAIC_BJ80',41,8,'BJ80','W 712/80'),('BAIC_X25',35,3,'Senova X25','CUK 20 044'),('BAIC_X7',35,4,'Beijing X7','C 26 088'),
('BYD_ATTO_3',1,7,'BYD Atto 3','CUK 20 060'),('BYD_DOLPHIN',1,7,'Dolphin','CUK 20 060'),('BYD_SEAL',1,24,'Seal','CUK 21 033'),('BYD_TANG',1,9,'BYD Tang','C 34 022'),
('CHERY_TIGGO_8',4,8,'Tiggo 8','HU 6027 z'),('DONGFENG_KR',84,7,'Dongfeng Kinland KR','PL 484 X'),('DONGFENG_RICH',34,2,'Dongfeng Rich','CU 22 003'),
('EXEED_VX',74,2,'VX','C 26 093'),('FAW_J6',82,33,'FAW Jiefang J6','TB 1374 X'),('FAW_JH6',82,7,'JH6','CF 17 008/3'),
('FOTON_AUMAN',83,27,'Foton Auman GTL-E Series 6','PU 13 006 z'),('FOTON_AUMARK',85,11,'Foton Aumark','W 10 056'),('FOTON_TOANO',30,8,'Foton Toano','HU 6068 z'),
('GAC_EMPOW',11,2,'Empow','C 33 028'),('GAC_GS3',11,5,'GAC Trumpchi GS3','C 27 153'),('GAC_GS5',11,13,'GAC Trumpchi GS5','CUK 21 048'),('GAC_GS8',11,14,'GAC Trumpchi GS8','C 36 032'),
('GWM_POER',12,4,'GWM Poer','CUK 21 031'),('GWM_WINGLE_5',12,6,'Wingle 5','C 31 046'),('GWM_WINGLE_7',12,6,'Wingle 7','C 31 046'),
('HONGQI_H5',14,3,'Hongqi H5','CUK 23 068'),('HONGQI_H9',14,6,'Hongqi H9','CU 2345'),('HONGQI_E_HS9',14,6,'E-HS9','CU 2345'),('HONGQI_HS5',14,10,'Hongqi HS5','CU 24 009'),('HONGQI_HS7',14,16,'Hongqi HS7','C 28 064'),
('JAC_SUNRAY',13,5,'JAC Sunray','WDK 999'),('JETOUR_TRAVELLER',73,4,'Jetour Traveller','CUK 22 087'),('JETOUR_X70',4,7,'Jetour X70 Plus','C 27 089'),('JETOUR_X90',73,2,'X90','C 32 061'),
('JMC_BAODIAN',76,3,'JMC Baodian','CUK 20 027'),('LEAPMOTOR_C01',24,4,'C01','CUK 20 070'),('LEAPMOTOR_C10',24,2,'Leapmotor C10','CUK 25 081'),('LEAPMOTOR_C11',24,4,'Leapmotor C11','CUK 20 070'),('LEAPMOTOR_T03',4,15,'Leapmotor T03','CUK 20 052'),
('MAXUS_D90',30,2,'MAXUS D90','C 30 084'),('MAXUS_T60',30,2,'MAXUS T60','C 30 084'),('MG_MG3',6,5,'MG3 SW','C 2774'),('MG_MG4',6,7,'MG4','CUK 21 087'),('MG_MG5',5,14,'MG5','CUK 22 051'),('MG_MG6',5,14,'MG6','CUK 22 051'),('MG_ZS',5,13,'MG ZS','W 7075'),
('NETA_S',70,3,'NETA S','CUK 25 064-2'),('SINOTRUK_HOWO_HOWO_A7',83,29,'Howo A7','WK 962/7'),('SINOTRUK_HOWO_HOWO_T5G',83,25,'SINOTRUK Howo T5G','CU 4795/2'),('SINOTRUK_HOWO_HOWO_T7H',83,2,'SINOTRUK Howo T7H','HU 13 125/5 Z'),('SINOTRUK_HOWO_HOWO_TX',83,5,'SINOTRUK Howo TX','C 24 820')]
# MG3 SW is a distinct regional wagon derivative, not assumed to equal MG3 hatch master.
rows=[x for x in rows if x[0]!='MG_MG3']
def add(i,model,cat,part,loc,sid,extra=None,engine=None,fm=None,tm=None,qty=None):
 key=f'MANN-CHINA-{i}-038';extra=extra or {}
 b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=model,engine=engine,market='SUPPLIER_APPLICATION_MARKET_AS_LISTED',document_scope='Exact named application only, not universal fitment',source_ids=[sid],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims={'source_locator':loc}))
 b['fitments'].append(dict(model_id=i,profile_key=key,engine=engine,frame_codes=[],variant_as_reported=model,category=cat,brand='MANN-FILTER',manufacturer_part_number=part,oe_reference=None,from_month=fm,to_month=tm,quantity=qty,source_id=sid,source_locator=loc,status='PENDING_REVIEW',production_eligible=False,commercial_data_reuse_status='NOT_ASSESSED',notes='Source application listing only; check exact OE cross-reference for the VIN and variant. Shared row not a universal substitution.',**extra))
root=html.parse(str(C/'mann-cn-range.html'));tables=root.xpath('//table')
for i,ti,ri,model,expected in rows:
 tr=tables[ti-1].xpath('.//tr')[ri-1]; cells=tr.xpath('./td')
 names,cat,oe,part=[' '.join(c.text_content().split()) for c in cells]
 assert model in names and part==expected,(i,names,part)
 loc=f'Table {ti}, row {ri}; {names}; {cat}; {part}'
 add(i,model,cat,part,loc,s,{'source_application_row':names,'oe_references_as_reported_for_row':oe})
add('TESLA_MODEL_Y','Model Y EV 4D1 220 kW','Cabin air filter - prefilter','CUK 46 025',b['sources'][t]['locator'],t,{'dimensions_mm':{'length':456,'width':172,'height':26}},'4D1','2022-09','2025-01',2)
(R/'master-evidence-2026-12-06-038.json').write_text(json.dumps(b,indent=2,ensure_ascii=False)+'\n')
print('rows',len(b['fitments']))
