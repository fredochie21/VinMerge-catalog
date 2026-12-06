#!/usr/bin/env python3
"""Curated scoped tyre size evidence from manufacturer and supplier documents."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]/'enrichment/research'
ix=json.loads((R/'coverage-index-825.json').read_text());pending={r['model_id'] for r in ix['records'] if not r['maintenance_evidence_count']}
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-050',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Model-specific tyre reference candidates from manufacturer, manual mirror and supplier documents',production_eligible=False,notes=['Sizes are scoped to the stated source model or configuration and not universal fitment. No pressure, load rating or installation approval inferred. Supplier and mirror provenance explicitly retained.'],sources={},profiles=[],fitments=[],images=[],maintenance=[])
af='https://isuzu-intl.com/wp-content/uploads/2024/05/Eng-Isuzu-Trucks-All-in-one-Catalog-Africa-compressed.pdf'
giga='https://isuzu-astra.com/wp-content/uploads/2021/01/2021-ISUZU-GIGA-FVR-4x2.pdf#page=3'
rows=[
('BMW_I3','Michelin Africa','https://africa.michelin.com/en/auto/manufacturers/bmw/i3/i3','Africa supplier selector','i3 paired front/rear 155/70 R19 84Q; year and grade unspecified',['155/70 R19 84Q front','155/70 R19 84Q rear']),
('DAIHATSU_GRAN_MAX','Daihatsu','https://www.daihatsu.co.jp/service/torisetu/granmax/pdf/gran_max_slim_2506.pdf#page=145','Japan','Owner manual tyre/wheel table p145',['165/80R14 97/95Q LT']),
('DAIHATSU_MIRA','Daihatsu service information (third-party mirror)','https://livetodai.com/uploads/short-url/w2DrAK1JOTuKCYY80R7TfIpBFe0.pdf#page=7','Manual market unspecified','Mira/Cuore L500 service information section 1.18; car/van shared row',['145/70R12 69S']),
('HONDA_CITY','Honda Cars India','https://www.hondacarindia.com/web-data/brochures/pdfs/Honda%20City%20Reinforced%20Safety%20Brochure%20April%202024_new11.pdf#page=24','India','April 2024 City 1498cc brochure tyre type and size; alternate grades',['185/60 R15 84H','185/55 R16 83H']),
('HONDA_PILOT','Honda USA','https://automobiles.honda.com/pilot/specs-features-trim-comparison?statusCode=301','US','2026 Pilot trim comparison, Tires row; alternative trim sizes',['255/50 R20','255/60 R18','265/60 R18 (Rugged Terrain)']),
('HYUNDAI_COUNTY','Automotores Gildemeister','https://hyundaicamiones.pe/wp-content/uploads/2021/09/FT_COUNTY_2PUERTAS-web.pdf#page=1','Peru distributor','County two-door bus, D4GA15 Euro IV, 23+1 seats, tyre specification',['205/75 R17.5 - 10PR']),
('HYUNDAI_CRETA','Hyundai South Sudan','https://hyundai-ssd.com/creta/','South Sudan','Creta product page tyre options; grade unspecified',['205/65 R16','215/60 R17']),
('HYUNDAI_ELANTRA_AVANTE','TKM Motors','https://tkmmotors.com/assets/vehicles/specifications/TKM_Hyundai_Elantra_2026_1.5L_CVT_GLX_Elite_Specification_EN.pdf#page=2','Distributor market unspecified','2026 Elantra 1.5L CVT GLX Elite front tyre size',['225/45 R17 front']),
('HYUNDAI_H_1_GRAND_STAREX','Hyundai 2014 owner manual (third-party mirror)','https://vanlife-travel.ru/wp-content/uploads/2020/02/hyundai-h1-grand-starex-owners-manual-2014.pdf#page=350','Except China','2014 H-1 Grand Starex TQ manual, tyres and wheels table, wagon/van',['215/70R16C']),
('HYUNDAI_PALISADE','Hyundai','https://www.hyundai.com/content/dam/hyundai/wallan/en/data/marketing/brochure/product/palisade-2026/PALISADE_LX3_K3_AFRICA_LHD_EN_REV3.pdf#page=16','Africa LHD','2026 Palisade LX3 2.5 T-GDI/HEV brochure tyre options; grade not specified',['235/65R18','255/50R20','265/45R21']),
('HYUNDAI_PORTER','Hyundai Nishat','https://hyundai-nishat.com/wp-content/uploads/2026/01/Price-List-Porter-05-Jan-26.pdf#page=1','Pakistan','5 Jan 2026 Porter High Deck specifications',['195/70R15C']),
('HYUNDAI_VENUE','Hyundai Motor','https://www.hyundai.com/content/hyundai/worldwide/en/newsroom/detail/the-all-new-hyundai-venue-and-hyundai-venue-n-line-make-their-global-debut-0000001055.html','Global launch','All-new Venue technical specifications; sizes vary by wheel/grade',['195/65 R15','215/60 R16']),
('ISUZU_D_MAX','Isuzu','https://ik.imagekit.io/isuzu/spec-sheet/2026-06/MY26%20DOUBLE%20CAB%20SPEC%20BOOKLET_27052026.pdf#page=6','MY26 double cab brochure','D-MAX 3.0 double cab table; alternative sizes by variant',['265/60R18 AT','255/65R17','265/60R18']),
('ISUZU_N_SERIES','Isuzu',af+'#page=19','Africa','N Series QKR55 standard tyre options; axle-specific where stated',['7.00R15-8 front','7.50R15-12 rear','7.00R16-10 alternate']),
('ISUZU_NMR','Isuzu',af+'#page=19','Africa','NMR55 standard axle-specific tyre sizes',['7.00R15-8 front','7.50R15-12 rear']),
('ISUZU_NPR','Isuzu',af+'#page=19','Africa','NPR75 standard tyre row',['7.50R16-10']),
('ISUZU_NPS','Isuzu',af+'#page=19','Africa','NPS71 / NPS75 standard tyre row',['7.50R16-10L']),
('ISUZU_NQR','Isuzu',af+'#page=19','Africa','NQR71 / NQR75 standard tyre row',['7.50R16-14']),
('ISUZU_FVM','Isuzu',af+'#page=21','Africa','FVM34 standard tyre row',['10.00R20-14']),
('ISUZU_FVR','Isuzu Astra',giga,'Indonesia','2021 GIGA FVR 4x2 FVR34 range; front single and rear double',['10.00-20-16PR front single','10.00-20-16PR rear double']),
('ISUZU_GIGA','Isuzu Astra',giga,'Indonesia','2021 GIGA FVR 4x2 FVR34 range; front single and rear double',['10.00-20-16PR front single','10.00-20-16PR rear double']),
('KIA_CERATO_FORTE','Michelin Africa','https://africa.michelin.com/en/auto/manufacturers/kia/cerato/cerato','Africa supplier selector','Cerato paired front/rear row; grade/year unspecified',['185/65 R15 88H front','185/65 R15 88H rear']),
]
for i,p,u,m,l,s in rows:
 assert i in pending,i
 key='TYRE-'+i+'-050';sid=key.lower();b['sources'][sid]=dict(publisher=p,url=u,locator=l)
 b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=i,market=m,document_scope=l,source_ids=[sid],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(tyre_size_candidates=s,source_locator=l)))
 b['maintenance'].append(dict(model_id=i,profile_key=key,category='TYRE_SIZE_REFERENCE',source_id=sid,source_locator=l,market=m,frame_codes=[],engine=None,tyre_size_candidates_as_reported=s,service_condition='Only source-defined configuration',status='PENDING_REVIEW',production_eligible=False,notes='Confirm VIN, trim, axle, tyre placard and load/speed rating; no substitution or fitting approval.'))
(R/'master-evidence-2026-12-06-050.json').write_text(json.dumps(b,ensure_ascii=False,indent=2)+'\n')
print(len(rows))
