#!/usr/bin/env python3
"""Exact manufacturer and supplier model/variant rows, review only."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]/'enrichment/research'
ix=json.loads((R/'coverage-index-825.json').read_text())
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-043',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Direct OEM and supplier application listings',production_eligible=False,notes=['India-market Maruti Suzuki is explicitly scoped, including Suzuki model-family IDs; no global extrapolation. Combined marque/variant headings remain visible. Year-only manufacturer dates not converted to production months.'],sources={},profiles=[],fitments=[],images=[],maintenance=[])
def add(i,m,v,e,part,cat,url,loc,market,brand='MANN-FILTER',start=None,end=None,frames=None,years=None):
 key='DIRECT-'+i+'-043';sid=key.lower();frames=frames or []
 b['sources'][sid]=dict(publisher='Maruti Suzuki India Limited' if brand=='Maruti Suzuki Genuine Parts' else 'MANN+HUMMEL / MANN-FILTER',url=url,locator=loc)
 b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=m,engine=e,market=market,document_scope='Explicit model/variant in source; no individual VIN',source_ids=[sid],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(source_locator=loc,variant_as_reported=v,source_year_range_as_reported=years,frame_codes_as_reported=frames)))
 b['fitments'].append(dict(model_id=i,profile_key=key,frame_codes=frames,engine=e,variant_as_reported=v,category=cat,brand=brand,manufacturer_part_number=part,oe_reference=None,from_month=start,to_month=end,source_id=sid,source_locator=loc,status='PENDING_REVIEW',production_eligible=False,commercial_data_reuse_status='NOT_ASSESSED',notes='Only source listing configuration; verify actual VIN, build date, engine and market.'))
def ms(i,m,v,e,p,cat,path,years):
 add(i,m,v,e,p,cat,'https://www.marutisuzuki.com/genuine-parts/'+path,f'This item fits: {m}; {years}; {v}','INDIA_MARUTI_SUZUKI','Maruti Suzuki Genuine Parts',years=years)
ms('SUZUKI_CELERIO','CELERIO','LDI',None,'16510M83M00','Oil filter','oil-filter/16510m83m00','2015 - 2021')
ms('SUZUKI_CIAZ','CIAZ','E15A VDI+','E15A','16510M83M00','Oil filter','oil-filter/16510m83m00','2019 - Till Present')
ms('SUZUKI_ERTIGA','ERTIGA','K15B VXI AT','K15B','16510M68K00','Oil filter','filter-assembly-oil/16510m68k00','2018 - 2019')
ms('SUZUKI_DZIRE_SWIFT_DZIRE','DZIRE','VDI',None,'16510M86J20','Oil filter','oil-filter/16510m86j20','2012 - 2017')
ms('SUZUKI_XL6','XL6','AT K15C ALPHA','K15C','16510M68K00','Oil filter','filter-assembly-oil/16510m68k00','2022 - Till Present')
ms('SUZUKI_FRONX','FRONX','DELTA K12N 5AGS','K12N','16510M65L10','Oil filter','oil-filter/16510m65l10','2023 - Till Present')
ms('SUZUKI_GRAND_VITARA_HYBRID','GRAND VITARA','M15D ALPHA +','M15D','13780M76TB0','Engine air filter','air-filter/13780m76tb0','2022 - Till Present')
ms('MARUTI_SUZUKI_GRAND_VITARA','GRAND VITARA','5MT ALPHA AWD',None,'16510M68K00','Oil filter','filter-assembly-oil/16510m68k00','2022 - Till Present')
ms('MARUTI_SUZUKI_JIMNY','JIMNY','ALPHA 4AT',None,'16510M68K00','Oil filter','filter-assembly-oil/16510m68k00','2023 - Till Present')
add('SUZUKI_APV','APV','1.5','G15A','CU 1827/1','Cabin air filter','https://www.mann-filter.com/mea-fr/catalogue/resultats-de-la-recherche/produit.html/cu1827/1_mann-filter.html','Suzuki APV 1.5 G15A, 68 kW','MEA_CATALOGUE',start='2009-03')
add('FORD_F_150','F-150','4.2 V6','4.2L V6 Ford','W 940/81','Oil filter','https://www.mann-filter.com/my-en/catalog/search-results/product.html/w940/81_mann-filter.html','F-150 4.2 V6, 151 kW','MY_CATALOGUE',start='1996-11',end='2003-10')
add('FORD_TOURNEO','Tourneo Connect III / Grand Tourneo Connect (V761)','1.5 Plug-in Hybrid','DUCC','C 31 057','Engine air filter','https://www.mann-filter.com/uk-en/catalogue/search-results/product.html/c31057_mann-filter.html','Tourneo Connect III / Grand Tourneo Connect (V761), 110 kW','UK_CATALOGUE',start='2024-10',frames=['V761'])
add('LINCOLN_AVIATOR','Aviator','3.0T','C30PDTX','CUK 28 001','Cabin air filter','https://www.mann-filter.com/ph-en/catalog/search-results/product.html/cuk28001_mann-filter.html','Lincoln Aviator 3.0T, 261 kW','PH_CATALOGUE',start='2019-11')
add('LINCOLN_NAVIGATOR','Navigator','3.5T','C35PDTD','W 8037','Oil filter','https://www.mann-filter.com/au-en/catalog/search-results/product.html/w8037_mann-filter.html','Lincoln Navigator 3.5T, 261 kW','AU_CATALOGUE',start='2015-11',end='2017-11')
url='https://www.mann-filter.com/ph-en/catalog/search-results/product.html/cu23003_mann-filter.html'
for i,m in [('CHRYSLER_VOYAGER','Voyager'),('CHRYSLER_GRAND_VOYAGER','Grand Voyager')]:
 add(i,m,'2.8 CRD (RT)','ENS','CU 23 003','Cabin air filter',url,'Combined Chrysler Voyager / Grand Voyager (RT) application row, 120 kW','PH_CATALOGUE',start='2007-10',frames=['RT'])
add('DODGE_GRAND_CARAVAN','Grand Caravan','3.3L V6 F.I. VIN R',None,'MF 1031','Fuel filter','https://www.mann-filter.com/us-en/catalog/search-results/product.html/mf1031_mann-filter.html','Dodge, model year 1998, Grand Caravan V6 201 3.3L F.I. VIN R','US_CATALOGUE',years='1998 model year')
eu='https://www.mann-filter.com/content/dam/mann-filter/communication-media/brochures-catalogs/mann-filter-catalog-cars-transporters-2024-26-interactive.pdf'
add('DAEWOO_MATIZ','Matiz (Spark)','0.8 (KLYA)','F8CV','W 67/2','Oil filter',eu,'PDF p121 combined CHEVROLET EUROPE / DAEWOO (GM); Matiz (Spark), 0.8 (KLYA), 37 kW','EUROPEAN_CATALOGUE',start='1998-09',end='2005-05',frames=['KLYA'])
add('DAEWOO_LANOS','Lanos','1.4','A 14 SMS','W 712/75','Oil filter',eu,'PDF p121 combined CHEVROLET EUROPE / DAEWOO (GM); Lanos 1.4, 55 kW; exact marque to be confirmed','EUROPEAN_CATALOGUE',start='1997-07',end='2010-12')
add('DAEWOO_TACUMA_REZZO','Rezzo (Tacuma)','2.0','X20SED','W 712/75','Oil filter',eu,'PDF p122 combined CHEVROLET EUROPE / DAEWOO (GM); Rezzo (Tacuma) 2.0, 89 kW; confirm marque','EUROPEAN_CATALOGUE',start='2000-09',end='2004-12')
add('DAEWOO_NUBIRA','Nubira I','1.6 16V (KLAJ)','A 16 DMS','WK 55/3','Fuel filter','https://www.mann-filter.com/mea-en/catalogue/search-results/product.html/wk55/3_mann-filter.html','Combined CHEVROLET EUROPE / DAEWOO (GM), Nubira I, 78 kW','MEA_CATALOGUE',start='1996-11',end='2003-07',frames=['KLAJ'])
(R/'master-evidence-2026-12-06-043.json').write_text(json.dumps(b,indent=2,ensure_ascii=False)+'\n')
print(len(b['fitments']))
