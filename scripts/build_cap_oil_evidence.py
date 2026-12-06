#!/usr/bin/env python3
"""Extract a sparse JP oil-refill reference per explicit named model from CAP Style supplier catalogue.
Supplier values are reference quantities, not OEM-approved service instructions.
"""
import argparse,collections,hashlib,json,pathlib,re,unicodedata
ROOT=pathlib.Path(__file__).resolve().parents[1];R=ROOT/'enrichment/research'
URL='https://www.cap-style.co.jp/wp-content/uploads/2025/12/860bc5c179adf0b790d5c36051c2ca42-4.pdf'
def norm(s):return re.sub('[^A-Z0-9]','',unicodedata.normalize('NFKC',s).upper())
def ym(v):
 if not v:return None
 e,y,m=re.fullmatch(r'([HR])(\d{2})\.\s*(\d{2})',v).groups();y=int(y)+(1988 if e=='H' else 2018);m=int(m)
 if not 1<=m<=12 or not 1989<=y<=2024:return None
 return f'{y:04}-{m:02}'
ROW=re.compile(r'([HR]\d{2}\.\s*\d{2})\s*～\s*(?:([HR]\d{2}\.\s*\d{2})\s+)?([A-Z0-9-]{2,16})\s+([A-Z0-9-]{2,16})\s+(.+)')
PAIR=re.compile(r'(?<![\d.])(\d{1,2}\.\d)\s+(\d{1,2}\.\d)(?![\d.])')
EXPLICIT={'TOYOTA_4RUNNER_SURF':['HILUX SURF'],'TOYOTA_DYNA':['TOYOACE/DYNA'],'MAZDA_DEMIO_MAZDA2':['DEMIO'],'NISSAN_MARCH_MICRA':['MARCH'],'HONDA_VEZEL_HR_V':['VEZEL'],'HONDA_STEPWGN':['STEP WAGON','STEPWGN'],'SUZUKI_GRAND_VITARA_ESCUDO':['ESCUDO'],'SUZUKI_S_CROSS':['SX4 S-CROSS'],'SUBARU_OUTBACK':['LEGACY OUTBACK'],'DAIHATSU_ATRAI':['ATRAI WAGON']}
# Exact source heading identification; compound frame rows are intentionally rejected.
PREF={'HONDA_INSIGHT':'ZE2','HONDA_FIT_SHUTTLE':'GG7','NISSAN_X_TRAIL':'NT32','TOYOTA_LAND_CRUISER':'FJA300'}
def main():
 a=argparse.ArgumentParser();a.add_argument('--pdf',type=pathlib.Path,required=True);a.add_argument('--text',type=pathlib.Path,required=True);a.add_argument('--output',type=pathlib.Path,required=True);a=a.parse_args()
 ix=json.loads((R/'coverage-index-825.json').read_text());ids={r['model_id']:r for r in ix['records']};look=collections.defaultdict(list)
 for i,r in ids.items():
  for lab in EXPLICIT.get(i,[i.removeprefix(r['make']+'_')]):look[(r['make'],norm(lab))].append(i)
 best={}
 for pn,p in enumerate(a.text.read_text().split('\f'),1):
  if 'MODEL No.' not in p or '＋ FILTER' not in p or 'VISCOSITY' not in p:continue
  # The table's own make header, not repeated sidebar labels.
  m=re.search(r'(?m)^\s*(?:トヨタ|レクサス|日産|ホンダ|三菱|マツダ|スバル|ダイハツ|スズキ|イスズ)\s+(?:For\s+)?(TOYOTA|LEXUS|NISSAN|HONDA|MITSUBISHI|MAZDA|SUBARU|DAIHATSU|SUZUKI|ISUZU)\s*$',p)
  if not m:continue
  make=m.group(1);current=None;heading=None
  for ln,l in enumerate(p.splitlines(),1):
   h=re.search(r'【([^】]+)】',l)
   if h:
    heading=h.group(1);hit=look[(make,norm(heading))];current=hit[0] if len(hit)==1 else None;continue
   if not current:continue
   q=ROW.search(l)
   if not q:continue
   begin,end,frame,engine,tail=q.groups()
   start,stop=ym(begin),ym(end)
   if not start or end and not stop or stop and stop<start:continue
   pairs=list(PAIR.finditer(tail))
   if len(pairs)!=1:continue
   v,w=map(float,pairs[0].groups())
   if not 0.5<=v<=20 or not v<=w<=v+2:continue
   viscosity=tail[pairs[0].end():].strip()
   specs=re.findall(r'\b\d{1,2}W-\d{2}\b',viscosity)
   # Refuse split viscosity fields with continued alternative lines; capacity is still valid.
   if re.search(r'[～〜]',tail):continue
   part=re.search(r'\bPX-\d{1,3}\b',tail[:pairs[0].start()])
   rank=(frame==PREF.get(current),bool(stop),start,bool(part),-pn,-ln)
   if current not in best or rank>best[current][0]:best[current]=(rank,pn,heading,frame,engine,start,stop,v,w,specs,part.group() if part else None)
 profiles=[];maintenance=[];fitments=[]
 for i,(_,pn,heading,frame,engine,start,stop,v,w,specs,part) in sorted(best.items()):
  key='CAP-OIL-'+i+'-028'
  profiles.append(dict(profile_key=key,canonical_model_id_candidate=i,market='JP_SUPPLIER_CATALOGUE',model=heading,engine=engine,source_ids=['cap-oil-2024'],document_scope='Specific Japanese frame/engine, supplier reference only',scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(pdf_page=pn,frame_code_as_reported=frame,engine_code_as_reported=engine,build_from=start,build_to=stop,source_cutoff='2024-03')))
  locator=f'PDF page {pn}; {heading}; {frame}; {engine}; {start} to {stop or "March 2024 snapshot"}'
  maintenance.append(dict(model_id=i,profile_key=key,category='ENGINE_OIL_REFILL_REFERENCE',source_id='cap-oil-2024',source_locator=locator,market='JP_SUPPLIER_CATALOGUE',frame_codes=[frame],engine=engine,from_month=start,to_month=stop,oil_only_l=v,oil_and_filter_l=w,viscosity_tokens_as_reported=specs,status='PENDING_REVIEW',production_eligible=False,notes='Supplier estimates, not direct OEM authority. Confirm exact VIN/frame/engine and owner/service manual; viscosity tokens alone are not complete lubricant approval. Verify final level by prescribed procedure.'))
  if part and not ids[i]['fitment_evidence_count']:
   fitments.append(dict(model_id=i,profile_key=key,frame_codes=[frame],engine=engine,category='Oil filter',brand='CAP Style',manufacturer_part_number=part,oe_reference=None,from_month=start,to_month=stop,source_id='cap-oil-2024',source_locator=locator,status='PENDING_REVIEW',production_eligible=False,commercial_data_reuse_status='NOT_ASSESSED',notes='Supplier application only; exact VIN/frame/engine and rights require verification.'))
 source=dict(publisher='CAP Style Co., Ltd.',url=URL,locator='Japanese filter application catalogue Vol.1, March 2024 data; oil-only and oil-plus-filter columns; per-record page and configuration',snapshot_sha256=hashlib.sha256(a.pdf.read_bytes()).hexdigest())
 out=dict(batch_id='MASTER-EVIDENCE-2026-12-06-028',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Sparse dated Japanese supplier maintenance references and selected oil-filter application candidates',production_eligible=False,notes=['Supplier warns capacities and viscosities are estimates; check vehicle manual and service context. No automatic filling or production recommendation.'],sources={'cap-oil-2024':source},profiles=profiles,fitments=fitments,images=[],maintenance=maintenance)
 a.output.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
 print('maintenance',len(maintenance),'fitments',len(fitments))
 for m in maintenance:print(m['model_id'],m['frame_codes'],m['engine'],m['oil_only_l'],m['oil_and_filter_l'],m['source_locator'])
if __name__=='__main__':main()
