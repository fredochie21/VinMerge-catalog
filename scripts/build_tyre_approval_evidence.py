#!/usr/bin/env python3
"""Selected tyre/rim source fields per exact Swiss approval, not universal fitment.
Run projection with build_swiss_evidence.py; no inferred wheel or axle compatibility.
"""
import argparse,collections,datetime,hashlib,json,pathlib,re,unicodedata
ROOT=pathlib.Path(__file__).resolve().parents[1];R=ROOT/'enrichment/research'
URL='https://opendata.astra.admin.ch/ivzod/4000-Typengenehmigungen_TAS/4300-Datensaetze/TAS_Automobil.xlsb'
def tok(s):return re.findall(r'[A-Z0-9]+',unicodedata.normalize('NFKD',str(s)).upper())
def norm(s):return ''.join(tok(s))
def date(v):
 if not isinstance(v,(int,float)):return None
 try:return (datetime.date(1899,12,30)+datetime.timedelta(days=int(v))).isoformat()
 except (ValueError,OverflowError):return None
MAKE={'VW':'VOLKSWAGEN','MERCEDESBENZ':'MERCEDES_BENZ','LANDROVER':'LAND_ROVER','VOLVO':'VOLVO_CARS','DS':'DS_AUTOMOBILES','ALFAROMEO':'ALFA_ROMEO','MITSUBISHIFUSO':'MITSUBISHI_FUSO'}
EXPLICIT={
 'TOYOTA_LAND_CRUISER_PRADO':('TOYOTA',r'^Land Cruiser Prado(?:\s|$)'),
 'MITSUBISHI_TRITON_L200':('MITSUBISHI',r'^L200(?:\s|$)'),
 'MAZDA_DEMIO_MAZDA2':('MAZDA',r'^Mazda[ -]?2(?:\s|$)'),
 'NISSAN_MARCH_MICRA':('NISSAN',r'^Micra(?:\s|$)'),
 'HONDA_VEZEL_HR_V':('HONDA',r'^HR[- ]?V(?:\s|$)'),
 'SUZUKI_GRAND_VITARA_ESCUDO':('SUZUKI',r'^Grand Vitara(?:\s|$)'),
 'LAND_ROVER_RANGE_ROVER_VELAR':('LAND ROVER',r'^RR Velar(?:\s|$)'),
 'LAND_ROVER_RANGE_ROVER_EVOQUE':('LAND ROVER',r'^RR Evoque(?:\s|$)'),
 'LAND_ROVER_RANGE_ROVER_SPORT':('LAND ROVER',r'^RR Sport(?:\s|$)'),
 **{'BMW_'+str(n)+'_SERIES':('BMW',rf'^{n}\d{{2}}(?:[A-Za-z ]|$)') for n in range(1,9)},
 **{'MERCEDES_BENZ_'+n+'_CLASS':('MERCEDES-BENZ',rf'^{n}\s?\d{{3}}(?:[A-Za-z ]|$)') for n in ('A','B','C','E','G','S','V')},
}
# Model-level names that are brands, umbrellas, or otherwise cannot be safely mapped from a prefix.
SKIP={'DONGFENG_DFAC','FAW_BESTURN','HINO_BUS','ISUZU_F_SERIES','ISUZU_N_SERIES','ISUZU_N_SERIES_ELF','MERCEDES_BENZ_M_CLASS','TOYOTA_4RUNNER_SURF','BMW_I3','BMW_I4'}
def main():
 a=argparse.ArgumentParser();a.add_argument('--projection',required=True,type=pathlib.Path);a.add_argument('--workbook',required=True,type=pathlib.Path);a.add_argument('--output',required=True,type=pathlib.Path);a=a.parse_args()
 ix=json.loads((R/'coverage-index-825.json').read_text())
 ids={r['model_id']:r for r in ix['records']}
 lookup=collections.defaultdict(list);explicit=collections.defaultdict(list);prior={}
 for p in R.glob('*-evidence-*.json'):
  b=json.loads(p.read_text())
  for q in b['profiles']:
   c=q.get('claims',{});row=c.get('source_row_1_based');approval=c.get('swiss_approval_number')
   if row and approval:prior[(row,approval)]=q['canonical_model_id_candidate']
 for i,x in ids.items():
  if i in SKIP:continue
  make=x['make'];label=i.removeprefix(make+'_')
  if i in EXPLICIT:
   m,pat=EXPLICIT[i];explicit[norm(m)].append((i,re.compile(pat,re.I)));continue
  if make not in ('VOLVO_TRUCKS','SCANIA','DAF','MAN','IVECO') and len(norm(label))>=2:
   lookup[norm(make)].append((i,tok(label)))
  elif make in ('DAF','MAN','IVECO'):lookup[norm(make)].append((i,tok(label)))
 best={}
 with a.projection.open() as f:
  for line in f:
   row,d=json.loads(line);name=d.get('9');make=d.get('8');raw=d.get('146');approval=d.get('0')
   if row==1 or not all((name,make,raw,approval)) or not isinstance(raw,str) or len(raw)>1500:continue
   if not re.search(r'\b\d{3}/\d{2,3}\s*(?:\(Z\)|Z)?R\s*\d{2}',raw,re.I):continue
   i=prior.get((row,approval));method='prior_reviewed_swiss_approval'
   if not i:
    mk=norm(make);canonical=MAKE.get(mk,mk);nt=tok(name);found=[]
    # Exact leading tokens, longest distinct label. Reject generic prefix if a known
    # distinct suffix (Sport, Cross, Plus etc.) could indicate a separate model.
    for ident,ts in lookup[norm(canonical)]:
     if nt[:len(ts)]==ts:found.append((len(ts),ident))
    for ident,pat in explicit[mk]:
     if pat.search(name):found.append((2,ident))
    if not found:continue
    top=max(n for n,_ in found);hits={i for n,i in found if n==top}
    if len(hits)!=1:continue
    i=hits.pop();method='exact_label_or_explicit_model_family_pattern'
    suffix=nt[top:] if nt[:top] else []
    if i in {'LAND_ROVER_RANGE_ROVER','TOYOTA_COROLLA','BMW_X3','BMW_X5','AUDI_A4','AUDI_A6','VOLKSWAGEN_GOLF','SUZUKI_SWIFT','NISSAN_NOTE','HYUNDAI_I30','MERCEDES_BENZ_G_CLASS'} and suffix and suffix[0] in {'SPORT','CROSS','PLUS','ALLROAD','GT','EVOQUE','VELAR','M'}:continue
   # Reject known sibling-name contamination even where a prefix is exact.
   exclusion={
    'BYD_DOLPHIN':r'\bSURF\b','BYD_SEAL':r'\bDOLPHIN\b|\bSEALION\b',
    'CITROEN_C3':r'\bAIRC','CITROEN_C4':r'\bSPACETOURER\b|\bPICASSO\b',
    'CITROEN_C5':r'\bAIRC','FORD_TRANSIT':r'\bCOURIER\b|\bCONNECT\b|\bCUSTOM\b',
    'FORD_TOURNEO':r'\bCOURIER\b|\bCONNECT\b|\bCUSTOM\b',
    'HONDA_SHUTTLE':r'\b2\.3\b|\b2\.2\b','SUBARU_LEGACY':r'\bOUTBACK\b',
    'SUZUKI_SX4':r'\bS[- ]?CROSS\b','TOYOTA_PRIUS':r'PRIUS\s*\+|\bPRIUS\s+PLUS\b',
    'MAZDA_DEMIO_MAZDA2':r'\bHYBRID\b','SUZUKI_WAGON_R':r'WAGON\s*R\s*\+',
    'LAND_ROVER_DISCOVERY':r'\bSPORT\b','DAIHATSU_ROCKY':r'\bFEROZA\b',
   }
   if i in exclusion and re.search(exclusion[i],name,re.I):continue
   if i not in ids or not d.get('45') and not d.get('65') and not d.get('10'):continue
   dt=date(d.get('153'))
   # Prefer existing exact approval joins, then relevant historical approval and explicit configuration.
   rank=(method=='prior_reviewed_swiss_approval',bool(dt and '2005'<=dt[:4]<='2020'),bool(d.get('45')),bool(d.get('13')),dt or '',-row)
   if i not in best or rank>best[i][0]:best[i]=(rank,row,d,method)
 profiles=[];maintenance=[]
 for i,(_,row,d,method) in sorted(best.items()):
  key='FEDRO-TYRE-'+i+'-027'
  profiles.append(dict(profile_key=key,canonical_model_id_candidate=i,market='CH',model=d['9'],engine=d.get('45'),source_ids=['fedro-tas-tyres'],document_scope='Specific Swiss type approval, not vehicle-wide recommendation',scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(source_row_1_based=row,source_make=d['8'],swiss_approval_number=d['0'],type_as_reported=d.get('10'),variant=d.get('11'),version=d.get('12'),vin_prefix=d.get('13'),approval_date=date(d.get('153')),selection_method=method)))
  maintenance.append(dict(model_id=i,profile_key=key,category='TYRE_WHEEL_APPROVAL',source_id='fedro-tas-tyres',source_locator=f'Daten row {row}, approval {d["0"]}, chTyreRims',market='CH',approval_number=d['0'],raw_tyre_rim_spec_as_reported=d['146'],status='PENDING_REVIEW',production_eligible=False,notes='Raw regulator source field; do not flatten staggered axle, winter/XL, load/speed, rim width/offset or option conditions. Confirm exact vehicle approval/region and door placard before use.'))
 source=dict(publisher='Swiss Federal Roads Office FEDRO / ASTRA',url=URL,locator='TAS_Automobil.xlsb, Daten worksheet, chTyreRims column',snapshot_sha256=hashlib.sha256(a.workbook.read_bytes()).hexdigest(),license='Open government data; attribute FEDRO')
 out=dict(batch_id='MASTER-EVIDENCE-2026-12-06-027',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='One model-scoped Swiss tyre/rim approval candidate per matched model; exact approval retained',production_eligible=False,notes=['No parsed recommendations; preserve exact context; review market, axle and load requirements.'],sources={'fedro-tas-tyres':source},profiles=profiles,fitments=[],images=[],maintenance=maintenance)
 a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
 print('maintenance',len(maintenance))
 for p in profiles:print(p['canonical_model_id_candidate'],p['model'],p['claims']['source_make'])
if __name__=='__main__':main()
