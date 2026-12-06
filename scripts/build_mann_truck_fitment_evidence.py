#!/usr/bin/env python3
"""Map exact named heavy-vehicle applications in MANN 2024–26 catalogue."""
import json,re,collections,fitz
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'enrichment/research';C=ROOT/'source-cache'
ix=json.loads((R/'coverage-index-825.json').read_text())
pending={r['model_id'] for r in ix['records'] if not r['fitment_evidence_count']}
# Explicit publication headings: no fallback by substring.
M={
'DAF TRUCKS':{'CF':['65CF','75CF','85CF','CF65','CF75','CF85','New CF (CF86)'],'LF':['LF45','LF55','New LF (LF46, LF56)'],'XF':['95XF','XF (XF106)','XF II','XF105','XF95'],'XG':['XG / XG+']},
'DONGFENG':{'KX':['KX'],'KL':['Kinland (KL Series)']},
'HYUNDAI':{'COUNTY':['County']},
'ISUZU':{'N_SERIES_ELF':['ELF']},
'IVECO':{'EUROCARGO':['EuroCargo I','EuroCargo II','EuroCargo III / SuperCargo','EuroCargo IV'],'S_WAY':['S-Way'],'STRALIS':['Stralis II / Stralis XP','Stralis/EcoStralis/StralisHi-Road/Hi-Street/Hi-Way'],'TRAKKER':['EuroTrakker','Trakker']},
'MAN TRUCK':{'TGL':['TGL','TGL II'],'TGM':['TGM','TGM II'],'TGS':['TGS','TGS II'],'TGX':['TGX','TGX II']},
'MAN BUS (NEOMAN)':{"LION'S_COACH":['Lion’s Coach (R10) II','Lion’s Coach /Supreme/TopCoach (FRH/RH/RHC-Series)']},
'MITSUBISHI FUSO (DAIMLER)':{'CANTER':['Canter VI','Canter VII','Canter VIII','Canter IX'],'SUPER_GREAT':['Super Great']},
'NISSAN DIESEL / UD TRUCKS':{'QUON':['Quon']},
'RENAULT TRUCKS (RVI)':{'C':['C (C250 - C520)'],'D':['D / D Access (D150 - D430)'],'K':['K (K380 - K520)'],'MASTER':['Master'],'T':['T (T380 - T520)']},
'SCANIA':{'G_SERIES':['G (G230 - G490)','G New Generation (G280 - G500)'],'P_SERIES':['P (P230 - P490)','P New Generation (P220 - P500)'],'R_SERIES':['R (R230 - R730)','R New Generation (R280 - R730)'],'S_SERIES':['S (S280 - S730)']},
'SCANIA BUS / SCANIA-IRIZAR':{'K_SERIES':['K94/114/124']},
'VOLVO TRUCKS':{'FE':['FE','FE II'],'FH':['FH 12','FH 16, FH 16 Classic','FH II (New FH 2013)','FH, FH Classic'],'FL':['FL 6','FL I','FL II','FL III'],'FM':['FM 7','FM 9','FM 10','FM 12','FM / FMX / FMX Classic','FM II / FMX II (New FM / FMX 2013-)'],'FMX':['FMX','FMX II']}}
brands={'DAF TRUCKS':'DAF','MAN TRUCK':'MAN','MAN BUS (NEOMAN)':'MAN','MITSUBISHI FUSO (DAIMLER)':'MITSUBISHI_FUSO','NISSAN DIESEL / UD TRUCKS':'UD_TRUCKS','RENAULT TRUCKS (RVI)':'RENAULT_TRUCKS','SCANIA BUS / SCANIA-IRIZAR':'SCANIA','VOLVO TRUCKS':'VOLVO_TRUCKS'}
lookup={(b,h):brands.get(b,b)+'_'+i for b,entries in M.items() for i,heads in entries.items() for h in heads}
pdf=fitz.open(C/'mann-trucks.pdf');candidates=collections.defaultdict(list);heads=collections.defaultdict(set)
for pi in range(56,len(pdf)-1):
 p=pdf[pi]; left=48.2 if pi%2==0 else 36.9; rows=collections.defaultdict(list)
 for block in p.get_text('dict')['blocks']:
  for l in block.get('lines',[]):
   for s in l['spans']:rows[round(s['origin'][1],1)].append(s)
 brand=head=active=None
 def finish():
  global active
  if active and active['valid']:candidates[active['id']].append(active)
  active=None
 for y,spans in sorted(rows.items()):
  spans=sorted(spans,key=lambda s:s['bbox'][0]);first=spans[0];x=first['bbox'][0]-left
  if abs(x)<1.2 and 'BdCn' in first['font'] and 11.8<first['size']<12.2:
   finish();brand=first['text'].strip();head=None;continue
  if abs(x)<1.2 and 'BdCn' in first['font'] and 7.8<first['size']<8.1:
   finish();head=first['text'].strip();heads[brand].add(head);continue
  i=lookup.get((brand,head))
  if brand=='VOLVO TRUCKS' and head in ('FM / FMX / FMX Classic','FM II / FMX II (New FM / FMX 2013-)') and re.match(r'^FMX\b',first['text']):i='VOLVO_TRUCKS_FMX'
  if i not in pending:continue
  main=abs(x)<1.2 and 'Cn-Ex' in first['font'] and 5<first['size']<8
  oils=[s['text'].strip() for s in spans if abs(s['bbox'][0]-left-372.7)<1.3 and 'BdCn' in s['font']]
  airs=[s['text'].strip() for s in spans if abs(s['bbox'][0]-left-299)<1.3 and 'BdCn' in s['font']]
  if not main:
   if active and ((oils and active['category']=='Oil filter') or (airs and active['category']=='Air filter')):active['valid']=False
   continue
  finish()
  engine=' '.join(s['text'].strip() for s in spans if 90<s['bbox'][0]-left<160).strip()
  power=' '.join(s['text'].strip() for s in spans if 169<s['bbox'][0]-left<211).strip()
  date=' '.join(s['text'].strip() for s in spans if 220<s['bbox'][0]-left<253).strip()
  if not engine or not re.fullmatch(r'[A-Za-z0-9. _-]+',engine) or not re.search(r'\d',engine):continue
  if not re.fullmatch(r'\d+\s*\(\d+\)',power):continue
  m=re.fullmatch(r'(\d{2})/(\d{2})-(\d{2})/(\d{2})',date); o=re.fullmatch(r'(\d{2})/(\d{2})\s*©',date)
  if not (m or o):continue
  if len(oils)==1 and re.fullmatch(r'(?:W|HU|H|WP|WD)\s+\d[\d /-]*(?:\s*[a-z])?',oils[0]):part=oils[0];category='Oil filter'
  elif len(airs)==1 and re.fullmatch(r'C\s+\d[\d /-]*(?:\s*[a-z])?',airs[0]):part=airs[0];category='Air filter'
  else:continue
  if brand=='VOLVO TRUCKS' and head in ('FM / FMX / FMX Classic','FM II / FMX II (New FM / FMX 2013-)') and not re.match(r'^FMX?\b',first['text']):continue
  if m:a,b,c,d=map(int,m.groups())
  else:a,b=map(int,o.groups());c,d=12,26
  year=lambda t:1900+t if t>50 else 2000+t
  if not(1<=a<=12 and 1<=c<=12 and year(b)<=year(d)):continue
  active=dict(id=i,brand=brand,head=head,variant=first['text'].strip(),engine=engine,power=power,from_month=f'{year(b)}-{a:02}',to_month=f'{year(d)}-{c:02}' if m else None,part=part,category=category,page=pi+1,valid=True)
 finish()
