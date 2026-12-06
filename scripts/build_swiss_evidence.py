#!/usr/bin/env python3
"""Project Swiss FEDRO approval data and match reviewed model designations.
Requires pyxlsb. No fuzzy matches or inferred part interchange. Swiss scope only."""
import argparse,collections,datetime,hashlib,json,re,unicodedata
from pathlib import Path
from pyxlsb import open_workbook
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'enrichment/research'
URL='https://opendata.astra.admin.ch/ivzod/4000-Typengenehmigungen_TAS/4300-Datensaetze/TAS_Automobil.xlsb'
def tokens(x):return re.findall(r'[A-Z0-9]+',unicodedata.normalize('NFKD',str(x)).upper())
def norm(x):return ''.join(tokens(x))
def stamp(x):
 if not isinstance(x,(float,int)):return None
 try:return (datetime.date(1899,12,30)+datetime.timedelta(days=int(x))).isoformat()
 except (ValueError,OverflowError):return None
# Deliberate source-label patterns, not unreviewed regional equivalences.
EXPLICIT={
 'LAND_ROVER_RANGE_ROVER_VELAR':('LAND ROVER',r'^RR Velar(?: |$)'),
 'MITSUBISHI_TRITON_L200':('MITSUBISHI',r'^L200(?: |$)'),
 'MITSUBISHI_CANTER':('MITSUBISHI',r'^Canter(?: |$)'),
 'MITSUBISHI_FUSO_CANTER':('MITSUBISHI FUSO',r'^Canter[0-9]'),
 'VOLKSWAGEN_AMAROK':('VW',r'^Amarok(?: |$)'),
 'VOLKSWAGEN_TRANSPORTER':('VW',r'^T5 Transporter(?: |$)'),
 'VOLKSWAGEN_TRANSPORTER_T6':('VW',r'^T6 Transporter(?: |$)'),
 'INFINITI_EX':('INFINITI',r'^EX(?:30d|37)$'),
 'INFINITI_FX':('INFINITI',r'^FX(?:30d|37|50)$'),
 'ISUZU_FSR':('ISUZU',r'^FSR34$'),
 'ISUZU_TF_TFR_TFS':('ISUZU',r'^TF[RS][0-9][0-9][A-Z]*$'),
 'JAECOO_J7':('JAECOO',r'^7 (?:HEV|PHEV)(?: |$)'),
 'JAECOO_J8':('JAECOO',r'^8 PHEV(?: |$)'),
 'MERCEDES_BENZ_V_CLASS':('MERCEDES-BENZ',r'^V (?:220|250|300) d(?: |$)'),
 'JAC_SUNRAY':('JAC',r'^Sunray EV Pro$'),
 **{'DAF_'+m:('DAF',rf'^{m}(?:\s|[0-9])') for m in ('CF','LF','XF','XG')},
 **{'IVECO_'+m:('IVECO',rf'\b{m.replace("_","[- ]")}\b') for m in ('DAILY','EUROCARGO','STRALIS','TRAKKER','S_WAY')},
 **{'VOLVO_TRUCKS_'+m:('VOLVO',rf'^{m}(?:\s|[0-9])') for m in ('FE','FL','FM','FMX')},
 **{'SCANIA_'+m+'_SERIES':('SCANIA',rf'^{m}\s?[0-9]{{3}}(?:[^0-9]|$)') for m in ('G','K','P','R','S')},
}
# The generic rule is allowed only for these source-label matches, manually inspected.
ALLOW=set('ALFA_ROMEO_147 ALFA_ROMEO_156 ALFA_ROMEO_166 BAIC_X55 BAIC_X7 BYD_SHARK CHERY_TIGGO_4 CHERY_TIGGO_7 CHERY_TIGGO_8 CHRYSLER_GRAND_VOYAGER CITROEN_C2 DAEWOO_MATIZ DAIHATSU_SIRION DAIHATSU_TERIOS DFSK_C31 DFSK_C32 DFSK_C35 FIAT_PALIO FIAT_TIPO GEELY_MONJARO GEELY_STARRAY HONDA_STREAM HYUNDAI_GETZ HYUNDAI_H_1 HYUNDAI_STARIA INFINITI_M LEAPMOTOR_C10 LEAPMOTOR_T03 MAN_TGL MAN_TGM MAN_TGS MAN_TGX MAXUS_MIFA_9 MAXUS_DELIVER_9 MAXUS_T60 MAXUS_T90 MERCEDES_BENZ_ACTROS MERCEDES_BENZ_ATEGO MG_HS MG_MG3 MG_MG4 MG_TF MG_ZS_EV MITSUBISHI_ATTRAGE MITSUBISHI_COLT NISSAN_NAVARA NISSAN_PATROL NISSAN_SUNNY NISSAN_TIIDA OPEL_CROSSLAND OPEL_VECTRA OPEL_ZAFIRA PEUGEOT_106 PEUGEOT_206 PEUGEOT_306 PEUGEOT_307 PEUGEOT_4007 PEUGEOT_406 PEUGEOT_407 PORSCHE_718_BOXSTER PORSCHE_718_CAYMAN RENAULT_ALASKAN RENAULT_FLUENCE RENAULT_KADJAR SSANGYONG_ACTYON SSANGYONG_KYRON SSANGYONG_MUSSO SSANGYONG_TIVOLI SSANGYONG_TORRES SUBARU_WRX_STI SUZUKI_BALENO SUZUKI_S_CROSS TATA_INDICA TATA_INDIGO TATA_SAFARI'.split())
def project(path,output):
 cols=[0,3,6,8,9,10,11,12,13,16,19,27,28,29,30,34,44,45,48,50,51,52,54,65,146,153,154,158,162]
 with open_workbook(path) as w,w.get_sheet(1) as s,output.open('w') as f:
  for i,row in enumerate(s.rows()):
   d={c.c:c.v for c in row if c.c in cols and c.v is not None};f.write(json.dumps([i+1,d],ensure_ascii=False)+'\n')
