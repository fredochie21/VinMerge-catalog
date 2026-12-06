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
('BAIC_BJ40','BAIC Chile','https://www.baic.cl/wp-content/uploads/2025/12/Ficha-BJ40.pdf#page=1','Chile','BJ40 specification AT tyre','265/65 R17'),
('CHRYSLER_300','Chrysler Canada','https://s3.amazonaws.com/chryslermedia.iconicweb.com/mediasite/specs/CANADA_2021_CH_300_FA1sjda91cd9o2l4id9uffpsmorr.pdf#page=3','Canada','2021 300 grade-specific tyre alternatives','P215/65R17;P225/60R18;235/55R19;245/45R20'),
('CHRYSLER_PACIFICA','Chrysler','https://www.chrysler.com/content/dam/fca-brands/na/chrysler/en_us/global/pdf/brochure/eBrochure%20-%20Chrysler%20Pacifica%20%2819MY%29.9%20meg.pdf#page=27','USA','2019 Pacifica brochure all-season alternatives','235/65R17;235/60R18'),
('CHRYSLER_TOWN_COUNTRY','Chrysler','https://s3.amazonaws.com/chryslermedia.iconicweb.com/mediasite/specs/2004TownCountrySpecs.pdf#page=16','USA','2004 Town and Country black sidewall all-season tyre','215/70R15'),
('CITROEN_C5_AIRCROSS','Citroen India','https://ds-prod.citroen.in/static-assets/ds-static/s3fs-public/2025-01/NEW_C5_AIRCROSS_E%20Brochure.pdf#page=26','India','DW10 FC 8AT configuration','235/55R18'),
('CITROEN_JUMPER_RELAY','Michelin Africa','https://africa.michelin.com/en/auto/manufacturers/citroen/jumper/jumper-v.u','Africa supplier','Jumper V.U. paired size; year and grade unspecified','215/75 R16 116/114R front;215/75 R16 116/114R rear'),
('CITROEN_JUMPY_DISPATCH','Michelin UK','https://www.michelin.co.uk/auto/manufacturers/citroen/jumpy/jumpy','UK supplier','Jumpy paired size; year and grade unspecified','215/60 R17 104/102H front;215/60 R17 104/102H rear'),
('DAF_XG','DAF Australia','https://www.daf.com.au/wp-content/uploads/2025/01/DAF-XG_Specifications-Sheet_2024-1.pdf#page=2','Australia','2024 XG specification axle-specific sizes','315/70R22.5 front;11R22.5 driven axle'),
('DFSK_EC35','DFSK dealer brochure','https://www.motornationcuernavaca.com.mx/static/agency-go-virtual/DFSK/2025/EC35/FichaTecnica_EC35_240124_v3.pdf#page=2','Mexico','EC35 specification sheet road tyre','185R14LT 8PR'),
('DFSK_GLORY_500','DFSK Côte d’Ivoire','https://dfsk.ci/wp-content/uploads/2023/11/DFSK_Catalogue-Glory-500.pdf#page=6','Côte d’Ivoire','Glory 500 catalogue tyre row','205/65R16'),
('DFSK_GLORY_560','DFSK Peru','https://www.dfsk.com.pe/dfsk/site/docs/20220912/20220912082137/ft_glory_560_actualizada__web.pdf#page=2','Peru','Glory 560 specification','215/60R17'),
('DODGE_CHALLENGER','Dodge','https://s3.amazonaws.com/chryslermedia.iconicweb.com/mediasite/specs/2022_DG_Challenger_ChallengerSRT_SP.pdf#page=13','USA','2022 Challenger all-season performance tyre option','235/55R18'),
('DODGE_DURANGO','Stellantis','https://stellantis-wn2025-assetlib.s3.amazonaws.com/resources/2025_DG_Durango_DurangoSRT_SP.pdf#page=9','USA','2025 Durango grade-specific alternatives','P265/60R18;P265/50R20'),
('DODGE_GRAND_CARAVAN','Dodge','https://s3.amazonaws.com/chryslermedia.iconicweb.com/mediasite/specs/2014_DG_Grand_Caravan_SP.pdf#page=5','USA','2014 Grand Caravan specification','225/65R17'),
('DONGFENG_CAPTAIN','Dongfeng Malaysia','https://dongfeng.my/wp-content/uploads/2024/11/5.-DFAC-CAPTAIN_Final-1-1.pdf#page=2','Malaysia','Captain specification alternatives; grade mapping pending','7.00R16-14PR;215/75R17.5'),
('DONGFENG_KL','SMT Africa','https://www.smt.network/africa/content/uploads/2023/05/Dongfeng_KL_6x4_420hp-EN-WEB.pdf#page=2','Africa distributor','KL 6x4 420hp tubeless','13R22.5'),
('DONGFENG_KR','SMT Africa','https://www.smt.network/africa/content/uploads/2024/12/Dongfeng_KR_4x2_270hp-EN-WEB.pdf#page=2','Africa distributor','KR 4x2 270hp tubeless','295/80R22.5'),
('DONGFENG_KX','Dongfeng Mexico','https://dongfengcamiones.com.mx/wp-content/uploads/2025/07/FICHA-TECNICA-KX-Final_compressed-1.pdf#page=5','Mexico','KX specification sheet','295/80R22.5'),
('EXEED_LX','EXEED Kazakhstan','https://exeed.kz/userdata/rubrics/rubrics_43/file_ru.pdf?1754310878=#page=1','Kazakhstan','LX Luxury 1.5/1.6 and Premium AWD alternatives','225/60R18;225/55R19'),
('EXEED_TXL','EXEED Kazakhstan','https://exeed.kz/userdata/rubrics/rubrics_9/file_ru.pdf?1723806252=#page=1','Kazakhstan','TXL Luxury 1.6/Premium 2.0 and Flagship 2.0 alternatives','235/50R19;245/45R20'),
('EXEED_VX','EXEED Kazakhstan','https://exeed.kz/userdata/rubrics/rubrics_40/file_ru.pdf?1753190164=#page=1','Kazakhstan','VX specification table tyre option','245/50R20'),
('FAW_BESTURN','Michelin Africa','https://africa.michelin.com/en/auto/manufacturers/faw/besturn/besturn-b50','Africa supplier','Besturn B50 paired tyre, year and grade unspecified','195/65R15 91T front;195/65R15 91T rear'),
('FAW_JH6','FAW South Africa','https://www.faw.co.za/wp-content/uploads/2025/09/FAW-ModelSS-JH6-33.420-FT-Sept2025.pdf#page=2','South Africa','JH6 33.420 FT September 2025','315/80R22.5-20PR'),
('FAW_TIGER','Transafrica Motors Kenya','https://transafricamotors.com/wp-content/uploads/2022/03/FAW-CATALOGUE-1.pdf#page=3','Kenya distributor','CA1073 Tiger V 4x2 CA498E3-12','7.00R16-12PR'),
('FIAT_UNO','Michelin Africa','https://africa.michelin.com/en/auto/manufacturers/fiat/uno/uno-turbo-i.e','Africa supplier','Uno Turbo i.e. paired size; exact build unknown','155/70R13 75Q front;155/70R13 75Q rear'),
('FORCE_MOTORS_GURKHA','Force Motors brochure (CarWale mirror)','https://stc.aeplcdn.com/f/brochure/50/1905/izjh8ni.pdf#page=4','India','Gurkha brochure tyre specification','LT255/65R18'),

]
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-055',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Priority-two model-specific tyre references',production_eligible=False,notes=['Sizes are reference evidence only, not installation authorizations. Test-configuration tyres are not service recommendations. Supplier and mirror sources explicitly identified. Confirm exact build, placard, wheel, axle, load and speed index.'],sources={},profiles=[],fitments=[],images=[],maintenance=[])
for i,p,u,m,l,ss in rows:
 assert i in pending,i
 s=ss.split(';');key='TYRE-'+i+'-055';sid=key.lower();b['sources'][sid]=dict(publisher=p,url=u,locator=l)
 b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=i,market=m,document_scope=l,source_ids=[sid],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(tyre_size_candidates=s,source_locator=l)))
 b['maintenance'].append(dict(model_id=i,profile_key=key,category='TYRE_SIZE_REFERENCE',source_id=sid,source_locator=l,market=m,frame_codes=[],engine=None,tyre_size_candidates_as_reported=s,service_condition='Only source-defined configuration',status='PENDING_REVIEW',production_eligible=False,notes='Verify actual placard, OEM manual and VIN before use; no tyre substitution approval or pressure inferred.'))
(R/'master-evidence-2026-12-06-055.json').write_text(json.dumps(b,ensure_ascii=False,indent=2)+'\n')
print(len(rows))
