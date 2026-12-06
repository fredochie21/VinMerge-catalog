#!/usr/bin/env python3
"""Priority-one scoped tyre references from source-specific specification tables."""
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
('BMW_I4','Goodyear','https://www.goodyear.com/content/dam/ggp/goodyear/consumer/na/en-US/pages/vehicles/vehicles/BMW/i4/2025','USA supplier','2025 i4 M50 staggered 19-inch option','245/40R19 front;255/40R19 rear'),
('DAIHATSU_DELTA','Daihatsu brochure (archive mirror)','https://s6dc2dc82dd3d959c.jimcontent.com/download/version/1555930242/module/8251686215/name/Daihatsu%20Delta.pdf#page=7','Export brochure','Delta V57R-HS / V57L-HS tyre table','7.00R15-12PR front;7.00R15-12PR rear'),
('HYUNDAI_MIGHTY','Hyundai','https://www.hyundai.com/ccontents/carmng/CP00000003/mighty-2026-05-catalog.pdf#page=29','Korea','2026 May Mighty 7.5t short wheelbase standard cab, F engine','205/75R17.5-12PR front;205/75R17.5-12PR rear'),
('ISUZU_ELF','Isuzu Japan',elf,'Japan','ELF JH25 fuel economy calculation configuration NJR/NLR/NNR 4JZ1-TCS 110kW ISIM MYR9S eco-stop; rear tyre only','205/70R16 rear'),
('ISUZU_N_SERIES_ELF','Isuzu Japan',elf,'Japan','ELF NJR/NLR/NNR 4JZ1-TCS 110kW ISIM MYR9S eco-stop; JH25 calculation configuration; rear only','205/70R16 rear'),
('ISUZU_F_SERIES','TMD Kenya','https://www.tmd.co.ke/vehicles/f-series/frr90n','Kenya dealer transcription','F-series FRR90N cab chassis, tyre size table attributed to Isuzu documentation','10R/17.5 tubeless'),
('ISUZU_FORWARD','Isuzu Japan',forward,'Japan','Forward high-roof 8t FRR 4HK1-TCS 154kW MZW6P; calculation configuration','225/80R17.5'),
('ISUZU_FRR','Isuzu Japan',forward,'Japan','Forward high-roof FRR 8t 4HK1-TCS 154kW MZW6P; calculation configuration','225/80R17.5'),
('ISUZU_FTR','Isuzu Commercial Truck USA',ftr,'USA','FTR 2024 class 6 GVWR 25950lb; alternatives as published','11R22.5 (14-pr);255/70R22.5 (16-pr) Low Pro'),
('ISUZU_KB','Isuzu brochure (NTT dealer mirror)','https://cdn.nttgroup.co.za/images/sites/5/Isuzu-kb-2016-range-brochure-min-1-min.pdf#page=23','South Africa','KB 250 HO Hi-Rider 4x2, LE 4x2 and LE 4x4','245/70R16'),
('ISUZU_RODEO','Goodyear','https://www.goodyear.com/en-us/vehicles/vehicles/Isuzu/Rodeo/2004','USA supplier','2004 Rodeo S manual 2WD with Performance Equipment Package','245/70R16'),
('ISUZU_TROOPER','Goodyear','https://www.goodyear.com/en_US/vehicles/Isuzu/Trooper/2002/S/49638','USA supplier','2002 Trooper S','245/70R16'),
('KIA_BONGO','Kia','https://www.kia.com/kr/vehicles/bongo3-dump/specification/bongo3-dump','Korea','Bongo III standard dump 1t King Cab L4KC LPG turbo','195R15-8PR(S) front;195R15-8PR(s) rear'),
('KIA_K2500_K2700','Kia',kia,'Mauritius','2022 manual 2.5 VGT high deck front/rear','195R15-8PR front;195R15-8PR rear'),
('KIA_K2700_BONGO','Kia',kia,'Mauritius','2022 K2700 manual 2.7 diesel high deck front/rear','195R14-8PR front;195R14-8PR rear'),
('KIA_OPTIMA_K5','Kia Media','https://www.kiamedia.com/us/en/models/k5/2026/specifications','USA','2026 K5 wheels/tyres table; grade alternatives as listed','P205/65R16 95H;P235/45R18 94V;P245/40R19 94W'),
('KIA_SONET','Kia India','https://www.kia.com/content/dam/kia2/in/en/content/manuals/topics/chapter9_7.html','India','Sonet manual full-size tyre options; load/speed symbols retained','195/65R15 91H;215/60R16 95H'),
('LAND_ROVER_DISCOVERY_SPORT','Goodyear','https://www.goodyear.com/en-us/vehicles/land-Rover/Discovery-Sport/2024','USA supplier','2024 Discovery Sport Dynamic SE 18-inch option','235/60R18'),
('LEXUS_GX','Lexus Canada','https://www.lexus.ca/content/lexus/en/vehicles/gx/specifications.generate.summaries.series-GX.year-2025.province-ON.powertrain-gas.pdf#page=3','Canada Ontario','2025 GX gas Overtrail','265/70R18'),
('LEXUS_LC','Goodyear','https://www.goodyear.com/en-us/vehicles/vehicles/Lexus/LC500/2025','USA supplier','2025 LC500 staggered 21-inch option','245/40R21 front;275/35R21 rear'),
('LEXUS_LM','Lexus Malaysia','https://www.lexus.com.my/en/models/lm/lm-350h-7-seater.html','Malaysia','LM 350h 7-seater','225/55R19'),
('LEXUS_LS','Lexus manual (dealer mirror)','https://cdn.dealereprocess.org/cdn/servicemanuals/lexus/2024-ls500.pdf#page=496','USA','2024 LS500 19-inch manual reference','245/50RF19 101V'),
('LEXUS_LX','Goodyear','https://www.goodyear.com/en-us/vehicles/Lexus/LX600/2024','USA supplier','2024 LX600 Premium without appearance package','265/55R20'),
('MITSUBISHI_FIGHTER','Fuso Australia','https://www.fuso.com.au/contentassets/68e4f9eeba904482920fc668bcc94b46/fighter_1224_manual_steel_suspension_e6.pdf#page=3','Australia','Fighter 1224 manual steel suspension Euro 6 tyre size all','265/70R19.5 140/138M'),
('MITSUBISHI_ROSA','Fuso Australia','https://www.fuso.com.au/siteassets/media/documents/spec-sheets/rosa/ug-rosa-lwb-standard.pdf#page=3','Australia','UG Rosa long wheelbase standard tyre size all','205/85R16LT 117/115L'),
('NISSAN_CIVILIAN','Nissan Ghana','https://nissanghana-apl.com/media/5sbfr0qn/civilian_brochure_rlhd_eng.pdf#page=10','Ghana export R/LHD','Civilian specifications tyres row','7.50R16'),
('NISSAN_HARDBODY','Nissan brochure (Rustenburg dealer mirror)','https://www.rustenburgnissan.co.za/images/Manufacturer/Vehicles/Vehicle_Brochures/NP300_HARDBODY.pdf#page=10','South Africa','NP300 Hardbody technical table grade-dependent tyre options','195 R14;195 R15;215 R15;245/70 R16;215/70 R15'),
('NISSAN_MAGNITE','Nissan South Africa','https://www.nissan.co.za/vehicles/new/magnite/specifications.html','South Africa','Magnite 1.0 Visia MT 2WD','195/60R16'),
('NISSAN_QASHQAI_DUALIS','Nissan Australia','https://www-asia.nissan-cdn.net/content/dam/Nissan/AU/Files/Brochures/Models/Specsheet/MY26_QASHQAI_Spec_Sheet..pdf#page=3','Australia','MY26 Qashqai wheels and tyres; grade-specific options, not spare','235/55 R18;235/50 R19;235/45 R20'),
('NISSAN_TERRA','Nissan Guinea','https://www.nissanguinea.com/media/cyqnb2h2/nissan-terra_brochure_lhd_non-navi_eng_buro_2025.pdf#page=12','Guinea LHD','2025 Terra tyre row; variant-specific options','255/65R17;255/60R18'),
('SUZUKI_APV','Suzuki Philippines','https://auto.suzuki.com.ph/cars/apv','Philippines','APV specification table variant options','185/80R14;195/65R15'),
('SUZUKI_CIAZ','Suzuki Uganda','https://www.suzuki.ug/media/gamme/modeles/files/FP_1497_CIAZ-UGANDA__en_BD-1.pdf#page=1','Uganda','Ciaz tyre dimension table','195/55R16'),
('SUZUKI_DZIRE_SWIFT_DZIRE','Maruti Suzuki','https://www.marutisuzuki.com/content/dam/msil/arena/in/en/assets/cars/dzire/brochures/Dzire_brochure_Vertical.pdf#page=5','India','Dzire 2026 brochure steel and alloy options','165/80 R14 steel;185/65 R15 alloy'),
('SUZUKI_ERTIGA','Suzuki Kenya','https://www.suzuki-kenya.com/en/range/suzuki-kenya/ertiga','Kenya','Ertiga tyre dimension','185/65R15'),
('SUZUKI_FRONX','Suzuki South Africa','https://content.suzukiauto.co.za/hubfs/Suzuki_Brochures_Latest/Fronx%20Brochure.pdf#page=10','South Africa','Fronx wheels and tyres row, painted/polished alloy options','195/60 R16'),
('SUZUKI_GRAND_VITARA_HYBRID','Suzuki Egypt','https://suzukiegypt.net/wp-content/uploads/2025/08/Grand_vitara_brochure.pdf#page=1','Egypt','Grand Vitara GLX 4WD K15C SHVS mild hybrid','215/60 R17'),
('SUZUKI_XL6','Maruti Suzuki NEXA','https://www.nexaexperience.com/-/media/feature/nexawebsiteherobanner/brochure/nexa-xl6-brochure.pdf#page=8','India','XL6 brochure tyre size specification','195/60 R16'),
('TOYOTA_COASTER','Toyota Zambia','https://www.toyotazambia.co.zm/wp-content/uploads/2024/07/June-2024-Coaster-Spec.pdf#page=1','Zambia','June 2024 Coaster bus 30 seats tyre dimension','215/70 R17.5-Y H'),
('TOYOTA_FJ_CRUISER','Toyota Canada','https://media.toyota.ca/content/dam/media-toyota/general/specifications/08fjcrusier_spec_e.pdf#page=1','Canada','2008 FJ Cruiser all-season radial tyre option','P265/70R17'),
('TOYOTA_FORTUNER','Toyota Gambia','https://www.toyota.gm/media/gamme/modeles/files/FP_967_Fortuner_2.4GD_CFAO_en_BD-1.pdf#page=1','Gambia','Fortuner 2.4GD specification table','265/65 R17'),
('TOYOTA_INNOVA','Toyota brochure (Muar dealer mirror)','https://toyotamuar.com/wp-content/uploads/2024/06/Brochure-Innova.pdf#page=21','Malaysia','Innova 2.0G AT and 2.0E AT 1TR-FE','205/65R16'),
('TOYOTA_MARK_X','Bridgestone Japan','https://tire.bridgestone.co.jp/search/car/3/316/3880/13001/15165/','Japan supplier','2014–2019 Mark X 250G GRX130 standard size','215/60R16 95H'),
('VOLKSWAGEN_TRANSPORTER_T6','Michelin Africa','https://africa.michelin.com/en/auto/manufacturers/volkswagen/transporter/transporter-4motion-t6','Africa supplier','Transporter 4Motion T6 matching axle row; year and grade unspecified','205/65 R16 107/105T front;205/65 R16 107/105T rear'),
]
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-052',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Priority-one remaining model-specific tyre references',production_eligible=False,notes=['Sizes are reference evidence only, not installation authorizations. Test-configuration tyres are not service recommendations. Supplier and mirror sources explicitly identified. Confirm exact build, placard, wheel, axle, load and speed index.'],sources={},profiles=[],fitments=[],images=[],maintenance=[])
for i,p,u,m,l,ss in rows:
 assert i in pending,i
 s=ss.split(';');key='TYRE-'+i+'-052';sid=key.lower();b['sources'][sid]=dict(publisher=p,url=u,locator=l)
 b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=i,market=m,document_scope=l,source_ids=[sid],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(tyre_size_candidates=s,source_locator=l)))
 b['maintenance'].append(dict(model_id=i,profile_key=key,category='TYRE_SIZE_REFERENCE',source_id=sid,source_locator=l,market=m,frame_codes=[],engine=None,tyre_size_candidates_as_reported=s,service_condition='Only source-defined configuration',status='PENDING_REVIEW',production_eligible=False,notes='Verify actual placard, OEM manual and VIN before use; no tyre substitution approval or pressure inferred.'))
(R/'master-evidence-2026-12-06-052.json').write_text(json.dumps(b,ensure_ascii=False,indent=2)+'\n')
print(len(rows))
