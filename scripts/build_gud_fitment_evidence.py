#!/usr/bin/env python3
"""Select sparse GUD supplier applications from individually sourced public PDF exports.
PDF text must be layout-preserving, from pdftotext -layout. No catalogue-wide reposting.
"""
import argparse,collections,hashlib,json,pathlib,re,unicodedata
ROOT=pathlib.Path(__file__).resolve().parents[1];R=ROOT/'enrichment/research'
def norm(x):return re.sub('[^A-Z0-9]','',unicodedata.normalize('NFKC',x).upper())
MAKE={'MERCEDES':'MERCEDES_BENZ','LANDROVER':'LAND_ROVER','VW':'VOLKSWAGEN','GM':'GENERAL_MOTORS','CHEVROLET':'CHEVROLET','ALFA ROMEO':'ALFA_ROMEO','GREAT WALL':'GWM'}
ALIASES={
 ('NISSAN','MICRA'):'NISSAN_MARCH_MICRA',('MAZDA','B SERIES'):'MAZDA_B_SERIES',('MITSUBISHI','TRITON'):'MITSUBISHI_TRITON_L200',('MITSUBISHI','L200'):'MITSUBISHI_TRITON_L200',
 ('HYUNDAI','H1'):'HYUNDAI_H_1',('HYUNDAI','H-1'):'HYUNDAI_H_1',('TOYOTA','LANDCRUISER PRADO'):'TOYOTA_LAND_CRUISER_PRADO',
 ('TOYOTA','TOYOACE / DYNA'):'TOYOTA_DYNA',('KIA','CERATO'):'KIA_CERATO_FORTE',('KIA','OPTIMA'):'KIA_OPTIMA_K5',
 ('VOLKSWAGEN','T6 TRANSPORTER'):'VOLKSWAGEN_TRANSPORTER_T6',
 ('MERCEDES_BENZ','G'):'MERCEDES_BENZ_G_CLASS',('HYUNDAI','SANTE FE'):'HYUNDAI_SANTA_FE',
}
def rows(path):
 for page,p in enumerate(path.read_text(errors='replace').split('\f'),1):
  if 'VEHICLE APPLICATIONS' not in p:continue
  lines=p.splitlines();header=next((n for n,l in enumerate(lines) if all(k in l for k in ['MANUFACTURER','SERIES','MODEL','ENGINE','YEAR','TYPE'])),None)
  if header is None:continue
  h=lines[header];bounds=[h.index(k) for k in ['MANUFACTURER','SERIES','MODEL','ENGINE','YEAR','TYPE']]
  cur=None
  for l in lines[header+1:]+['DATE DOWNLOADED:']:
   if 'DATE DOWNLOADED:' in l or 'Page ' in l and '/' in l:
    if cur:yield page,cur
    cur=None;break
   if not l.strip():continue
   fields=[l[b:e].strip() for b,e in zip(bounds,bounds[1:]+[None])]
   if fields[0] and fields[1] and re.fullmatch(r'\d{4}\s*-\s*(?:\d{4})?',fields[4]) and fields[5] in ('OIL','AIR','DIESEL','CABIN','FUEL','PETROL'):
    if cur:yield page,cur
    cur=fields
   elif cur and not fields[1] and not fields[4] and not fields[5]:
    for k in (0,2,3):
     if fields[k]:cur[k]+=' '+fields[k]
   elif cur:
    yield page,cur;cur=None
