#!/usr/bin/env python3
"""Extract at most one unambiguous dated application per named model from the VIC catalogue.
Input: locally obtained publisher catalogue rendered with pdftotext -layout.
No inferred interchange, no production release, no copying the catalogue wholesale.
"""
import argparse, collections, hashlib, json, pathlib, re, unicodedata
ROOT=pathlib.Path(__file__).resolve().parents[1]
R=ROOT/'enrichment/research'
URL='https://keyparts.jp/wp-content/uploads/2019/05/VIC_2019_CATALOG.pdf'
MAKES={'トヨタ':'TOYOTA','ニッサン':'NISSAN','ホンダ':'HONDA','ミツビシ':'MITSUBISHI','マツダ':'MAZDA','スバル':'SUBARU','スズキ':'SUZUKI','ダイハツ':'DAIHATSU','イスズ':'ISUZU','ヒノ':'HINO','ＵＤトラックス':'UD_TRUCKS','レクサス':'LEXUS'}
def norm(s):return re.sub('[^A-Z0-9]','',unicodedata.normalize('NFKC',s).upper())
# Explicit source labels within the master model family. No cross-brand inference.
EXPLICIT={
 'TOYOTA_4RUNNER_SURF':['HILUX SURF'],'TOYOTA_DYNA':['TOYOACE/DYNA'],'TOYOTA_SUCCEED':['SUCCEED VAN'],
 'TOYOTA_INNOVA':['INOVA/Kijang/REVO/UNSER'],
 'NISSAN_AD':['AD VAN'],'NISSAN_MARCH_MICRA':['MARCH'],'NISSAN_VANETTE':['VANETTE VAN'],
 'MITSUBISHI_TRITON_L200':['L200/TRITON/SPORTERO/STRADA'],
 'MAZDA_DEMIO_MAZDA2':['DEMIO'],
 'ISUZU_ELF':['ELF(NKR)'],'ISUZU_NPS':['ELF(NPS)'],'ISUZU_NQR':['ELF(NQR)'],'ISUZU_GIGA':['CV#/CX#/CY# GIGA'],'ISUZU_RODEO':['FASTER/RODEO'],
 'HINO_300_DUTRO':['DUTRO'],'HINO_500_RANGER':['RANGER'],'HINO_700_PROFIA':['PROFIA FS'],
 'DAIHATSU_ATRAI':['ATRAI WAGON'],'DAIHATSU_HIJET':['HIJET CARGO'],
 'HONDA_ACTY':['ACTY VAN'],'HONDA_STEPWGN':['STEP WAGON'],'HONDA_VEZEL_HR_V':['VEZEL'],
 'SUBARU_LEGACY':['LEGACY B4'],'SUBARU_OUTBACK':['LEGACY OUTBACK'],'SUBARU_SAMBAR':['SAMBAR TRUCK'],'SUBARU_WRX':['WRX S4'],'SUBARU_WRX_STI':['WRX STI'],
 'SUZUKI_GRAND_VITARA_ESCUDO':['ESCUDO'],'SUZUKI_S_CROSS':['S-CROSS SX4 S-CROSS'],
 **{'LEXUS_'+f:[v] for f,v in {'CT':'CT200h','ES':'ES300h','GS':'GS350','IS':'IS250','LC':'LC500','LS':'LS460','LX':'LX570','NX':'NX300','RC':'RC350','RX':'RX350','UX':'UX200'}.items()}
}
# These compound labels are expressly present in the master, but the source
# row may list multiple export nameplates, so do not assign it to an exact one.
UNRESOLVED={'TOYOTA_INNOVA','ISUZU_RODEO'}
ROW=re.compile(r'^([A-Z0-9]{1,4})\s+([A-Z0-9-]{2,16}(?:<(?:AT|MT)>)?)\s+(2WD|4WD|---)\s+(?:(?:TR|VN|WN|BM|PC|HB|CP|SD|WG)\s+)?(GL|DE|HBDG|HBDD|LP|CN)\s+([A-Za-z0-9-]{2,20})\s+(\d{2}\.\d{1,2})~(\d{2}\.\d{1,2})?\s+(\d{3,5})\s+')
PART=re.compile(r'(?<![A-Za-z0-9-])((?:C|O|A|FC|F|AC)-\d{2,5}[A-Z]*(?:/EX)?)\s+([A-Z0-9][A-Z0-9-]{4,24})(?![A-Za-z0-9-])')
CATEGORIES={'C':'Oil filter','O':'Oil filter','A':'Air filter','FC':'Fuel filter','F':'Fuel filter','AC':'Cabin air filter'}
def month(s):
 if not s:return None
 y,m=map(int,s.split('.'))
 y+=1900 if y>=50 else 2000
 if not 1<=m<=12 or not 1950<=y<=2020:return None
 return f'{y:04}-{m:02}'