def main():
 p=argparse.ArgumentParser();p.add_argument('--workbook',type=Path,required=True);p.add_argument('--projection',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--reuse-projection',action='store_true');a=p.parse_args()
 if not a.reuse_projection:project(a.workbook,a.projection)
 ix=json.loads((R/'coverage-index-825.json').read_text());target={r['model_id']:r for r in ix['records'] if not r['documented_configuration_count']};lookup=collections.defaultdict(list)
 for i,r in target.items():
  if i in EXPLICIT:
   m,pattern=EXPLICIT[i];lookup[norm(m)].append((i,re.compile(pattern,re.I),None))
  elif i in ALLOW:lookup[norm(r['make'])].append((i,None,tokens(i.removeprefix(r['make']+'_'))))
 # No duplicate commercial model match, no unknown make, no cross-market inference.
 best={}
 with a.projection.open() as f:
  for l in f:
   row,d=json.loads(l);name=d.get('9');make=d.get('8');approval=d.get('0')
   if not name or not make or not approval or row==1:continue
   if not (d.get('45') or d.get('65') or (d.get('52') or d.get('54'))):continue
   found=[]
   for i,pat,ts in lookup[norm(make)]:
    if pat and pat.search(name) or ts and tokens(name)[:len(ts)]==ts:
     if i=='MG_MG4' and norm(name)!='MG4':continue
     if i=='OPEL_ZAFIRA' and ('LIFE' in norm(name) or 'ZAFIRAE' in norm(name)):continue
     if i=='INFINITI_M' and norm(name)!='M':continue
     if i=='FIAT_PALIO' and not re.match(r'^Palio(?: |$)',name,re.I):continue
     if i.startswith(('VOLVO_TRUCKS_','SCANIA_','DAF_')) and d.get('6') not in ('N2','N3','M3'):continue
     found.append(i)
   if len(found)!=1:continue
   i=found[0];quality=(bool(d.get('45')),bool(d.get('65')),bool(d.get('13')),bool(d.get('146')),stamp(d.get('153')) or '',-row)
   if i not in best or quality>best[i][0]:best[i]=(quality,row,d)
 source={'publisher':'Swiss Federal Roads Office (FEDRO / ASTRA)','url':URL,'locator':'TAS_Automobil.xlsb, Daten worksheet; row and Swiss approval number in each profile; December 2026 snapshot','snapshot_sha256':hashlib.sha256(a.workbook.read_bytes()).hexdigest(),'terms_url':'https://opendata.astra.admin.ch/ivzod/5000-Newsletter/2026_1/Newsletter_Fahrzeugdaten_1_2026_EN.pdf','license':'Open government data; cite FEDRO'}
 profiles=[]
 for i,(_,row,d) in sorted(best.items()):
  tyres=list(dict.fromkeys(re.findall(r'\b\d{3}/\d{2,3}\s*[Rr]\s*\d{2}(?:\.\d)?\b',d.get('146',''))))[:6]
  profiles.append(dict(profile_key='CH-'+i+'-TAS009',canonical_model_id_candidate=i,market='CH',document_scope='Specific Swiss type approval; not individual vehicle VIN or universal market fitment',model=d['9'],engine=d.get('45'),source_ids=['fedro-tas-2026-12'],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(source_sheet='Daten',source_row_1_based=row,source_make=d['8'],source_commercial_name=d['9'],swiss_approval_number=d['0'],approval_date=stamp(d.get('153')),eu_approval_number=d.get('16'),vehicle_category=d.get('6'),type_as_reported=d.get('10'),variant_as_reported=d.get('11'),version_as_reported=d.get('12'),vin_pattern_as_reported=d.get('13'),engine_type_as_reported=d.get('45'),engine_marking_as_reported=d.get('65'),fuel_code_as_reported=d.get('48'),displacement_cc=d.get('51'),cylinders=d.get('50'),net_power_kw=d.get('52'),continuous_power_kw=d.get('54'),transmission_codes_as_reported=[d[str(k)] for k in range(27,31) if str(k) in d],drive_code_as_reported=d.get('34'),tyre_size_candidates_from_approval=tyres,notes='Raw Swiss approval patterns, not universal VIN decode rules. Tyre sizes are candidates only; full load/speed, wheel, axle & option conditions not reconstructed. Approval date is not model year or build date.')))
 out=dict(batch_id='MASTER-EVIDENCE-2026-12-06-009',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Swiss FEDRO historical and current type approvals; uniquely matching named vehicles from remaining IDs only',production_eligible=False,notes=['FEDRO source attribution retained. No fuzzy matching. Explicit source label patterns are reviewed candidates, not aliases or interchange approvals.','Tyre size hints are not replacement part application records. Vehicle market and approval scope retained.'],sources={'fedro-tas-2026-12':source},profiles=profiles,fitments=[],images=[])
 a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print('New',len(profiles),'with engines',sum(bool(p['engine']) for p in profiles),'with tyre hints',sum(bool(p['claims']['tyre_size_candidates_from_approval']) for p in profiles))
 for p in profiles:print(p['canonical_model_id_candidate'],p['model'],p['engine'],p['claims']['swiss_approval_number'])
if __name__=='__main__':main()
