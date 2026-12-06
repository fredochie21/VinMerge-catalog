#!/usr/bin/env python3
"""Curated supplier application rows. Review-only, not blanket fitment."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]/'enrichment/research'
ix=json.loads((R/'coverage-index-825.json').read_text())
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-040',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Exact supplier catalogue applications, curated European and online rows',production_eligible=False,notes=['Source model, engine and stated dates retained. Open end means not stated, not current applicability. All fitments require VIN/build/market and data-rights review.'],sources={},profiles=[],fitments=[],images=[],maintenance=[])
def add(i,model,variant,engine,power,start,end,part,category,source,url,locator,market,frames=None):
 key='MANN-'+i+'-040';frames=frames or []
 b['sources'][source]=dict(publisher='MANN+HUMMEL / MANN-FILTER',url=url,locator='Exact model and engine application rows; see individual record')
 b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=model,engine=engine,market=market,document_scope='Exact named catalogue variant; no individual VIN; combined headings retain source scope',source_ids=[source],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(source_locator=locator,variant_as_reported=variant,power_as_reported=power,frame_codes_as_reported=frames)))
 b['fitments'].append(dict(model_id=i,profile_key=key,frame_codes=frames,engine=engine,variant_as_reported=variant,category=category,brand='MANN-FILTER',manufacturer_part_number=part,oe_reference=None,from_month=start,to_month=end,source_id=source,source_locator=locator,status='PENDING_REVIEW',production_eligible=False,commercial_data_reuse_status='NOT_ASSESSED',notes='Supplier application only; confirm actual VIN, engine, chassis and market before use.'))
eu='https://www.mann-filter.com/content/dam/mann-filter/communication-media/brochures-catalogs/mann-filter-catalog-cars-transporters-2024-26-interactive.pdf'
rows=[
 ('DAEWOO_LEGANZA', 'Leganza', '2.0i 16V', 'T 20 SED', '93 (126)', '2000-07', '2004-04', 'W 712/75', 121),
 ('KIA_BONGO', 'Bongo III', '2.4 TDCi', 'D4BH', '69 (94)', '2004-01', None, 'W 930/26', 225),
 ('KIA_K2500_K2700', 'K-Serie', 'K 2500 2.5 CRDi', 'D4CB', '95 (129)', '2010-01', None, 'W 930/26', 227),
 ('KIA_STONIC', 'Stonic (YB)', '1.2 CVVT (YB)', 'G4LF', '62 (84)', '2021-11', None, 'W 811/80', 233),
 ('MG_HS', 'HS', '1.5 EHS Hybrid', '15E4E', '209 (284)', '2023-01', None, 'W 7030', 302),
 ('MG_TF', 'MG TF', '115', 'K1.6', '85 (115)', '2002-03', '2009-12', 'W 713/28', 385),
 ('OPEL_MOKKA', 'Mokka, Mokka X', '1.4 Turbo', 'B14XFT', '112 (152)', '2016-09', None, 'W 7056', 334),
 ('VAUXHALL_MOKKA', 'Mokka, Mokka X', '1.4 Turbo', 'B14XFT', '112 (152)', '2016-09', None, 'W 7056', 448),
 ('VAUXHALL_VIVARO', 'Vivaro Life (K0)', '2.0 (K0)', 'DW10FDDU', '106 (144)', '2020-09', None, 'W 7063', 449),
]
for i,m,v,e,p,s,t,part,page in rows:
 loc=f'PDF page {page}; '+('combined CHEVROLET EUROPE / DAEWOO (GM) heading; ' if i.startswith('DAEWOO') else '')+f'{m}; {v}; {e}; {p}; oil filter column'
 add(i,m,v,e,p,s,t,part,'Oil filter','mann-eu-2024-26',eu,loc,'EUROPEAN_CATALOGUE')
for i,m,head,page,start in [('VOLVO_CARS_S90','S90 II','S90 II / V90 II / V90 II Cross Country',462,'2016-03'),('VOLVO_CARS_V90','V90 II','S90 II / V90 II / V90 II Cross Country',462,'2016-03'),('VOLVO_CARS_V60','V60 II','S60 III / V60 II / V60 II Cross Country',464,'2018-06')]:
 add(i,m,'2.0 D4','D 4204 T14','140 (190)',start,None,'HU 8014 z','Oil filter','mann-eu-2024-26',eu,f'PDF page {page}; combined heading {head}; 2.0 D4; D 4204 T14; oil filter column','EUROPEAN_CATALOGUE')
url='https://www.mann-filter.com/mea-en/catalogue/search-results/product.html/hu6004x_mann-filter.html'
for i,model,frame in [('MINI_HATCH','MINI hatch','R56'),('MINI_CONVERTIBLE','MINI convertible','R57'),('MINI_COUPE','MINI coupe','R58'),('MINI_ROADSTER','MINI roadster','R59')]:
 add(i,model,'2.0 SD Diesel (R55,R56,R57,R58,R59,R60,R61)','N47C20A','105 kW','2011-03','2016-10','HU 6004 x','Oil filter','mann-mini-hu6004x',url,'Product application row, combined frame list; dates refer to entire row, not individual production span','MEA_CATALOGUE',[frame])
url='https://www.mann-filter.com/au-en/catalog/search-results/product.html/hu6047z_mann-filter.html'
for i,m,v,e,p,s in [('GENESIS_G80','G80 II (RG)','2.2','D4HF','154 kW','2021-06'),('GENESIS_GV70','GV70','2.2','D4HF','148 kW','2022-05'),('ISUZU_TF_TFR_TFS','TFR/TFS','1.9 DDI','RZ4E-TC','110 kW','2021-10')]:
 add(i,m,v,e,p,s,None,'HU 6047 z','Oil filter','mann-au-hu6047z',url,f'Product application row {m}; {v}; {e}; {p}','AU_CATALOGUE')
add('HYUNDAI_PALISADE','Palisade','3.8 GDI V6','G6DN','217 kW','2018-12',None,'CUK 24 017','Cabin air filter','mann-pal-cuk24017','https://www.mann-filter.com/mea-en/catalogue/search-results/product.html/cuk24017_mann-filter.html','Palisade 3.8 GDI V6 application row','MEA_CATALOGUE')
(R/'master-evidence-2026-12-06-040.json').write_text(json.dumps(b,indent=2,ensure_ascii=False)+'\n')
print(len(b['fitments']))
