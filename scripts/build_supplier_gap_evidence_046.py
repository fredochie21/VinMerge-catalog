#!/usr/bin/env python3
"""Curated applications from Japanparts and Sakura catalogs, plus direct supplier listings."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]/'enrichment/research'
ix=json.loads((R/'coverage-index-825.json').read_text())
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-046',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Final residual model evidence; includes distributor listings and non-filter parts',production_eligible=False,notes=['Source-specific application only; no interchange inferred. Alternate part options recorded only where a single part is unambiguous or a named type is known. Commercial data reuse and release pending.'],sources={},profiles=[],fitments=[],images=[],maintenance=[])
def add(i,m,v,e,part,cat,url,loc,brand,market='SUPPLIER_CATALOGUE',start=None,end=None,frames=None,years=None,aux=None):
 key='GAP-'+i+'-046';sid=key.lower();frames=frames or []
 b['sources'][sid]=dict(publisher=brand,url=url,locator=loc)
 source_ids=[sid]
 if aux:
  b['sources'][sid+'-identity']=dict(publisher=aux[0],url=aux[1],locator=aux[2]);source_ids.append(sid+'-identity')
 b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=m,engine=e,market=market,document_scope='Named source application; not an exact VIN or global claim',source_ids=source_ids,scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(source_locator=loc,variant_as_reported=v,source_year_range_as_reported=years,frame_codes_as_reported=frames)))
 b['fitments'].append(dict(model_id=i,profile_key=key,frame_codes=frames,engine=e,variant_as_reported=v,category=cat,brand=brand,manufacturer_part_number=part,oe_reference=None,from_month=start,to_month=end,source_id=sid,source_locator=loc,status='PENDING_REVIEW',production_eligible=False,commercial_data_reuse_status='NOT_ASSESSED',notes='Match actual VIN, engine, build and regional specification; publication not cleared.'))
def az(i,m,v,e,p,c,u,s=None,t=None,frames=None):
 add(i,m,v,e,p,c,'https://www.azfilter.jp/catalogue/'+u,f'Application {m}; {v}; {e or "not specified"}; {p} ({c})','AZUMI',start=s,end=t,frames=frames)
def direct(i,m,v,e,p,c,u,loc,brand,s=None,t=None,years=None,oe=None):
 add(i,m,v,e,p,c,u,loc,brand,start=s,end=t,years=years)
 if oe:b['fitments'][-1]['oe_reference']=oe
az('JETOUR_DASHING','Jetour Dashing','1.5L X-1','SQRE4T15C','C21111','Oil filter','catalogue/application?body%5B%5D=X-1&brand_id=493&eng_no%5B%5D=SQRE4T15C&engine%5B%5D=1500&model_id%5B%5D=22853&product_id=496489','2022-09')
az('MAXUS_D60','MAXUS D60','1.5L D60','15E4E','C50001','Oil filter','application?body%5B%5D=D60&brand_id=478&eng_no%5B%5D=15E4E&engine%5B%5D=1500&model_id%5B%5D=23922&product_id=681978','2018-07','2023-03')
az('PEUGEOT_LANDTREK','Peugeot Landtrek','1.9L F70 KP1','D20T','FC80001','Diesel fuel filter','catalogue/application?body%5B%5D=F70+-+KP1&brand_id=69&eng_no%5B%5D=D20T&engine%5B%5D=1900&model_id%5B%5D=22377&product_id=61763953','2020-02')
az('SSANGYONG_RODIUS_STAVIC','SsangYong Rodius/Stavic II','2.2L A150 MPV 7P','D22DTR','OE14001','Oil filter element','application?body%5B%5D=A150+-+MPV+-7P&brand_id=84&eng_no%5B%5D=D22DTR&engine%5B%5D=2200&model_id%5B%5D=21786&product_id=496561','2015-08','2019-03')
az('PROTON_X70','Proton X70','1.8L; BTR M11 DSI transmission as listed','4G18TD','JT14002K','Transmission filter','catalogue/639651','2019-01')
direct('ISUZU_RODEO','Isuzu Rodeo','2004 3.2L V6 gas',None,'HP-1004','Oil filter','https://www.knfilters.com/oil-filters/isuzu/rodeo/','2004 Isuzu Rodeo 3.2L V6 gas HP-1004','K&N',years='2004')
direct('DFSK_GLORY_560','Dongfeng Glory 560','1.8 fuel injection',None,'OLP-005','Oil filter','https://premiumfilters.co/wp-content/uploads/2021/06/catalogo-premium-filters-2021.pdf#page=195','PDF p195 Dongfeng Glory 560 1.8 Finj 2020 onward oil filter','Premium Filters','2020-01')
direct('FORCE_MOTORS_GURKHA','Force Gurkha','Gurkha as listed in grouped application; engine/version unconfirmed',None,'ZA-4454','Engine air filter','https://zipfilters.com/pdf/ZIP_CATALOUGE_NOVEMBER_2024.pdf','Index row 4454, Gurkha listed in grouped application; verify exact filter','ZIP Filters')
direct('FORCE_MOTORS_URBANIA','Force Urbania','Van/minibus',None,'ZC-7076','Cabin air filter','https://www.zipfilters.com/pdf/ZIP_Price_List.pdf#page=18','PDF p18 FRCE URBANIA VAN-MINI BUS cabin filter ZC-7076','ZIP Filters')
direct('MAHINDRA_SCORPIO_N','Mahindra Scorpio N','2022 Z2/Z4/Z6 white paper',None,'6117','Cabin air filter','https://zipfilters.com/pdf/ZIP_CATALOUGE_NOVEMBER_2024.pdf#page=53','PDF p53 index part 6117, SCORPIO N 2022 Z2/Z4/Z6 white paper','ZIP Filters',years='2022 application')
direct('JMC_CARRYING','JMC Carrying Plus','2.8L 3.2 ton','4JB1','FA7657-HM','Engine air filter','https://lhenriques.com/lh/wp-content/uploads/2022/07/Cata%CC%81logo-Hardman-2022.pdf#page=51','PDF p51 JMC CARRYING PLUS 2.8L 3.2TON MOT 4JB1 (2018 onward)','Hardman Filters','2018-01',oe='CN39601AA')
direct('JMC_CONQUER','JMC Conquer','Named model; engine not specified',None,'IHF-GN3','Fuel filter','https://www.importacioneshildemaro.com/productos/ihf-gn3-filtro-de-combustible-jmc-conquer/','Application JMC Conquer; IHF-GN3; equivalence GN3-9155-AB','IHP EIRL',oe='GN3-9155-AB')
direct('NISSAN_DIESEL_UD_CONDOR','UD Trucks Condor MF','KC-MF260','MD92','FC-1805','Fuel filter','https://vector-autoparts.com/wp-content/uploads/2024/04/VECTOR-FILTERS-COMMERCIAL.pdf#page=688','PDF p688 UD TRUCKS CONDOR MF MD92 KC-MF260 1997–1999 fuel filter','Sakura Filter',years='1997-1999')
direct('OMODA_E5','OMODA E5','EV; front flat blade set 650/400 mm',None,'SJF65-40','Front wiper blade set','https://japko.it/media/q44ligex/omoda-jaecoo-japko-eng.pdf#page=4','PDF p4 SJF65-40 OMODA E5, front, 650/400 mm, 2 flat blades','Japko')
# Distributor evidence is explicitly distinguished; no OEM authorization or manufacturing provenance inferred.
def dist(i,m,v,e,p,c,u,loc,publisher,partbrand=None,years=None,aux=None):
 add(i,m,v,e,p,c,u,loc,publisher,market='DISTRIBUTOR_LISTING',years=years,aux=aux)
 b['fitments'][-1]['brand']=partbrand or 'UNCONFIRMED'
 b['fitments'][-1]['notes']='Supplier/distributor listing only; manufacturer provenance and exact VIN/build applicability require corroboration. Not approved for release.'
dist('ASHOK_LEYLAND_OYSTER','Ashok Leyland Oyster','Fuel tank bracket as listed',None,'F6C04514','Fuel tank mounting bracket','https://fpstechnologies.in/spares-available/ashok-leyland-parts-order-online-80.html','ASHOK LEYLAND BRACKETFUEL TANK FOR OYSTER F6C04514','FPS Technologies','Ashok Leyland as listed')
dist('DFSK_EC35','DFSK EC35','Named EC35 application',None,'3501500-CA01','Front brake pad assembly','https://machtimmachinery.com/products/system-components/brake-system/brake-pads/front-brake-pad-assy-3501500-ca01-for-dfsk-ec35-c37/','Front Brake Pad Assy 3501500-CA01 for DFSK EC35 C37','Machtim Machinery',aux=('Shindary','https://www.shindary.com/news/shindary-productsspare-parts-numbers-for-dfsk-ec35.html','Singapore-market EC35 list includes 3501500-CA01'))
for i,m in [('DONGFENG_CAPTAIN','Dongfeng Captain'),('DONGFENG_DFAC','Dongfeng Duolika DFAC')]:
 dist(i,m,'Named light truck application',None,'LF16015X-B','Oil filter','https://www.xrydongfeng.com/intake-and-exhaust-system/oil-filter-lf16015x-b-for-dongfeng-captain-dongfeng-duolika-truck-parts.html','LF16015X-B specifically listed for Dongfeng Captain and Duolika DFAC','XRY Dongfeng')
dist('FAW_TIGER','FAW Tiger V','CA1121 / CA1081',None,'1109070Q1014B','Engine air filter','https://tehfil24.ru/catalog/faw?page=9','FAW Tiger V CA1121 CA1081 air filter 1109070Q1014B','Tehfil','FAW as listed')
dist('GEELY_GX3_PRO','Geely GX3/PRO','Named GX3/PRO',None,'2032050600','Engine air filter','https://www.bebonauto.com/products-list/geely-gx3-pro_8','Genuine GEELY GX3/PRO Air filter 2032050600 as listed','BEBON','Geely as listed',aux=('AZUMI','https://www.azfilter.jp/catalogue/70432314','A82023 lists OE cross reference 2032050600; exact Pro application requires validation'))
dist('GWM_CANNON','GWM Cannon NPW','2.4L 2024 onward','GW4D24','R2975P','Oil filter','https://www.zivorauto.com.au/ryco-oil-filter-for-gwm-cannon-npw-2.4l-gw4d24-202','GWM Cannon NPW 2024 onward GW4D24','Zivor Auto','Ryco',years='2024 onward')
dist('JAC_N_SERIES','JAC N-Series N75','N75 Euro 4/5 as reported',None,'LF17535','Oil filter element','https://www.okisuzu.com/en/index.php?cid=94&m=productlist','LF17535 suitable for JAC N75 E4/5/N120','Bosket Industrial',aux=('Big Spare Parts','https://www.bigspareparts.com/en/truck-parts/jac/n-series/','N75 explicitly listed under JAC N-Series model series'))
dist('JAC_X200','JAC X200','Named X200',None,'1105012W6000','Fuel filter','https://www.yuchungpower.com/product-jac-x200-fuel-filter-1105012w6000-053211.html','JAC X200 Fuel Filter 1105012W6000','Yuchung Power')
dist('NETA_AYA','NETA AYA','2023+ as listed',None,'S11-5500320AD','Right side skirt trim','https://www.sineren-auto.com/e_products/Spare-parts-for-NETA-AYA-41-67.html','SINEREN S11-5500320AD Right Side Skirt Trim for NETA AYA 2023+','SINEREN','SINEREN',years='2023 onward')
dist('NETA_X','NETA X','Named X application',None,'S37-4421050','Rear middle taillight','https://www.sineren-auto.com/e_products/Spare-parts-for-NETA-X-41-66.html','SINEREN S37-4421050 Rear Middle Taillight for NETA X','SINEREN','SINEREN')
dist('OMODA_C7','OMODA C7','2024–2026 as reported',None,'301001574AA','Cabin filter OE identifier','https://cardir.ru/istochnik/1674/','Source card lists Omoda C7 cabin filter 301001574AA; secondary compilation, OEM confirmation pending','CarDir',years='2024–2026')
dist('PROTON_X50','Proton X50','Grouped Coolray/X50 catalogue application',None,'2032040600','Air filter assembly','https://cdn.supl.biz/media/proposals/attachments/2024/09/11/geely-mg-changan.pdf#page=23','PDF p23 Lichang catalogue explicitly titled GEELY COOLRAY / PROTON X50 AUTO PARTS; row 2 position 2 air filter assembly 2032040600','Jiangxi Lichang Auto Parts')
dist('SINOTRUK_HOWO_HOWO_6X4','Sinotruk HOWO 6x4','6x4 engine variant unspecified',None,'VG1246070031','Oil filter element','https://sinotruksgroup.com/product/howo-6x4-engine-oil-filter-element-jx1016-vg1246070031/','HOWO 6x4 Engine Oil Filter Element JX1016 VG1246070031','Sinotruk Group as listed',aux=('Hardman Filters','https://lhenriques.com/lh/wp-content/uploads/2022/07/Cata%CC%81logo-Hardman-2022.pdf#page=51','PDF p51 FO4353-HM cross reference VG1246070031, WEICHAI SINOTRUK; does not establish 6x4 alone'))
dist('SINOTRUK_HOWO_HOWO_8X4','Sinotruk HOWO 8x4','2009 version 8x4 dump truck medium/long cab',None,'WG1642230230','Left rear fender assembly','https://www.sinotruk-factory.com/wp-content/uploads/2024/09/Howo-Dump-Truck-Spare-Parts-Catalog.pdf#page=54','PDF p54 section 1.35 09 version HOWO 8x4 dump truck fender, row 1 WG1642230230 left','HOWO parts catalogue','Sinotruk as listed')
assert len({r['model_id'] for r in b['fitments']})==len(b['fitments'])
(R/'master-evidence-2026-12-06-046.json').write_text(json.dumps(b,indent=2,ensure_ascii=False)+'\n')
print(len(b['fitments']))