def main():
 a=argparse.ArgumentParser();a.add_argument('--pdf-dir',required=True,type=pathlib.Path);a.add_argument('--output',required=True,type=pathlib.Path);a=a.parse_args()
 ix=json.loads((R/'coverage-index-825.json').read_text());missing={x['model_id']:x for x in ix['records'] if not x['fitment_evidence_count']}
 look=collections.defaultdict(list)
 for i,x in missing.items():look[(norm(x['make']),norm(i.removeprefix(x['make']+'_')))].append(i)
 urls={pathlib.Path(u).name:u for u in (a.pdf_dir/'urls.txt').read_text().splitlines()}
 chosen={}
 for p in sorted(a.pdf_dir.glob('Part*.txt')):
  pdf=p.with_suffix('.pdf')
  if pdf.name not in urls:continue
  num=re.match(r'Part_([A-Za-z0-9]+)_',p.name).group(1).upper()
  for page,r in rows(p):
   make,series,model,eng,years,typ=r
   make=re.sub(r'\s+(?:\(MPV, SUV\)|COMMERCIAL)$','',make).strip()
   make=MAKE.get(make,make.replace(' ','_'))
   # Only remove a terminal Roman generation marker, not a model designation.
   base=re.sub(r'\s+(?:I{1,3}|IV|V|VI{0,3}|IX|X)$','',series).strip()
   if make=='BMW' and re.fullmatch(r'X[1-7] SERIES',base):base=base.removesuffix(' SERIES')
   if make=='ISUZU' and re.fullmatch(r'(?:FRR|FSR|FTR|FVR|FVM|NPS|NQR) SERIES',base):base=base.removesuffix(' SERIES')
   hit=ALIASES.get((make,base))
   opts=[hit] if hit in missing else look[(norm(make),norm(base))]
   if len(opts)!=1:continue
   i=opts[0]
   if not model or not eng:continue
   # Engine code as explicitly printed before cylinder or engine descriptor. No guessing.
   e=re.match(r'^(?:Isuzu )?([A-Za-z0-9][A-Za-z0-9.-]{1,22})(?:,\s*[A-Za-z0-9][A-Za-z0-9.-]{1,22})*(?:\s+\d\s+Cyl|\s+(?:Diesel|Eng|Turbo))',eng,re.I)
   engine=e.group(1) if e and re.search(r'[A-Za-z]',e.group(1)) and re.search(r'\d',e.group(1)) else None
   if not engine or (i=='MITSUBISHI_PAJERO_SPORT' and engine=='4D45'):continue
   start,stop=[x.strip() for x in years.split('-',1)]
   if not 1950<=int(start)<=2026 or stop and not int(start)<=int(stop)<=2026:continue
   cat={'OIL':'Oil filter','AIR':'Air filter','DIESEL':'Diesel fuel filter','CABIN':'Cabin air filter','FUEL':'Fuel filter','PETROL':'Petrol fuel filter'}[typ]
   rank=(bool(stop),int(start),typ=='OIL',-page)
   if i not in chosen or rank>chosen[i][0]:chosen[i]=(rank,pdf,num,page,series,model,eng,engine,start,stop,cat)
 sources={};profiles=[];fitments=[]
 for i,(_,pdf,num,page,series,model,eng,engine,start,stop,cat) in sorted(chosen.items()):
  sid='gud-'+pdf.stem.lower();sources[sid]=dict(publisher='GUD Filters South Africa',url=urls[pdf.name],locator='Vehicle applications table; exact page, series, model and engine in each record',snapshot_sha256=hashlib.sha256(pdf.read_bytes()).hexdigest())
  key='GUD-'+i+'-026'
  profiles.append(dict(profile_key=key,canonical_model_id_candidate=i,market='ZA_SUPPLIER_CATALOGUE',model=series+' '+model,engine=engine,source_ids=[sid],document_scope='One exact supplier configuration application; no universal fitment',scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(pdf_page=page,source_series=series,source_model=model,engine_description_as_reported=eng,year_from=int(start),year_to=int(stop) if stop else None)))
  fitments.append(dict(model_id=i,profile_key=key,frame_codes=[],engine=engine,category=cat,brand='GUD',manufacturer_part_number=num,oe_reference=None,from_month=None,to_month=None,source_year_from=int(start),source_year_to=int(stop) if stop else None,quantity=None,source_id=sid,source_locator=f'PDF page {page}; {series}; {model}; {eng}; {start}-{stop or "source snapshot"}',status='PENDING_REVIEW',production_eligible=False,commercial_data_reuse_status='NOT_ASSESSED',notes='Year-only supplier row. No invented months, no universal application. Confirm VIN, engine and supplier part applicability; assess commercial rights.'))
 out=dict(batch_id='MASTER-EVIDENCE-2026-12-06-026',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Selected GUD South African supplier application records, one exact configuration per uncovered model',production_eligible=False,notes=['Source product number is from the individual Part_ export URL; application page locator is retained. No cross-reference OE claims.'],sources=sources,profiles=profiles,fitments=fitments,images=[])
 a.output.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
 print('profiles',len(profiles),'fitments',len(fitments))
 for f in fitments:print(f['model_id'],f['manufacturer_part_number'],f['source_locator'])
if __name__=='__main__':main()
