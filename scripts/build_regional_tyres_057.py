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
('HINO_300_DUTRO','Toyota Zambia Hino','https://www.toyotazambia.co.zm/hino/assets/img/pdf/hino300.pdf#page=6','Zambia','Hino 300 614 SWB/LWB tyre with load rating','205/75R16C 113/111'),
('HINO_500_RANGER','Hino brochure (Infotruk mirror)','https://www.infotruk.id/wp-content/uploads/2024/11/NEW-CATALOG-HINO-RANGER-500-EURO-IV-1.pdf#page=6','Indonesia','500 Ranger Euro IV specification alternatives, axle/grade verification required','10.00-20-16PR;11.00-20-16PR;10.00-R20-16PR;11.00-R22.5 148/145;11.00-R20-18PR'),
('HINO_AK','Hino brochure (Infotruk mirror)','https://www.infotruk.id/wp-content/uploads/2024/11/NEW-CATALOG-HINO-BUS-EURO-IV-1.pdf#page=6','Indonesia','AK 240 Euro IV bus radial tubeless','11R22.5 148/145'),
('HINO_RK','Hino brochure (Infotruk mirror)','https://www.infotruk.id/wp-content/uploads/2024/11/NEW-CATALOG-HINO-BUS-EURO-IV-1.pdf#page=6','Indonesia','RK 280 Euro IV bus radial tubeless','11R22.5 148/145'),
('HINO_BUS','Hino brochure (Infotruk mirror)','https://www.infotruk.id/wp-content/uploads/2024/11/NEW-CATALOG-HINO-BUS-EURO-IV-1.pdf#page=6','Indonesia','Hino GB 150 AT and GB 150 L AT Euro IV bus radial tubeless; only this submodel','215/75R17.5'),
('HONGQI_E_HS9','Hongqi','https://www.hongqi-auto.com/pages/cartype/cartype_E-hs9_new.html','Global export','E-HS9 specification alternatives by grade','265/45 R21;275/40 R22'),
('HONGQI_H5','Hongqi UAE','https://www.hongqi-ae.com/assets/h5/h5.pdf?var=1#page=1','UAE','H5 UAE grade specification','225/45 R19'),
('HONGQI_H9','Hongqi','https://www.hongqi-auto.com/pages/cartype/cartype_h9_new.html','Global export','H9 listed alternatives by grade','245/45 R19;245/40 R20;235/50 R18'),
('HONGQI_HS5','Hongqi','https://www.hongqi-auto.com/pages/cartype/cartype_hs5.html','Global export','HS5 listed alternatives by grade','235/60 R18;255/45 R20'),
('INFINITI_QX60','Infiniti USA','https://www.infinitiusa.com/content/dam/Infiniti/US/vehicle-brochures/2026/2026-infiniti-qx60-brochure-en.pdf#page=89','USA','2026 QX60 brochure listed 20-inch all-season tyre','255/50R20'),
('INFINITI_QX80','Infiniti Canada','https://www.infiniti.ca/content/dam/Infiniti/Canada/manuals-and-guides/qx80/2025/2025-Infiniti-QX80-OM.pdf#page=586','Canada','2025 QX80 manual listed road tyre size options','275/60R20 115H;275/50R22 111H'),
('JAC_T8','JAC Peru','https://www.jac.pe/media/jb0pae0q/fichatecnicat8_a4_web.pdf?id_model=T8#page=2','Peru','T8 specification table','265/60R18'),
('JAC_X200','JAC Costa Rica','https://www.jac.cr/jac/site/docs/20240816/20240816143406/ficha_tecnica_x200.pdf#page=2','Costa Rica','X200 specification tyre row','195/70R15C'),
('JEEP_GRAND_CHEROKEE','Mopar','https://vehicleinfo.mopar.com/assets/publications/en-us/Jeep/2025/Grand_Cherokee/103351_45_WL_OM_EN_USC_DIGITAL_E3_V1.pdf#page=411','USA','2025 Grand Cherokee listed WL74-only size in wheel/tyre documentation','P245/70R17'),
('JETOUR_DASHING','Jetour Malaysia','https://dashing.jetour.com.my/wp-content/uploads/2025/04/JETOUR0005-Jetour-Dashing-2025-A4-Brochure.pdf#page=3','Malaysia','2025 Dashing grade-dependent options','235/60 R18;235/55 R19'),
('JETOUR_TRAVELLER','Borderless International Trade','https://www.borderlesscar.com/wp-content/uploads/2023/10/Jetour-Traveller.pdf#page=1','China exporter','Traveller front and rear sizes differ by grade; exporter reference only','235/65 R18;255/60 R19'),
('JETOUR_X70_PLUS','Jetour Uganda','https://jetouruganda.com/wp-content/uploads/2025/08/x70plus.pdf#page=7','Uganda','X70 Plus 19-inch tyre callout','235/55R19'),
('JETOUR_X90','Jetour brochure (Auto Catalog Archive mirror)','https://autocatalogarchive.com/wp-content/uploads/2021/09/Jetour-X90-2021-CN.pdf#page=2','China','2021 X90 configuration list grade-specific sizes','215/60 R17;235/60 R18;255/45 R20'),
('JETOUR_X90_PLUS','Jetour','https://jetourglobal.com/x90Plus/specification/','Global export','X90 Plus listed tyre size','255/45 R20'),
('JMC_CARRYING','JMC Durban Central','https://www.jmcdurbancentral.co.za/brochures/2025-JMC-Carrying-Plus-Brochure-Nov-2025.pdf#page=4','South Africa','Carrying Plus diesel 3360 RHD','7.00R16 12PR'),
('JMC_VIGUS','JMC Mauritius','https://jmc.mu/wp-content/uploads/2026/07/V-rhd-pf.pdf#page=2','Mauritius','Vigus JP560 RHD grade-dependent wheel and tyre options','245/70 R16 HT;235/65 R17 HT;265/65 R17 HT;265/65 R17 AT;265/60 R18 AT'),
('LEAPMOTOR_C11','Borderless International Trade','https://www.borderlesscar.com/wp-content/uploads/2024/07/Leapmotor-C11.pdf#page=1','China exporter','C11 front axle sizes listed depending on configuration; exporter reference','235/60 R18;255/45 R20'),
('LINCOLN_AVIATOR','Goodyear','https://www.goodyear.com/en-us/vehicles/vehicles/Lincoln/Aviator/2026','USA supplier','2026 Aviator size selector grade-dependent sizes','275/40R22;275/45R21;255/55R20'),
('LINCOLN_MKX','Michelin USA','https://www.michelinman.com/auto/manufacturers/lincoln/mkx','USA supplier','MKX paired size, year and grade unspecified','P245/60R18 104T front;P245/60R18 104T rear'),
('LINCOLN_MKZ','Michelin USA','https://www.michelinman.com/auto/manufacturers/lincoln/mkz','USA supplier','MKZ paired size, year and grade unspecified','P225/50R17 93V front;P225/50R17 93V rear'),
('LINCOLN_NAVIGATOR','Lincoln','https://www.fromtheroad.ford.com/content/dam/fordmediasite/us/en/library/2026/specs/2026_Lincoln_Navigator_Specs.pdf#page=5','USA','2026 Premiere Reserve and Black Label 22-inch all-season','275/50R22'),
('MAHINDRA_GENIO','Mahindra Australia','https://mahindraag.com.au/wp-content/uploads/sites/2/2016/01/Mahindra-2018-GENIO-Brochure-1.pdf#page=6','Australia','2018 Genio brochure tyre callout','215/70 R15'),
('MAHINDRA_JEETO','Mahindra brochure (CarDekho mirror)','https://cvimg1.cardekho.com/brochures/in/Mahindra/Jeeto/Jeeto.pdf#page=6','India','Jeeto technical specifications','145/80 R12LT 8PR'),
('MAHINDRA_PIK_UP','Mahindra brochure (East Rand dealer)','https://mahindraeastrand.co.za/wp-content/uploads/2024/07/17557-Mahindra-Commercial-Brochure-Update-Oct-2023.pdf#page=5','South Africa','October 2023 Pik Up SC 4x2 S4 and SC 4x4 S4 Gameviewer','245/75 R16'),

]
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-057',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Priority-two model-specific tyre references',production_eligible=False,notes=['Sizes are reference evidence only, not installation authorizations. Test-configuration tyres are not service recommendations. Supplier and mirror sources explicitly identified. Confirm exact build, placard, wheel, axle, load and speed index.'],sources={},profiles=[],fitments=[],images=[],maintenance=[])
for i,p,u,m,l,ss in rows:
 assert i in pending,i
 s=ss.split(';');key='TYRE-'+i+'-057';sid=key.lower();b['sources'][sid]=dict(publisher=p,url=u,locator=l)
 b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=i,market=m,document_scope=l,source_ids=[sid],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(tyre_size_candidates=s,source_locator=l)))
 b['maintenance'].append(dict(model_id=i,profile_key=key,category='TYRE_SIZE_REFERENCE',source_id=sid,source_locator=l,market=m,frame_codes=[],engine=None,tyre_size_candidates_as_reported=s,service_condition='Only source-defined configuration',status='PENDING_REVIEW',production_eligible=False,notes='Verify actual placard, OEM manual and VIN before use; no tyre substitution approval or pressure inferred.'))
(R/'master-evidence-2026-12-06-057.json').write_text(json.dumps(b,ensure_ascii=False,indent=2)+'\n')
print(len(rows))