rows=[max(rr,key=lambda r:(r['category']=='Oil filter',r['to_month'] or '',r['from_month'])) for i,rr in sorted(candidates.items())]
print('CANDIDATES',len(rows))
for r in rows:print(r)
print('VOLVO HEADS',sorted(heads['VOLVO TRUCKS']))
(C/'mann-truck-candidates.json').write_text(json.dumps(rows,indent=2))
source='mann-trucks-2024-26'
url='https://www.mann-filter.com/content/dam/mann-filter/communication-media/brochures-catalogs/mann-filter-catalog-trucks-and-buses-2024-26-interactive.pdf'
profiles=[];fitments=[]
for r in rows:
 i=r['id'];key='MANN-TRUCK-'+i+'-032';loc=f"PDF page {r['page']}; {r['brand']}; {r['head']}; {r['variant']}; {r['engine']}; {r['from_month']} to {r['to_month'] or 'open in source edition'}; {r['category']} column"
 profiles.append(dict(profile_key=key,canonical_model_id_candidate=i,model=r['head'],engine=r['engine'],market='MANN_TRUCK_CATALOGUE_MARKET_UNSPECIFIED',document_scope='Exact commercial vehicle variant, engine, power and build interval; one explicit row application',source_ids=[source],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(pdf_page=r['page'],make_as_reported=r['brand'],variant_as_reported=r['variant'],model_heading_as_reported=r['head'],power_as_reported=r['power'],build_from=r['from_month'],build_to=r['to_month'])))
 fitments.append(dict(model_id=i,profile_key=key,frame_codes=[],engine=r['engine'],variant_as_reported=r['variant'],model_heading_as_reported=r['head'],category=r['category'],brand='MANN-FILTER',manufacturer_part_number=r['part'],oe_reference=None,from_month=r['from_month'],to_month=r['to_month'],source_id=source,source_locator=loc,status='PENDING_REVIEW',production_eligible=False,commercial_data_reuse_status='NOT_ASSESSED',notes='Exact catalogue row only. Confirm VIN, market, axle/body/engine, emissions and filter quantity/part supersession before ordering. No inference across family.'))
batch=dict(batch_id='MASTER-EVIDENCE-2026-12-06-032',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Heavy-duty commercial vehicle filter applications',production_eligible=False,notes=['Open intervals refer to published edition only; no VIN-specific confirmation. Supplier commercial data reuse not cleared.'],sources={source:dict(publisher='MANN+HUMMEL / MANN-FILTER',url=url,locator='Truck and bus 2024–26 application catalogue; exact PDF page and row in each record')},profiles=profiles,fitments=fitments,images=[])
(R/'master-evidence-2026-12-06-032.json').write_text(json.dumps(batch,indent=2,ensure_ascii=False)+'\n')
