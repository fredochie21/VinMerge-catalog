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
('DONGFENG_RICH','Diamond Auto Group EV','https://dongfengev.com.ph/wp-content/uploads/2024/05/Dongfeng_Rich6.pdf#page=2','Philippines','Rich6 350 electric configuration radial tubeless','255/60R18'),
('FIAT_TORO','Fiat Brazil','https://servicos.fiat.com.br/content/dam/fiat/products/handbooks/226/2023/handbook-toro-2023_2023.pdf#page=343','Brazil','2023 Endurance 1.3 Turbo Flex road tyre','215/65 R16 102H'),
('FORCE_MOTORS_TRAVELLER','Force brochure archive','https://dd8ex9zg6kpg0.cloudfront.net/models/1000143/940cfcd6c66d43c8a3b975ea50f9d3b3.pdf#page=9','India','Traveller T1 FM 2.6 CR wheelbase 3700 tubeless','215/75 R15'),
('FORCE_MOTORS_TRAX','Force brochure (dealer mirror)','https://5.imimg.com/data5/TN/PC/WR/SELLER-23155962/force-traveller-trax-toofan-11-d-3050-wb.pdf#page=5','India','Trax Toofan 3050 wheelbase radial with tube','215/75 R15 LT'),
('FORD_BRONCO','Ford','https://www.fromtheroad.ford.com/content/dam/fordmediasite/us/en/library/2025/specs/2025-Ford-Bronco-Technical-Specifications.pdf#page=17','USA','2025 Bronco listed alternatives depending on configuration','255/70R16;255/75R17;255/70R18;265/70R17;285/70R17;315/70R17;37x12.50R17'),
('FORD_ESCAPE','Ford','https://www.fromtheroad.ford.com/content/dam/fordmediasite/us/en/library/2025/specs/2025_Ford_Escape_Technical_Specifications.pdf#page=5','USA','2025 Escape ST-Line and PHEV tyre reference','225/60R18'),
('FORD_EVEREST','Ford South Africa','https://www.ford.co.za/content/dam/Ford/za/nameplate/everest/brochure/specs-brochure/everest-brochure-sept-2025.pdf#page=12','South Africa','September 2025 optional all-terrain size on selected grades','255/65R18'),
('FORD_F_150','Ford','https://www.fromtheroad.ford.com/content/dam/fordmediasite/us/en/library/2024/specs/2024-Ford-F-150-Technical-Specs.pdf#page=7','USA','2024 F-150 standard all-season size, grade verification required','245/70R17'),
('FOTON_AUMARK','Japan Motors Ghana','https://mail.japanmotors.com/foton/media/brochures/2024/AUMARK_6-TON.pdf#page=2','Ghana distributor','Aumark S6 Cummins F3.8s3141 8500 kg GVW tubeless','7.50R16'),
('FUSO_FIGHTER','Velocity Truck Centres Fuso','https://www.velocitytruckcentres.com.au/storage/app/media/Fuso/Fighter/2B3910AE.pdf#page=3','Australia distributor','Fighter 1124 4x2 FK62F family all axles','245/70R19.5 136/134'),
('FUSO_ROSA','Fuso Australia','https://www.fuso.com.au/siteassets/media/documents/spec-sheets/rosa/ug-rosa-lwb-standard.pdf#page=3','Australia','Rosa BE741JRMBFAA and BE741JRMBFAB all axles','205/85R16LT 117/115L'),
('GAC_EMPOW','GAC Motor Chile','https://gacmotor.cl/wp-content/uploads/2025/02/Catalogo_GAC_EMPOW.pdf#page=15','Chile','Empow catalogue listed tyre size','225/45 R18'),
('GAC_GN6','GAC owner manual (Notice-facile mirror)','https://www.notice-facile.com/en/manual/1404008/gac%2Bgn6','Unspecified manual market','GN6 manual normal tyre alternatives, not spare','215/60R16;215/55R17'),
('GAC_GS3','GAC Motor Egypt','https://media.gacmotoreg.com/public/brochures/gac-gs3-emzoom-2025.pdf#page=16','Egypt','GS3 Emzoom 2025 conventional and optional size','225/55 R18;235/45 R19'),
('GAC_GS4','GAC owner manual (Scribd mirror)','https://www.scribd.com/document/928314642/GAC-GS4-Owners-Manual','Unspecified manual market','GS4 manual tyre alternatives, inspect original manual before approval','225/60R17;225/55R18'),
('GAC_GS5','GAC owner manual (Manualzz mirror)','https://www.manualzz.com/doc/o/2il5me/gac-gs5-manual-traction-control-system--tcs-','Unspecified manual market','GS5 manual normal tyre alternatives','225/65R17;235/55R18;235/50R19'),
('GAC_GS8','GAC Motor Chile','https://gacmotor.cl/wp-content/uploads/2025/02/FT_GAC_Motor_GS8_151025.pdf#page=3','Chile','GS8 October 2025 grade-dependent sizes','255/55 R19;255/50 R20'),
('GEELY_ATLAS','Geely brochure (Auto Catalog Archive mirror)','https://autocatalogarchive.com/wp-content/uploads/2024/03/Geely-Atlas-2024-KZ.pdf#page=5','Kazakhstan','2024 Atlas brochure grade-dependent sizes','235/55 R18;235/50 R19'),
('GEELY_COOLRAY','Geely Saudi Arabia','https://www.geelyksa.com/wp-content/uploads/2024/01/Coolray-FL-Brochure.pdf#page=10','Saudi Arabia','Coolray facelift specification','215/55 R18'),
('GEELY_GEOMETRY_C','Geely Israel','https://geely.co.il/wp-content/uploads/2025/01/Geometry-C-Workshop-Manual.pdf#page=501','Israel','Geometry C workshop manual Type I and II road tyres','225/50 R17;225/45 R18'),
('GEELY_OKAVANGO','Geely Philippines','https://geelyph.com/media/brochures/okavango-brochure-2025-03-25.pdf#page=2','Philippines','March 2025 Okavango road tyre','225/55 R18'),
('GWM_CANNON','GWM Australia','https://assets.gwmanz.com/f/256395/x/2e1c1dad6e/cannon_brochure_au.pdf#page=21','Australia','Cannon brochure grade-dependent HT and AT tyre options','265/60 R18 HT;265/65 R18 AT'),
('GWM_POER','GWM UAE','https://www.gwmuae.com/Static/pdf/Brochure_POER.pdf#page=2','UAE','Poer grade specification tyre row','265/60 R18'),
('GWM_WINGLE_5','GWM Côte d’Ivoire','https://greatwall-ci.com/wp-content/uploads/2025/03/FICHE-TECHNIQUE-WINGLE-5-DC.pdf#page=2','Côte d’Ivoire','Wingle 5 double cabin listed grade tyre','235/70R16'),
('GWM_WINGLE_7','GWM brochure (Planeta Motors mirror)','https://planetamotors.com.pe/wp-content/uploads/2023/12/Catalogo-Great-Wall-Wingle-7.pdf#page=1','Peru','Wingle 7 Diesel Luxury 4x2 and 4x4','235/70R16'),
('HAVAL_DARGO','GWM UAE','https://www.gwmuae.com/Static/pdf/Dargo.pdf#page=2','UAE','2024 all-new Dargo tyre size','235/60 R19'),
('HAVAL_H2','Giti Africa','https://africa.giti.com/storage/pdf/Giti-Product-Catalog-2023-2024.pdf#page=23','Africa supplier','2023-2024 OEM partner catalogue H2 GitiComfort SUV520; grade and year unspecified','235/55R18 100V'),
('HAVAL_H6','Haval brochure','https://storage.googleapis.com/havalimages/images/Web%20Banners/H6%20Facelift%20Brochure%202025_compressed_compressed.pdf#page=15','Brochure market unspecified','2025 facelift H6 1.5, 2.0 and HEV listed road tyre','225/55 R19'),
('HAVAL_H9','GWM UAE','https://gwmuae.com/Static/pdf/H9.pdf#page=2','UAE','2026 all-new H9 specification','265/55 R19'),

]
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-056',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Priority-two model-specific tyre references',production_eligible=False,notes=['Sizes are reference evidence only, not installation authorizations. Test-configuration tyres are not service recommendations. Supplier and mirror sources explicitly identified. Confirm exact build, placard, wheel, axle, load and speed index.'],sources={},profiles=[],fitments=[],images=[],maintenance=[])
for i,p,u,m,l,ss in rows:
 assert i in pending,i
 s=ss.split(';');key='TYRE-'+i+'-056';sid=key.lower();b['sources'][sid]=dict(publisher=p,url=u,locator=l)
 b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=i,market=m,document_scope=l,source_ids=[sid],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(tyre_size_candidates=s,source_locator=l)))
 b['maintenance'].append(dict(model_id=i,profile_key=key,category='TYRE_SIZE_REFERENCE',source_id=sid,source_locator=l,market=m,frame_codes=[],engine=None,tyre_size_candidates_as_reported=s,service_condition='Only source-defined configuration',status='PENDING_REVIEW',production_eligible=False,notes='Verify actual placard, OEM manual and VIN before use; no tyre substitution approval or pressure inferred.'))
(R/'master-evidence-2026-12-06-056.json').write_text(json.dumps(b,ensure_ascii=False,indent=2)+'\n')
print(len(rows))
