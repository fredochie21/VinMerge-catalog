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
('MARUTI_SUZUKI_BALENO','Maruti Suzuki brochure (Gaadi mirror)','https://img.gaadicdn.com/brochures/files/Maruti-Baleno/Baleno-Brochure.pdf#page=1','India','Baleno steel and alloy options','185/65 R15;195/55 R16'),
('MARUTI_SUZUKI_CIAZ','Maruti Suzuki manual (Scribd mirror)','https://www.scribd.com/document/1009733137/Ciaz-Car-Manual-1','India','Ciaz manual paired front/rear alternatives','185/65R15 88S;195/55R16 87H'),
('MARUTI_SUZUKI_JIMNY','Maruti Suzuki Nexa','https://www.nexaexperience.com/content/dam/msil/nexa/in/en/assets/cars/jimny/documents/NEXA-Jimny-Brochure.pdf#page=10','India','June 2024 Jimny steel and alloy tyre spec','195/80 R15'),
('MARUTI_SUZUKI_SWIFT','Maruti Suzuki','https://marutistoragenew.blob.core.windows.net/msilintiwebpdf/Swift_Owner%27s_Manual.pdf#page=245','India','Swift manual tyre alternatives','185/65 R15;165/80 R14'),
('MARUTI_SUZUKI_VITARA_BREZZA','Maruti Suzuki','https://marutistoragenew.blob.core.windows.net/msilintiwebpdf/Brezza_Static_Brochure_new.pdf','India','Brezza newer named generation; not every Vitara Brezza','215/60 R16'),
('MAXUS_D60','SAIC Maxus','https://en.saicmaxus.com/uploads/month_202411/files/81ddb2cde4ef7bc9a59868a3b8e40296.pdf#page=2','Export','D60 overseas specification tyre row','235/55R18'),
('MAXUS_D90','Maxus Saudi Arabia','https://maxus.sa/wp-content/uploads/2024/05/MAXSU-D90-BROCHURE-ENGLISH.pdf#page=17','Saudi Arabia','D90 brochure grade-dependent options','255/60R18;255/55R19;265/45R21'),
('MAXUS_V80','Michelin Ireland','https://www.michelin.ie/auto/manufacturers/maxus/v-80/v-80','Ireland supplier','V80 paired size year and grade unspecified','215/75 R16 113/111R front;215/75 R16 113/111R rear'),
('MG_MG5','MG brochure media gallery','https://nd-mediagallery2-public-production.s3.amazonaws.com/79f54d64f426ad7cbf2cdc15abb24aec/mg_5_brochure_en_v03_lowres_1_.pdf#page=12','Export market unspecified','MG5 petrol sedan brochure; not MG5 electric estate','195/65R15;205/55 R16'),
('MG_MG6','Michelin Africa','https://africa.michelin.com/en/auto/manufacturers/mg/mg6/mg6','Africa supplier','MG6 paired size year and grade unspecified','205/55 R16 91V front;205/55 R16 91V rear'),
('MG_RX5','MG brochure media gallery','https://nd-mediagallery2-public-production.s3.amazonaws.com/7858651c1a9ef34797d7bcbc1bec97c7/mg_rx5_brochure.pdf#page=2','Export market unspecified','RX5 feature ladder listed sizes','215/60R17;235/50R18'),
('MG_RX8','MG manual (Manualzz mirror)','https://manualzz.com/doc/78727924/mg-rx8-manual','Manual market unspecified','RX8 manual tyre options','255/60 R18;255/50 R20'),
('MINI_CONVERTIBLE','MINI Italy','https://www.mini.it/content/dam/MINI/common/Footer/tyrelabel/F57_Tyrelist.pdf.asset.1619182210877.pdf#page=1','EU','F57 all-round 15 inch tyre list; grade fitment not confirmed','175/65 R15 88H XL'),
('MINI_HATCH','MINI France','https://www.mini.fr/content/dam/MINI/common/Footer/tyrelabel/F56_Tyrelist.pdf.asset.1619182211509.pdf#page=1','EU','F56 all-round 15 inch tyre list; grade fitment not confirmed','175/65 R15 88H XL'),
('MINI_ROADSTER','Michelin UK','https://www.michelin.co.uk/auto/manufacturers/mini/mini-roadster/mini-cooper-sd-roadster','UK supplier','Cooper SD Roadster paired size year unspecified','195/55 R16 87V front;195/55 R16 87V rear'),
('NETA_AYA','Neta brochure (SGCarMart mirror)','https://i.i-sgcm.com/new_cars/cars/21958/brochures/brochure_20241223111700.pdf#page=2','Singapore','AYA configuration tyre row','185/55 R16'),
('NETA_V','BEV Kenya','https://www.bev.co.ke/specifications/neta-hatchback','Kenya distributor','Neta V specifications tyre row','185/55 R16'),
('NETA_X','AI Car Global','https://aicarglobal.com/product/neta-x/','China exporter','Neta X front tyre sizes by grade, exporter only','225/65 R17;225/60 R18'),
('OMODA_C5','Hayleys Mobility','https://www.hayleysmobility.com/wp-content/uploads/2026/05/Omoda-C5-Spec_compressed.pdf#page=2','Sri Lanka distributor','Omoda C5 specification tyre row','215/55 R18'),
('OMODA_E5','Chery Australia','https://cherymotor.com.au/sites/default/files/2024-08/Omoda-E5_SpecSheet.pdf#page=4','Australia','MY2024 Omoda E5 specification tyre size','215/55 R18'),
('PEUGEOT_301','Peugeot technical table (Forum Peugeot mirror)','https://www.forum-peugeot.com/wp-content/uploads/2017/01/301_1611_CaracTechLight_FR.pdf#page=1','France','301 specified grade alternatives with footnoted conditions','185/65 R15T;195/55 R16T'),
('PEUGEOT_LANDTREK','Peugeot South Africa','https://www.peugeot.co.za/content/dam/peugeot/south_africa/specsheets/jan2025/LANDTREK-SPEC-SHEET-JAN-2025.pdf#page=2','South Africa','January 2025 Landtrek grade-dependent sizes','245/70 R16;265/65 R17;265/60 R18'),
('PROTON_IRIZ','Proton','https://www.proton.com/assets/pdf/Iriz%20MC2/IRIZ_Owners_Manual_Jan2024_compressed.pdf#page=183','Malaysia','January 2024 Iriz manual tyre alternatives','185/55 R15;185/55 R16'),
('PROTON_PERSONA','Proton','https://cms-assets.proton.com/proton-cms-blob/media/stijfnhw/persona_owners_manual_jan2024_compressed.pdf#page=177','Malaysia','January 2024 Persona manual tyre alternatives','185/55 R15;185/55 R16'),
('PROTON_SAGA','Proton','https://cms-assets.proton.com/proton-cms-blob/media/pilpye32/all-new-saga-owners-manual.pdf#page=153','Malaysia','All-new Saga manual grade-dependent alternatives','175/65 R14;185/55 R15'),
('PROTON_X50','Proton','https://cms-assets.proton.com/proton-cms-blob/media/hutj401r/all-new-proton-x50-owners-manual.pdf#page=188','Malaysia','All-new X50 manual road size alternatives','215/60 R17;215/55 R18'),
('PROTON_X70','Proton brochure (dealer CDN mirror)','https://cdn1.npcdn.net/userfiles/24609/attachment/4465815/20240817_9f4252bf840f3addfc40d01d1e63e8a1/Proton_X70_Brochure.pdf#page=1','Malaysia','X70 brochure grade-specific tyre options','225/65 R17;225/60 R18;225/55 R19'),
('RENAULT_DUSTER','Renault South Africa','https://cms.renault.co.za/sites/default/files/2024-06/DusterMY23Brochure0823Web.pdf#page=12','South Africa','MY2023 Duster grade-dependent tyre options','215/65 R16;215/60 R17'),
('RENAULT_KWID','Renault brochure (Edenvale dealer mirror)','https://renaultedenvale.co.za/wp-content/uploads/2024/02/KwidMY25-Brochure_2026.pdf#page=14','South Africa','MY25 Kwid front/rear listed size','165/70 R14 front;165/70 R14 rear'),
('RENAULT_SYMBOL','Renault Iraq','https://renault.iq/en/CountriesData/Iraq_EN/images/cars/SymbolPH2/Brochures/Renault_Symbol_Brochure_IRAQ_ENG.pdf#page=7','Iraq','Symbol phase 2 standard front/rear size','185/65 R15'),

]
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-058',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Priority-two model-specific tyre references',production_eligible=False,notes=['Sizes are reference evidence only, not installation authorizations. Test-configuration tyres are not service recommendations. Supplier and mirror sources explicitly identified. Confirm exact build, placard, wheel, axle, load and speed index.'],sources={},profiles=[],fitments=[],images=[],maintenance=[])
for i,p,u,m,l,ss in rows:
 assert i in pending,i
 s=ss.split(';');key='TYRE-'+i+'-058';sid=key.lower();b['sources'][sid]=dict(publisher=p,url=u,locator=l)
 b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=i,market=m,document_scope=l,source_ids=[sid],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(tyre_size_candidates=s,source_locator=l)))
 b['maintenance'].append(dict(model_id=i,profile_key=key,category='TYRE_SIZE_REFERENCE',source_id=sid,source_locator=l,market=m,frame_codes=[],engine=None,tyre_size_candidates_as_reported=s,service_condition='Only source-defined configuration',status='PENDING_REVIEW',production_eligible=False,notes='Verify actual placard, OEM manual and VIN before use; no tyre substitution approval or pressure inferred.'))
(R/'master-evidence-2026-12-06-058.json').write_text(json.dumps(b,ensure_ascii=False,indent=2)+'\n')
print(len(rows))
