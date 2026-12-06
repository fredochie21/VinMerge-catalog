#!/usr/bin/env python3
"""Curated applications from Japanparts and Sakura catalogs, plus direct supplier listings."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]/'enrichment/research'
ix=json.loads((R/'coverage-index-825.json').read_text())
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-045',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Exact supplier and OEM-number applications for residual master-model gaps',production_eligible=False,notes=['Source-specific application only; no interchange inferred. Alternate part options recorded only where a single part is unambiguous or a named type is known. Commercial data reuse and release pending.'],sources={},profiles=[],fitments=[],images=[],maintenance=[])
def add(i,m,v,e,part,cat,url,loc,brand,market='SUPPLIER_CATALOGUE',start=None,end=None,frames=None,years=None,aux=None):
 key='GAP-'+i+'-045';sid=key.lower();frames=frames or []
 b['sources'][sid]=dict(publisher=brand,url=url,locator=loc)
 source_ids=[sid]
 if aux:
  b['sources'][sid+'-identity']=dict(publisher=aux[0],url=aux[1],locator=aux[2]);source_ids.append(sid+'-identity')
 b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=m,engine=e,market=market,document_scope='Named source application; not an exact VIN or global claim',source_ids=source_ids,scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(source_locator=loc,variant_as_reported=v,source_year_range_as_reported=years,frame_codes_as_reported=frames)))
 b['fitments'].append(dict(model_id=i,profile_key=key,frame_codes=frames,engine=e,variant_as_reported=v,category=cat,brand=brand,manufacturer_part_number=part,oe_reference=None,from_month=start,to_month=end,source_id=sid,source_locator=loc,status='PENDING_REVIEW',production_eligible=False,commercial_data_reuse_status='NOT_ASSESSED',notes='Match actual VIN, engine, build and regional specification; publication not cleared.'))
def az(i,m,v,e,p,c,u,s=None,t=None,frames=None):
 add(i,m,v,e,p,c,'https://www.azfilter.jp/catalogue/'+u,f'Application {m}; {v}; {e or "not specified"}; {p} ({c})','AZUMI',start=s,end=t,frames=frames)
az('NISSAN_TERRA','Nissan Terra','2.5 D23 JD23TT GL','QR25DE','C22224','Oil filter','application?body%5B%5D=D23+-+JD23TT+GL&brand_id=62&eng_no%5B%5D=QR25DE&engine%5B%5D=2500&model_id%5B%5D=22107&product_id=496264','2018-03')
az('BAIC_BJ40','BAIC BJ40','2.0L B40L','HY4C20B','C33069','Oil filter','catalogue/application?brand_id=492&model_id%5B%5D=22805','2021-10')
az('BYD_E6','BYD e6 I','e6EV','TYC120A','AC80017','Cabin air filter','application?body%5B%5D=e6EV&brand_id=453&eng_no%5B%5D=TYC120A&engine%5B%5D=122&model_id%5B%5D=21641&product_id=70809518','2011-10')
az('BYD_SHARK','BYD Shark 6','1.5L PAHA LHD, PAHB RHD','BYD476ZQF','AC80051SET','Cabin air filter','application?brand_id=453&model_id%5B%5D=23699','2024-05')
az('CHERY_ARRIZO_3','Chery Arrizo 3','1.5L A19','SQRD4G15','C21111','Oil filter','catalogue/application?body%5B%5D=A19&brand_id=448&eng_no%5B%5D=SQRD4G15&engine%5B%5D=1500&model_id%5B%5D=22482&product_id=496217','2014-11')
az('GEELY_AZKARRA','Geely Azkarra','1.5L NL-3B T772KD','JLH-3G15TD','OE82001','Oil filter element','catalogue/application?brand_id=431&model_id%5B%5D=23148','2020-04')
az('GEELY_MONJARO','Geely Monjaro','2.0L KX11','JLH-4G20TDB','OE45002','Oil filter element','catalogue/application?brand_id=431&model_id%5B%5D=22354','2022-01')
az('GEELY_OKAVANGO','Geely Okavango','1.5L VX11','JLH-3G15TD','AC82011','Cabin air filter','71073951','2020-11')
az('GENESIS_G90','Genesis G90','3.5L RS4','G6DS','OE11009','Oil filter element','catalogue/50276580','2022-02')
az('GENESIS_GV80','Genesis GV80','3.5L JX1','G6DS','OE11009','Oil filter element','catalogue/50276580','2019-11')
az('JAECOO_J8','Jaecoo J8','2.0L T26','SQRF4J20C','C21111','Oil filter','catalogue/application?brand_id=517&model_id%5B%5D=23070','2023-08')
az('ROLLS_ROYCE_SPECTRE','Rolls-Royce Spectre','RR25 EV','XE2','AC32008CSET','Cabin air filter','680511','2023-10')
az('SSANGYONG_KORANDO','SsangYong Korando','1.6L C300','D16DTF','OE14003','Oil filter element','catalogue/566748','2019-02')
az('SSANGYONG_TORRES','SsangYong Torres','1.5L J100','G15DTF','OE14003','Oil filter element','catalogue/566748','2022-06')
az('VAUXHALL_COMBO','Opel (Vauxhall) Combo (Corsa)','1.2L B05','A13FD','OE41078','Oil filter element','application?brand_id=67&model_id%5B%5D=1899','2012-01','2016-03')
az('JMC_VIGUS','JMC Vigus Work','2.5L','JX4D25A5L','A80050','Engine air filter','catalogue/application?body%5B%5D=not+stated&brand_id=461&eng_no%5B%5D=JX4D25A5L&engine%5B%5D=2500&model_id%5B%5D=23044&product_id=79210797','2020-07')
def direct(i,m,v,e,p,c,u,loc,brand,s=None,t=None,years=None,oe=None):
 add(i,m,v,e,p,c,u,loc,brand,start=s,end=t,years=years)
 if oe:b['fitments'][-1]['oe_reference']=oe
direct('BAIC_BJ60','BAIC-ORV BJ60','1.5T EREV AWD 403 kW','A156T2H','W 711/80','Oil filter','https://www.mann-filter.com/id-id/katalog/hasil-pencarian/produk.html/w711/80_mann-filter.html','BJ60 1.5T EREV AWD, 1498 cc, 08/24 onward','MANN-FILTER','2024-08')
for i,m,y in [('BAIC_D20','D20','2017-2020'),('BAIC_X35','X35','2019-2024')]:
 direct(i,'BAIC '+m,'1.5L 4-cylinder',None,'C-1028','Oil filter','https://tpi-mexico.com/wp-content/uploads/2025/05/Catalogo-de-Filtros-Automotrices-Sakura-2025-para-Autos-Camionetas-y-Vehiculos-Comerciales.pdf#page=12',f'PDF p12, BAIC {m} {y}, 1.5L oil filter C-1028','Sakura Filter',years=y)
for i,m in [('ASHOK_LEYLAND_MITR','MITR Bus'),('ASHOK_LEYLAND_PARTNER','Partner')]:
 direct(i,'Ashok Leyland '+m,'NALT ZD30 TCIC BS3/BS4','ZD30','358.174-971','Fuel filter','https://hellaeconnect.com/new_web/uploads/communication/2022/07/05/9bedaa23930120e897512cba37f5aedb.pdf#page=30','PDF p30; Ashok Leyland Partner MITR Bus NALT ZD30 TCIC BS3&BS4','HELLA')
for i,m,p in [('DAEWOO_CIELO_RACER','Cielo / Racer','GFAD-005'),('DAEWOO_MAGNUS','Magnus (Epica)','GFAD-011')]:
 direct(i,'Daewoo '+m,'Named model only; variant not supplied',None,p,'Engine air filter','https://download.part-kom.ru/onnuri/%D0%9A%D0%B0%D1%82%D0%B0%D0%BB%D0%BE%D0%B3%20%D0%B2%D0%BE%D0%B7%D0%B4%D1%83%D1%88%D0%BD%D1%8B%D1%85%20%D1%84%D0%B8%D0%BB%D1%8C%D1%82%D1%80%D0%BE%D0%B2.pdf#page=11',f'PDF p11, DAEWOO {m}, air filter {p}','ONNURI')
direct('FIAT_TORO','Fiat Toro','1.3 16V Volcano 129 kW','T270','W 7003','Oil filter','https://www.mann-filter.com/sg-en/catalog/search-results/product.html/w7003_mann-filter.html','Fiat Toro 1.3 16V Volcano T270 1332 cc','MANN-FILTER','2021-04')
for i,m,v,p,y in [('FOTON_TUNLAND','Tunland','2.8 DI','OLP-122','2012-2014'),('FOTON_VIEW','View','2.2 DI','OLP-008','2007-2011')]:
 direct(i,'Foton '+m,v,None,p,'Oil filter','https://premiumfilters.co/wp-content/uploads/2017/08/CatalogoPremium2017_2018_Web.pdf#page=131',f'PDF p131 FOTON {m} {v} {y}; oil filter column','Premium Filters',years=y)
direct('GAC_GN6','GAC GN6','1.5L A06','4A15J1','AC0457C','Cabin air filter','https://www.jsfilter.jp/catalogue/filter/105872711/AC0457','GN6 12.21–12.22, 1500 4A15J1 A06','JS Filters','2021-12','2022-12')
direct('MAHINDRA_JEETO','Mahindra Jeeto','Named Jeeto application',None,'358.210-031','Engine air filter','https://hellaeconnect.com/new_web/uploads/communication/2022/07/05/9bedaa23930120e897512cba37f5aedb.pdf#page=30','PDF p30; Mahindra Jeeto air filter','HELLA',oe='0313AAU03331N')
direct('HINO_AK','Hino AK Bus','H07C bus','H07C','HI115BK-FFE0','Fuel filter','https://www.benya.com.tw/proimages/pdf_catalogues/TRUCK/HINO_MODEL.pdf#page=95','PDF p95, row 756 HINO AK BUS H07C FUEL FILTER','BEN-YA',oe='23401-1060')
direct('HINO_BUS','Hino BUS','BB40M 3400','3B','FC158J','Fuel filter','https://www.jsfilter.jp/catalogue/filter/27359/FC158J','HINO BUS, BB40M 3B, 01.97–07.99','JS Filters','1997-01','1999-07')
direct('PROTON_IRIZ','Proton Iriz','S4PE VVT','S4PE VVT','260340-0660','Oil filter','https://assets.denso-sales.co.za/production/products/CG_Filters_Catalogue_2023-2024.pdf#page=41','PDF p41, IRIZ S4PE VVT 2014–2016 spin-on','DENSO Cool Gear',years='2014-2016',oe='PC121102')
direct('PROTON_SAGA','Proton Saga','Model heading; variant unreported',None,'W 811/80','Oil filter','https://www.mann-filter.com/content/dam/mann-filter/communication-media/brochures-catalogs/mann-filter-catalog-cars-transporters-2024-26-interactive.pdf#page=360','PDF p360 Proton Saga oil filter column; engine not specified','MANN-FILTER')
direct('NETA_V','NETA V / V-II','2022–2024 EV',None,'19522680','Cabin air filter','https://en.acdelco.co.th/cms/catalog/pdf/ACDelco%20Catalog%202.%20Filter.pdf#page=12','PDF p12 NETA V,V-II 2022–2024 cabin filter','ACDelco',years='2022-2024',oe='WQT81F-019')
direct('SSANGYONG_ACTYON','SsangYong Actyon','2000 Xdi 104 kW',None,'MD-341','Oil filter','https://www.acomee.com.mx/catalogos/catalogosa/ALCO-FILTERS%20APPLICATIONS%20CATALOG.pdf#page=283','PDF p283 Actyon 2000 Xdi 104 kW Jan 2007 onward','ALCO','2007-01')
direct('TATA_TELCOLINE','Tata 207 Pick-Up Telcoline','2.0 D','483 DL','W 930/11','Oil filter','https://www.mann-filter.com/content/dam/mann-filter/communication-media/brochures-catalogs/mann-filter-catalog-cars-transporters-2024-26-interactive.pdf#page=424','PDF p424 207 Pick-Up Telcoline 2.0 D 483 DL oil filter','MANN-FILTER')
direct('VAUXHALL_MOVANO','Vauxhall Movano Mk III (C)','Chassis/Cab (U9) 2.2 D',None,'FAA-027JM','Cabin air filter','https://ashika.it/en/app/src-veh/?k=80676','Vauxhall Movano Mk III chassis/cab 2.2D; part FAA-027JM listed; verify power/year version','Ashika',oe='1613733080')
direct('SCANIA_S_SERIES','Scania S 450','8X2/6 chassis 35t 331 kW','DC13.143/148','SA 17590','Engine air filter primary','https://catalog.hifi-filter.com/en-GB/directory-list/application/brand/scania/e3111b6f-fd58-11e8-8c9a-005056867867/model/s-450/6f6722ad-17d8-11ec-840e-005056867867/version/scania-s-450/35b65a2f-61a9-11e9-b9fc-005056867867','S 450 8X2/6 chassis, DC13.143/148, primary air SA 17590','HIFI FILTER','2016-09')
# OE identifiers transcribed from Autel sensor list; not universal sensor approval.
tp='https://www.maxitpms.com/u/cms/www/202509/TS900_V2.30_FunctionList_EU.pdf'
for i,m,s,t,oe,v in [
 ('DFSK_GLORY_500','DFSK Fengguang 500/Glory 500','2021-01','2025-12','3641050FS01','Schrader'),
 ('DFSK_GLORY_580','DFSK Fengguang 580/Glory 580','2019-01','2025-12','3641050FS01','Schrader'),
 ('GEELY_GEOMETRY_C','Geely Geometry C','2020-01','2025-06','6600273895','SAT'),
 ('GEELY_STARRAY','Geely Starray','2023-05','2025-06','6608064280','SAT')]:
 direct(i,m,f'433 MHz; {v} OE sensor variant',None,oe,'TPMS sensor OE identifier',tp,f'MX-Sensor V2.30 EU list; {m}, {s}–{t}, 433 MHz, {v}, OE identifier {oe}','Autel',s,t,oe=oe)
 b['fitments'][-1]['brand']=v
 b['fitments'][-1]['notes']='OE identifier as listed by Autel; confirm actual sensor, valve, frequency and relearn procedure. Not a universal interchange claim.'
assert len({r['model_id'] for r in b['fitments']})==len(b['fitments'])
(R/'master-evidence-2026-12-06-045.json').write_text(json.dumps(b,indent=2,ensure_ascii=False)+'\n')
print(len(b['fitments']))
