#!/usr/bin/env python3
"""Priority-two scoped tyre references from source-specific specification tables."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]/'enrichment/research'
ix=json.loads((R/'coverage-index-825.json').read_text())
pending={r['model_id'] for r in ix['records'] if not r['maintenance_evidence_count']}
kia='https://www.kia.com/content/dam/kwcms/mu/en/pdf/owners-manual/K2700_2022.pdf#page=275'
elf='https://www.isuzu.co.jp/support/information/environment/pdf/elf_d5.pdf#page=2'
forward='https://www.isuzu.co.jp/support/information/environment/pdf/forward_VR03.pdf#page=6'
ftr='https://www.isuzucv.com/en/app/site/pdf?file=ftr_specs_2024.pdf#page=1'
rows=[
('ASHOK_LEYLAND_BOSS','Ashok Leyland brochure (Truck Junction mirror)','https://pdf-assets.tractorjunction.com/truck-junction/assets/brochures/ashok-leyland-boss-1115.pdf#page=7','India','BOSS product specifications; grade-dependent sizes','235/75R17.5 14PR;8.25R20 16PR;8.25 x 20 16PR'),
('ASHOK_LEYLAND_DOST','Ashok Leyland South Africa','https://ashokleylandsa.co.za/dost%20dsd.html','South Africa','Dost DSD specification tyre row','185 R14 LT 8PR'),
('ASHOK_LEYLAND_ECOMET','Ashok Leyland brochure (Truck Junction mirror)','https://pdf-assets.tractorjunction.com/truck-junction/assets/brochures/ashok-leyland-ecomet-star-1415-7-cum.pdf#page=4','India','Ecomet 1415 tipper documented tyre alternatives','9.00 X 20 - 16PR;9R20 -16 PR'),
('ASHOK_LEYLAND_LYNX','Government of India LPSC','https://www.lpsc.gov.in/docs/32259.pdf#page=12','India procurement specification','Lynx Smart LS1308.3D4R 4200 mm WB H series BSIV chassis procurement requirement; not universal factory fitment','235/75R17.5 - 16PR'),
('ASHOK_LEYLAND_MITR','Ashok Leyland brochure (Team-BHP mirror)','https://www.team-bhp.com/forum/attachments/commercial-vehicles/2404879d1673506124-ashok-leyland-auto-expo-2023-mitr-ambulance-brochure.pdf#page=6','India','2023 MiTR ambulance technical specifications','7.00 R16 - 14 PR'),
('ASHOK_LEYLAND_OYSTER','Ashok Leyland original brochure (dealer mirror)','https://5.imimg.com/data5/PS/WO/SE/SELLER-7493099/ashok-leyland-oyster-diesel-bus.pdf#page=8','India','Oyster diesel bus tyre specification; school bias option separately noted','235/75R17.5 tubeless'),
('ASHOK_LEYLAND_PARTNER','ETGL Ashok Leyland','https://etglashokleyland.com/img/partner.pdf#page=4','Africa distributor','Partner brochure tyres row','215/75 R17.5'),
('BAIC_BJ60','BAIC brochure (Motorsgate mirror)','https://a.motorsgate.sa/wp-content/uploads/2024/11/BAIC-BJ60.pdf#page=4','Saudi Arabia','BJ60 tyre specifications options by grade','265/65 R18;275/50 R20-HT'),
('BAIC_BJ80','BAIC Qatar','https://www.baic.qa/public/en/models/bj80','Qatar','BJ80 product page tyre size','275/50 R20'),
('BAIC_D20','BAIC brochure (archive mirror)','https://autocatalogarchive.com/wp-content/uploads/2021/08/Baic-D20-2020-ZA.pdf#page=6','South Africa','D20 hatchback variant tyre options','175/65 R14;185/60 R15'),
('BAIC_X25','BAIC manual (German dealer mirror)','https://www.baic-muensterland.de/website/themes/baic-muensterland.de/dynamic/fe/Dokumente%20PDF/bedienungsanleitung-x25.pdf#page=255','Germany','X25 manual full-size tyre rows','195/55 R15;205/50 R16'),
('BAIC_X35','BAIC Saudi Arabia','https://baic.sa/wp-content/uploads/2022/12/X35English.pdf#page=1','Saudi Arabia','New X35 Elite / Elite Plus and Luxury respectively','205/60 R16;215/50 R17'),
('BYD_DOLPHIN','BYD New Zealand','https://www.bydauto.co.nz/storage/uploads/52c9c8f2-aaaf-49c1-8698-0cf45c4b2878/BYD-Dolphin-Spec-Sheet---Jan-2026.pdf#page=1','New Zealand','January 2026 Dolphin specification table','195/60 R16;205/50 R17'),
('BYD_E6','BYD India','https://byd-assets.s3.us-east-2.amazonaws.com/production/uploads/All-New%20e6%20Brochure.pdf#page=2','India','All-new e6 2022 leaflet configurations','215/55 R17'),
('BYD_SONG_PLUS','Al-Futtaim BYD','https://dam.alfuttaim.com/wps/wcm/connect/2310fcbd-a727-4930-aec4-1115bbc534fc/BYD%2BSong%2BPlus%2Bspecs%2Bsheet%2Bsep-25.pdf?MOD=AJPERES&mformat=true#page=1','UAE distributor','Song Plus September 2025 specification sheet tyre callout','235/50 R19'),
('BYD_TANG','BYD France','https://byd-automobiles.com/media/document/vehicule/nouveau-byd-tang-0624-bps-fr-66d703ae14c7d142006955.pdf#page=2','France','New Tang June 2024 specification list','265/45R21'),
('BYD_YUAN_PLUS','BYD','https://www.byd.com/material/byd-site/america-public/flyer/yuan-plus-flyer-en-20230545.pdf#page=2','Americas','Yuan Plus 2023 flyer, alternative grade sizes','215/60R17;215/55R18'),
('CADILLAC_XTS','Michelin Canada','https://www.michelin.ca/en/auto/manufacturers/cadillac/xts','Canada supplier','XTS paired front/rear size, year and grade unspecified','P245/45R19 98V front;P245/45R19 98V rear'),
('CHANGAN_ALSVIN','Changan brochure (Zigwheels mirror)','https://imgcdn.zigwheels.ph/brochures/138/2713/changan-alsvin-164834.pdf#page=2','Philippines','Alsvin 1.5L 5DCT Platinum and 1.5L 5DCT','185/55 R15'),
('CHANGAN_CS35_PLUS','Changan brochure (Zigwheels mirror)','https://imgcdn.zigwheels.ph/brochures/138/2715/changan-cs35-plus-519429.pdf#page=2','Philippines','CS35 Plus specification table variant options','215/55 R17;225/45 R18'),
('CHANGAN_CS55_PLUS','Changan Peru','https://www.changan.com.pe/media/p1tfmujf/ficha-tecnica-new-cs55-plus.pdf#page=2','Peru','New CS55 Plus tyre row, grades differ','225/60/R18;225/55/R19'),
('CHANGAN_CS75_PLUS','Changan Egypt','https://changan.com.eg/wp-content/uploads/2026/02/CS75-plus-Brochure.pdf#page=19','Egypt','CS75 Plus brochure 18-inch alloy option','225/60 R18'),
('CHANGAN_CS95','Changan Oman','https://changanoman.com/pdf/Changan_CS95.pdf#page=2','Oman','CS95 4WD Platinum','255/50 R20'),
('CHANGAN_EADO','Changan Egypt','https://changan.com.eg/wp-content/uploads/2026/02/EADO-Brochure.pdf#page=17','Egypt','Eado steel and alloy options by grade','205/60 R16;215/50 R17'),
('CHANGAN_HUNTER','MS Auto Africa','https://msautoafrica.com/wp-content/uploads/2024/11/Changan-Hunter-Specs.pdf#page=2','Africa distributor','Hunter specification table lists paired front/rear size among configurations; variant must be confirmed','245/70 R17 front;245/70 R17 rear'),
('CHERY_ARRIZO_7','Michelin Thailand','https://en.michelin.co.th/auto/browse-tyres/by-vehicle/chery/arrizo-7/arrizo-7/2025/1.6-l-125/195---65-R-15-91H','Thailand supplier','Arrizo 7 2025 1.6L 125 selector','195/65 R15 91H'),
('CHERY_ARRIZO_8','Chery Kazakhstan','https://astana.chery.kz/userdata/rubrics/rubrics_128/pdf_ru.pdf?1739287663=#page=1','Kazakhstan','Arrizo 8 specification tyre row','225/45 R18'),
('CHERY_TIGGO_2','Chery Kazakhstan','https://chery.kz/userdata/rubrics/rubrics_153/file_ru.pdf?1764342456=#page=1','Kazakhstan','Tiggo 2 specification tyre size','205/55 R16'),
('CHERY_TIGGO_3','Chery Tunisia','https://www.chery-tunisie.tn/BROCHURE/tiggo-3.pdf#page=2','Tunisia','Tiggo 3 brochure tyre dimensions','215/60R17'),
('CHERY_TIGGO_5','Michelin Philippines','https://www.michelin.com.ph/auto/manufacturers/chery/tiggo-5/tiggo-5','Philippines supplier','Tiggo 5 paired front/rear size; unspecified year/grade','225/65 R17 102H front;225/65 R17 102H rear'),
]
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-054',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Priority-two model-specific tyre references',production_eligible=False,notes=['Sizes are reference evidence only, not installation authorizations. Test-configuration tyres are not service recommendations. Supplier and mirror sources explicitly identified. Confirm exact build, placard, wheel, axle, load and speed index.'],sources={},profiles=[],fitments=[],images=[],maintenance=[])
for i,p,u,m,l,ss in rows:
 assert i in pending,i
 s=ss.split(';');key='TYRE-'+i+'-054';sid=key.lower();b['sources'][sid]=dict(publisher=p,url=u,locator=l)
 b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=i,market=m,document_scope=l,source_ids=[sid],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(tyre_size_candidates=s,source_locator=l)))
 b['maintenance'].append(dict(model_id=i,profile_key=key,category='TYRE_SIZE_REFERENCE',source_id=sid,source_locator=l,market=m,frame_codes=[],engine=None,tyre_size_candidates_as_reported=s,service_condition='Only source-defined configuration',status='PENDING_REVIEW',production_eligible=False,notes='Verify actual placard, OEM manual and VIN before use; no tyre substitution approval or pressure inferred.'))
(R/'master-evidence-2026-12-06-054.json').write_text(json.dumps(b,ensure_ascii=False,indent=2)+'\n')
print(len(rows))
