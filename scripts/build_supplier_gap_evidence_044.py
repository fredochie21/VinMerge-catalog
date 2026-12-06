#!/usr/bin/env python3
"""Curated applications from Japanparts and Sakura catalogs, plus direct supplier listings."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]/'enrichment/research'
ix=json.loads((R/'coverage-index-825.json').read_text())
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-044',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Explicit Asian passenger, EV and commercial vehicle supplier applications',production_eligible=False,notes=['Source-specific application only; no interchange inferred. Alternate part options recorded only where a single part is unambiguous or a named type is known. Commercial data reuse and release pending.'],sources={},profiles=[],fitments=[],images=[],maintenance=[])
def add(i,m,v,e,part,cat,url,loc,brand,market='SUPPLIER_CATALOGUE',start=None,end=None,frames=None,years=None,aux=None):
 key='GAP-'+i+'-044';sid=key.lower();frames=frames or []
 b['sources'][sid]=dict(publisher=brand,url=url,locator=loc)
 source_ids=[sid]
 if aux:
  b['sources'][sid+'-identity']=dict(publisher=aux[0],url=aux[1],locator=aux[2]);source_ids.append(sid+'-identity')
 b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=m,engine=e,market=market,document_scope='Named source application; not an exact VIN or global claim',source_ids=source_ids,scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(source_locator=loc,variant_as_reported=v,source_year_range_as_reported=years,frame_codes_as_reported=frames)))
 b['fitments'].append(dict(model_id=i,profile_key=key,frame_codes=frames,engine=e,variant_as_reported=v,category=cat,brand=brand,manufacturer_part_number=part,oe_reference=None,from_month=start,to_month=end,source_id=sid,source_locator=loc,status='PENDING_REVIEW',production_eligible=False,commercial_data_reuse_status='NOT_ASSESSED',notes='Match actual VIN, engine, build and regional specification; publication not cleared.'))
url='https://japanparts.it/media/wblaraqy/catalogo-filtri-cinesi_japanparts.pdf'
rows=[
('BAIC_X55','BAIC SENOVA X55','1.5 (BJ7153), 130 kW',None,'FAA-CD0','Cabin air filter',2,'2023-12',None),
('FAW_BESTURN','BESTURN (FAW) B70','1.8, 102 kW','CA4GD5','FA-325S','Engine air filter',3,'2012-06',None),
('CHANGAN_ALSVIN','ALSVIN','1.5, 79 kW',None,'FA-CN033S','Engine air filter',7,'2018-05',None),
('CHERY_TIGGO_3','TIGGO 3','2.0, 102 kW','SQR484F','FA-023S','Engine air filter',12,'2007-05','2010-12'),
('DFSK_C31','DONGFENG XIAOKANG C31','1.2, 65 kW',None,'FA-057S','Engine air filter',14,'2014-11',None),
('DFSK_C32','DONGFENG XIAOKANG C32','1.2, 65 kW',None,'FA-057S','Engine air filter',14,'2014-12',None),
('DFSK_C35','DONGFENG XIAOKANG C35','1.4, 74 kW',None,'FA-057S','Engine air filter',14,'2013-07',None),
('EXEED_LX','EXEED (CHERY) LX','1.6, 145 kW',None,'FAA-CN002S','Cabin air filter',18,'2019-10',None),
('EXEED_TXL','EXEED (CHERY) TXL','1.6 AWD, 145 kW',None,'FAA-CN002S','Cabin air filter',18,'2019-04',None),
('GWM_WINGLE_6','GREAT WALL WINGLE 6 Pick-up','2.0 TD 4x4, 105 kW',None,'FA-037S','Engine air filter',28,'2014-05',None),
('JETOUR_X90_PLUS','JETOUR X90 PLUS','2.0, 187 kW',None,'FA-0929JM','Engine air filter',31,'2022-11',None),
('MAXUS_DELIVER_9','DELIVER 9 Furgonato','2.0 D FWD, 109 kW',None,'FO-CN005','Oil filter',33,'2022-01',None),
('MAXUS_T90','T90','2.0, 157 kW',None,'FO-001JM','Oil filter',34,'2021-11',None),
('MG_MARVEL_R','MARVEL R','EV (EP21), 132 kW',None,'FAA-039JM','Cabin air filter',35,'2021-02',None),
('MG_MG3','MG 3 (_5LFP_)','1.5 Hybrid+, 143 kW',None,'FA-0164JM','Engine air filter',36,'2024-02',None),
('MG_4_EV','MG 4','EV 150 kW',None,'FAA-040JM','Cabin air filter',36,'2022-07',None),
('MG_RX5','MG (SAIC) RX5','1.5, 124 kW',None,'FA-0136JM','Engine air filter',39,'2018-09',None),
('MG_RX8','MG RX8','2.0 AWD, 165 kW',None,'FO-001JM','Oil filter',39,'2020-09',None),
]
for i,m,v,e,p,c,page,s,t in rows:
 add(i,m,v,e,p,c,url,f'PDF page {page}; {m}; {v}; {c} column','Japanparts',start=s,end=t)
add('GEELY_COOLRAY','GEELY BINYUE','1.5, 133 kW',None,'FA-069S','Engine air filter',url,'PDF page 20, BINYUE 1.5 133 kW; OEM explicitly identifies Coolray as Binyue in China','Japanparts','CHINA_VARIANT_AS_LISTED',start='2023-05',aux=('Geely','https://www.geely.com/en/news/2024/geely-coolray-units-sold-globally','Coolray is named Binyue in China; no export variant equivalence inferred'))
# Explicit alternate cabin filter offerings are avoided; use single clear petrol/EV listed type.
add('MAXUS_MIFA_9','MAXUS MIFA 9','Wiper blade, 650 mm; position not specified',None,'HY-065','Wiper blade','https://japanparts.it/media/vx0bhaxq/maxus-japan-eng.pdf','PDF page 4; HY-065 wiper blade, model MIFA 9, length 650 mm','Japanparts')
add('OMODA_C5','OMODA C5','1.5 Turbo, 108 kW',None,'FO-279JM','Oil filter',url,'PDF page 40; OMODA C5 1.5 Turbo; FO-279JM explicitly listed alongside FO-279S; confirm particular version','Japanparts',start='2023-11')
add('JAECOO_J7','JAECOO J7','1.6, 108 kW',None,'FA-CN001S','Engine air filter',url,'PDF page 31; J7 1.6 108 kW; engine air filter column','Japanparts',start='2024-10')
add('MAXUS_V80','V80 Furgonato','EV80 92 kW',None,'FAA-155JM','Cabin air filter',url,'PDF page 35; EV80 explicitly listed; alternate FAA-166JM also listed; verify filter configuration','Japanparts',start='2020-01')
add('MG_ZS_EV','MG ZS Fuoristrada chiuso','EV (CSA7001), 105 kW',None,'FAA-075JM','Cabin air filter',url,'PDF page 37; EV CSA7001; alternate FAA-077JM also listed; verify filter configuration','Japanparts',start='2019-03',frames=['CSA7001'])
sakura='https://www.sakurafilter.com/products/'
def sk(i,m,v,e,p,c,years=None,url=None,loc=None):
 add(i,m,v,e,p,c,url or sakura+'sak001-'+p.lower()+'/export?type=pdf',loc or f'Application entry {m}; {v}; {years or "year not specified"}','Sakura Filter',years=years)
sk('DAIHATSU_GRAN_MAX','DAIHATSU GRAN MAX','1.3L',None,'C-1138','Oil filter','2008-2020','https://www.sakurafilter.com/applications/aut001-com001-dai001-gra000002-13l000005-not001-not001-130001-na-2008/export?type=pdf')
sk('HYUNDAI_MIGHTY','HYUNDAI Mighty II','Mighty II',None,'A-39050','Engine air filter','2015')
sk('ISUZU_N_SERIES_ELF','ISUZU ELF(NKR)','Hybrid diesel',None,'EO-1501','Oil filter','2015')
sk('MITSUBISHI_ATTRAGE','MITSUBISHI ATTRAGE','Gasoline',None,'C-1011','Oil filter','2012')
sk('FUSO_CANTER','FUSO CANTER','2.8L 4M40','4M40','A-1067','Engine air filter','1995',sakura+'sak001-a-1067')
for i in ['FUSO_ROSA','MITSUBISHI_FUSO_ROSA']:
 sk(i,'FUSO ROSA','5.2L 4M51','4M51','A-1067','Engine air filter','1997',sakura+'sak001-a-1067')
for i in ['FUSO_FIGHTER','MITSUBISHI_FUSO_FIGHTER']:
 sk(i,'FUSO FIGHTER FN','Fighter FN',None,'EF-10100','Fuel filter','2019')
sk('HINO_RK','HINO RK1J','RK1J','J08C','A-1340','Engine air filter','2003',sakura+'sak001-a-1340')
sk('UD_TRUCKS_KUZER','NISSAN UD Kuzer','Kuzer, engine unreported',None,'FC-18340','Fuel filter')
sk('UD_TRUCKS_CRONER','UD Nissan Croner','PICE 250 & 280 as reported; confirm engine',None,'A-61640','Engine air filter',loc='Product remark UD Nissan Croner, PICE 250 & 280')
sc='https://vector-autoparts.com/wp-content/uploads/2024/04/VECTOR-FILTERS-COMMERCIAL.pdf'
sk('ISUZU_FVM','ISUZU FVM13SRX17T','FVM13SRX17T','6SA1T','A-10134','Engine air filter primary','1992-1996',sc,'PDF p287; FVM13SRX17T; 6SA1T; Air Filter Primary A-10134')
sk('ISUZU_FVR','ISUZU FVR900 MEDIUM','FVR900 MEDIUM','6SA1','O-1301','Oil filter full flow',None,sc,'PDF p288; FVR900 MEDIUM; 6SA1; Oil Filter Full Flow O-1301')
sk('ISUZU_GIGA','ISUZU GIGA TRUCK','ADG-CYJ77','6UZ1-T','F-1503','Fuel filter','2006-2007',sc,'PDF p288; GIGA TRUCK; 6UZ1-T ADG-CYJ77; fuel filter F-1503')
add('ISUZU_N_SERIES','ISUZU N SERIES','N2800P (NKR17L)','4ZE1','Z91C','Oil filter','https://www.gud.co.za/wp-content/uploads/pdftemp/Part_Z91C_f65532a2a5c462e7ec179ececf71b5c5.pdf#page=9','PDF p9; N2800P (NKR17L); 4ZE1 2.6 petrol; 1993–1998','GUD','ZA_CATALOGUE',frames=['NKR17L'],years='1993-1998')
def mann(i,m,v,e,p,c,u,s=None,t=None,loc=None,frames=None):
 add(i,m,v,e,p,c,u,loc or f'Named application {m}; {v}; {e}','MANN-FILTER',start=s,end=t,frames=frames)
for i in ['FUSO_SUPER_GREAT','MITSUBISHI_FUSO_SUPER_GREAT']:
 mann(i,'MITSUBISHI FUSO (DAIMLER) Super Great','350, 257 kW','6R10-T2 (OM471LA)','HU 12 001 z','Oil filter','https://www.mann-filter.com/uk-en/catalogue/search-results/product.html/hu12001z_mann-filter.html','2010-04')
mann('HINO_700_PROFIA','HINO 700 (Profia)','71941, 302 kW','E13C-TI (Euro 3/4)','PU 9041 z','Fuel filter','https://www.mann-filter.com/mea-en/catalogue/search-results/product.html/pu9041z_mann-filter.html','2003-09')
mann('NISSAN_DIESEL_UD_QUON','NISSAN DIESEL / UD TRUCKS Quon','LKG-CD5ZL, 257 kW','GH11TA','W 1126/11','Oil filter','https://www.mann-filter.com/mea-en/catalogue/search-results/product.html/w1126/11_mann-filter.html','2010-04',frames=['LKG-CD5ZL'])
mann('VOLVO_TRUCKS_FMX','VOLVO TRUCKS FM / FMX / FMX Classic','FM 330, FMX 330, 243 kW','D11C-330 E5/EEV','C 31 1345/1','Engine air filter','https://www.mann-filter.com/us-en/catalog/search-results/product.html/c311345/1_mann-filter.html','2009-04')
mann('RENAULT_TRUCKS_K','RENAULT TRUCKS K','K 380','DTI11 Euro 6','W 11 025','Oil filter','https://www.mann-filter.com/content/dam/website/mann-filter/mann-filter-com/en/documents/MF_Guide-2020_Euro6_A4_Interaktiv.pdf#page=101',loc='PDF p101; K 380 DTI11 Euro 6; oil filter W 11 025')
mann('SCANIA_G_SERIES','SCANIA G','G 230, 169 kW','DC9 16-230 E4','6893330101','Oil centrifuge rotor paper insert','https://www.mann-filter.com/my-en/catalog/search-results/product.html/6893330101_mann-filter.html','2007-10','2019-05',loc='G 230 DC9 16-230 E4; paper insert for oil centrifuge rotor without gasket; not full-flow filter')
# India manufacturer sources; preserve variant limitations rather than infer engine code.
for i,m,v,part in [('TATA_NEXON','TATA NEXON','TATA NEXON as listed','S 3A77 A2'),('TATA_HARRIER','HARRIER','HARRIER (D)','S 3C60 A2'),('TATA_ALTROZ','ALTROZ','ALTROZ P 1.2 L','S 3D40 A2'),('TATA_PUNCH','PUNCH','PUNCH 1.2 L','S 3D40 A2')]:
 add(i,m,v,None,part,'Engine air filter','https://autolightagency.com/wp-content/uploads/2024/10/Lv-Catalogue-Sofima-Filters-2024-2.pdf#page=12',f'PDF p12; {v}; air filter; supplier application','SOFIMA','INDIA_CATALOGUE')
add('MAHINDRA_KUV100','Mahindra KUV100','KUV100 listed, variant not reported',None,'1001CAA14881N','Fuel filter','https://beekaygroup.in/wp-content/uploads/2024/09/Mahindra-top-100-Partline-Catalogue.pdf#page=7','PDF p7, fuel filter, applicable model KUV100','Mahindra','INDIA_CATALOGUE')
add('MAHINDRA_BOLERO_PICKUP','Mahindra Bolero Pickup','Bolero Pick-Up (D), zig zag',None,'358.131-231','Fuel filter','https://hellaeconnect.com/new_web/uploads/communication/2023/02/02/362571de6e2de35b8a7370ea1775e17d.pdf#page=39','PDF p39; BOLERO PIK-UP diesel zig zag application','HELLA','INDIA_CATALOGUE')
add('MAHINDRA_XUV700','Mahindra XUV700','XUV700 listed, variant not reported',None,'S0305D020021N','Fuel filter','https://beekaygroup.in/wp-content/uploads/2024/09/Mahindra-top-100-Partline-Catalogue.pdf#page=7','PDF p7, fuel filter, applicable model XUV700','Mahindra','INDIA_CATALOGUE')
# Explicit part number/model entries, not blanket approval.
assert len({r['model_id'] for r in b['fitments']})==len(b['fitments'])
(R/'master-evidence-2026-12-06-044.json').write_text(json.dumps(b,indent=2,ensure_ascii=False)+'\n')
print(len(b['fitments']))