def main():
 p=argparse.ArgumentParser();p.add_argument('--pdf',type=pathlib.Path,required=True);p.add_argument('--text',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
 ix=json.loads((R/'coverage-index-825.json').read_text());missing={x['model_id']:x for x in ix['records'] if not x['fitment_evidence_count']}
 matches=collections.defaultdict(list)
 for i,x in missing.items():
  if i in UNRESOLVED or x['make'] not in MAKES.values():continue
  name=i.removeprefix(x['make']+'_')
  for label in EXPLICIT.get(i,[name]):matches[(x['make'],norm(label))].append(i)
 chosen={}
 for pn,page in enumerate(a.text.read_text().split('\f'),1):
  if 'VIC FILTER CATALOGUE' not in page or 'ENGINE MODEL' not in page:continue
  current=None;heading=None
  for ln,line in enumerate(page.splitlines(),1):
   words=line.split(maxsplit=2)
   if len(words)==3 and words[0] in MAKES:
    heading=words[2];hit=matches.get((MAKES[words[0]],norm(heading)),[])
    current=hit[0] if len(hit)==1 else None
    continue
   if not current:continue
   m=ROW.match(line)
   if not m:continue
   prefix,frame,drive,fuel,engine,begin,end,cc=m.groups()
   start,stop=month(begin),month(end)
   if not start or end and not stop or stop and stop<start:continue
   # Reject ambiguous qualifiers, multi-part sets, uncertain alternative rows.
   tail=line[m.end():]
   if re.search(r'[{}｛｝※×又は又ﾊ]',tail):continue
   parts=[]
   for q in PART.finditer(tail):
    number,oe=q.groups();cat=CATEGORIES[number.split('-')[0]]
    if '/' in number:continue # cabin option suffix must be reviewed separately
    if '-' not in oe and not re.search(r'\d',oe):continue
    parts.append((cat,number,oe))
   if not parts or len({p[0] for p in parts})!=len(parts):continue
   # Choose a finite-period row preferentially, then recent date and more usable categories.
   rank=(bool(stop),start,len(parts),-pn,-ln)
   if current not in chosen or rank>chosen[current][0]:chosen[current]=(rank,pn,ln,heading,prefix,frame,drive,fuel,engine,start,stop,cc,parts)
 profiles=[];fitments=[]
 for i,(_,pn,ln,heading,prefix,frame,drive,fuel,engine,start,stop,cc,parts) in sorted(chosen.items()):
  key='VIC-'+i+'-025';frame_clean=frame.split('<')[0]
  profiles.append(dict(profile_key=key,canonical_model_id_candidate=i,market='JP_CATALOGUE_OR_EXPLICIT_EXPORT_LABEL',model=heading,engine=engine,source_ids=['vic-2019'],document_scope='One dated supplier application, exact frame and engine; not universal compatibility',scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(pdf_page=pn,source_frame_as_reported=frame,source_type_code=prefix+'-'+frame_clean,drive_as_reported=drive,fuel_code_as_reported=fuel,nominal_displacement_cc=int(cc),build_from=start,build_to=stop,source_catalogue_cutoff='2019',notes='Open-ended source dates, if any, are limited to the catalogue snapshot, not current production.')))
  for cat,part,oe in parts:
   fitments.append(dict(model_id=i,profile_key=key,frame_codes=[frame_clean],engine=engine,category=cat,brand='VIC',manufacturer_part_number=part,oe_reference=oe,from_month=start,to_month=stop,quantity=None,source_id='vic-2019',source_locator=f'PDF page {pn}; {heading}; {prefix} {frame}; {engine}; {start} to {stop or "catalogue cutoff"}',status='PENDING_REVIEW',production_eligible=False,commercial_data_reuse_status='NOT_ASSESSED',notes='Supplier listing; verify VIN/frame, production period, OEM supersession, exact part and rights before customer fitment.'))
 out=dict(batch_id='MASTER-EVIDENCE-2026-12-06-025',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Selected exact VIC filter applications, one configuration per previously uncovered ID',production_eligible=False,notes=['Sparse factual references only, not a reproduction of the catalogue. No market or model application extrapolation. Supplier copyright and commercial data reuse require assessment.'],sources={'vic-2019':dict(publisher='Eiken Industries Co., Ltd. (VIC)',url=URL,locator='VIC filter catalogue, per-record PDF page, named model, frame, engine and production dates',snapshot_sha256=hashlib.sha256(a.pdf.read_bytes()).hexdigest())},profiles=profiles,fitments=fitments,images=[])
 a.output.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n');print('profiles',len(profiles),'fitments',len(fitments))
 for p in profiles:print(p['canonical_model_id_candidate'],p['model'],p['engine'],p['claims']['source_frame_as_reported'],p['claims']['pdf_page'])
if __name__=='__main__':main()
