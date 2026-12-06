#!/usr/bin/env python3
"""Build review-only evidence from national vehicle statistics and Swiss approval records.
Input files are public source snapshots. No exact engine size inferred from UK bands.
"""
import csv,json,re,hashlib,collections,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'enrichment/research';C=ROOT/'source-cache'
ix=json.loads((R/'coverage-index-825.json').read_text())
target={r['model_id']:r for r in ix['records'] if not any(p['batch']!='MASTER-EVIDENCE-2026-12-06-010' and p['scope']=='DOCUMENTED_CONFIGURATION' for p in r['evidence_profiles'])}
def norm(s):return re.sub('[^A-Z0-9]','',s.upper())
aliases={'CITROEN_JUMPER_RELAY':('CITROEN','CITROEN RELAY'),'CITROEN_JUMPY_DISPATCH':('CITROEN','CITROEN DISPATCH'),
 'MG_MG5':('MG','MG 5'),'MG_MG6':('MG','MG 6'),'DAEWOO_TACUMA_REZZO':('DAEWOO','DAEWOO TACUMA'),'HYUNDAI_ELANTRA_AVANTE':('HYUNDAI','HYUNDAI ELANTRA'),
 'SSANGYONG_RODIUS_STAVIC':('SSANGYONG','SSANGYONG RODIUS'),'GWM_POER':('GWM','GWM POER300'),
 'OMODA_E5':('OMODA','OMODA E5 COMFORT'),'RENAULT_TRUCKS_C':('RENAULT TRUCKS','RENAULT TRUCKS C E-TECH EV'),
 'RENAULT_TRUCKS_D':('RENAULT TRUCKS','RENAULT TRUCKS D SERIES'),'RENAULT_TRUCKS_T':('RENAULT TRUCKS','RENAULT TRUCKS T E-TECH EV')}
# Exact UK make and generic model identity; historical Strada hatchback vs pickup ambiguous, omit.
allow=set('CHRYSLER_TOWN_COUNTRY DFSK_EC35 FIAT_UNO MG_MG5 MG_MG6 PROTON_PERSONA RENAULT_TRUCKS_MASTER VAUXHALL_ASTRA VAUXHALL_COMBO VAUXHALL_CORSA VAUXHALL_CROSSLAND VAUXHALL_GRANDLAND VAUXHALL_INSIGNIA VAUXHALL_MOKKA VAUXHALL_MOVANO VAUXHALL_VIVARO VAUXHALL_ZAFIRA'.split())
lookup={}
for i,r in target.items():
 if i in aliases:
  m,g=aliases[i];lookup[(norm(m),norm(g))]=i
 elif i in allow:
  m=r['make'];lookup[(norm(m),norm(m+i[len(m)+1:]))]=i
best={}
for n,row in enumerate(csv.DictReader((C/'dvla-engine.csv').open(encoding='latin1')),2):
 i=lookup.get((norm(row['Make']),norm(row['GenModel'])))
 if not i or row['LicenceStatus']!='Licensed':continue
 counts={y:int(row[y] or 0) for y in map(str,range(2014,2026))}
 if not any(counts.values()):continue
 if row['Fuel'] in ('MISSING','UNKNOWN','[z]',''):continue
 score=(counts['2025'],max(counts.values()))
 if i not in best or score>best[i][0]:best[i]=(score,n,row,counts)
sources={'uk-dvla-veh0220':{'publisher':'UK Department for Transport and DVLA','url':'https://assets.publishing.service.gov.uk/media/69ef3ea808ecdb5c6f34afad/df_VEH0220.csv','locator':'df_VEH0220, CSV row number and registration designation per profile, year-end 2014–2025','landing_page':'https://www.gov.uk/government/statistical-data-sets/vehicle-licensing-statistics-data-files','snapshot_sha256':hashlib.sha256((C/'dvla-engine.csv').read_bytes()).hexdigest()},
 'fedro-tas-2026-12':json.loads((R/'master-evidence-2026-12-06-009.json').read_text())['sources']['fedro-tas-2026-12'],
 'volvocars-rescue-guide':{'publisher':'Volvo Cars','url':'https://www.volvocars.com/images/v/-/media/market-assets/germany/applications/local-pages/zubehoer-und-services/rettungsleitfaeden/230817_Volvo_Rettungsdatenblaetter.pdf#page=3','locator':'Version 2.7 July 2023, model names and vehicle series index (German market)'},
 'tata-altroz':{'publisher':'Tata Motors','url':'https://static-assets.tatamotors.com/Production/www-tatamotors-com-NEW/wp-content/uploads/2024/09/product-note-altroz-22jan20.pdf#page=3','locator':'2020 product note technical specifications, petrol column'},
 'mahindra-kuv100':{'publisher':'Mahindra','url':'https://mvault-cloudfront.mahindra.com/2025/08/26/Owners-Manuals/KUV100/owners-manual-KUV100.html','locator':'Technical Specifications, petrol column'},
 'mahindra-thar':{'publisher':'Mahindra','url':"https://mvault-cloudfront.mahindra.com/Owner%27s-Manual/THAR%20OG%20HTML_12OCT2026/default1.html",'locator':'October 2026 manual, section 1.12, 2.2 litre diesel column'}}
def profile(i,market,model,engine,scope,src,claims,keyprefix):
 return dict(profile_key=keyprefix+'-'+i+'-010',canonical_model_id_candidate=i,market=market,document_scope=scope,model=model,engine=engine,source_ids=src,scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=claims)
profiles=[]
for i,(_,n,r,counts) in sorted(best.items()):
 profiles.append(profile(i,'UK',r['Model'],None,'Registered model designation, fuel and engine capacity band; not technical type approval or VIN decoding',['uk-dvla-veh0220'],dict(source_csv_row=n,source_make=r['Make'],source_generic_model=r['GenModel'],source_model=r['Model'],body_type=r['BodyType'],fuel_as_reported=r['Fuel'],engine_size_band_as_reported=r['EngineSizeDesc'],licensed_counts_by_year=counts,notes='UK administrative record only; size band is not exact displacement. No implied engine code, year of manufacture or part interchange.'),'UK-DVLA'))
volvo={}
for l in (C/'astra-projection.jsonl').open():
 n,r=json.loads(l)
 if r.get('8')!='VOLVO' or r.get('6')!='M1' or not r.get('45'):continue
 m=re.match(r'^(S40|S60|S80|S90|V40|V60|V70|V90|XC40|XC60|XC70|XC90)(?:\s|$)',r.get('9',''))
 if not m:continue
 i='VOLVO_CARS_'+m[1]
 if i not in target:continue
 score=(bool(r.get('13')),bool(r.get('65')),bool(r.get('146')),r.get('153',0) or 0)
 if i not in volvo or score>volvo[i][0]:volvo[i]=(score,n,r)
for i,(_,n,r) in sorted(volvo.items()):
 profiles.append(profile(i,'CH',r['9'],r['45'],'Swiss passenger-car approval; Volvo Cars OEM model designation confirms passenger-car marque, not a truck or same-ID merge',['fedro-tas-2026-12','volvocars-rescue-guide'],dict(source_row_1_based=n,source_make=r['8'],swiss_approval_number=r['0'],vehicle_category=r['6'],vin_pattern_as_reported=r.get('13'),type_as_reported=r.get('10'),variant_as_reported=r.get('11'),engine_marking_as_reported=r.get('65'),displacement_cc=r.get('51'),net_power_kw=r.get('52'),fuel_code_as_reported=r.get('48'),tyre_size_candidates_from_approval=list(dict.fromkeys(re.findall(r'\b\d{3}/\d{2,3}\s*[Rr]\s*\d{2}(?:\.\d)?\b',r.get('146',''))))[:6],notes='Separate baseline ID preserved; Volvo/Volvo Cars duplicate identity requires reconciliation before release. Raw Swiss pattern not universal VIN decode rule.'),'CH-VOLVOCARS'))
for i,model,engine,src,claims in [
 ('TATA_ALTROZ','Altroz petrol','1.2 L Revotron','tata-altroz',dict(displacement_cc=1199,cylinders=3,fuel='petrol',transmission='5MT',power_ps=86,tyre_size_candidates=['165/80 R14','195/55 R16'])),
 ('MAHINDRA_KUV100','KUV100 petrol','mFalcon G80','mahindra-kuv100',dict(displacement_cc=1198,cylinders=3,fuel='petrol',transmission='5MT',power_kw=61,tyre_size_candidates=['185/65 R14'])),
 ('MAHINDRA_THAR','All New Thar 2.2 L diesel','mHawk Diesel Gen-II','mahindra-thar',dict(displacement_cc=2184,cylinders=4,fuel='diesel',transmission='6 speed MT or AT',power_hp=150,tyre_size_candidates=['255/65 R18','255/60 R19']))]:
 if i in target: profiles.append(profile(i,'IN',model,engine,'OEM publication configuration; specific document revision, not all trims',[src],claims,'IN-OEM'))
batch=dict(batch_id='MASTER-EVIDENCE-2026-12-06-010',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='UK registration descriptors, exact Swiss Volvo passenger-car approvals with OEM identity evidence and India OEM configuration specifications',production_eligible=False,notes=['UK data support model designation, fuel and size band only; not exact engine codes or VIN rules. Volvo Cars IDs retained separately; reconcile duplicates before release.','No fitment or image assertions.' ],sources=sources,profiles=profiles,fitments=[],images=[])
(R/'master-evidence-2026-12-06-010.json').write_text(json.dumps(batch,ensure_ascii=False,indent=2)+'\n')
print(len(profiles),len(best),len(volvo))
print('\n'.join(p['canonical_model_id_candidate'] for p in profiles))
