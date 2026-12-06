#!/usr/bin/env python3
"""Read explicit oil filter rows in 2024–26 MANN passenger/light commercial catalogue.
Uses PDF coordinate alignment, not guessed compatibility. Only unambiguous single
oil filter rows with exact model heading / explicit alias, engine and dates.
"""
import json,re,collections,fitz
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'enrichment/research';C=ROOT/'source-cache'
ix=json.loads((R/'coverage-index-825.json').read_text())
pending={r['model_id']:r for r in ix['records'] if not r['fitment_evidence_count']}
def norm(s):return re.sub(r'[^A-Z0-9]','',s.upper())
# Only explicit manufacturer label normalization plus exact model heading.
makes={norm(r['make']):r['make'] for r in ix['records']}
makes.update({'MERCEDESBENZ': 'MERCEDES_BENZ','VOLVO':'VOLVO_CARS','LANDROVER':'LAND_ROVER','VW':'VOLKSWAGEN','VWVOLKSWAGEN':'VOLKSWAGEN','MGROVER':'MG','SSANGYONG':'SSANGYONG'})
lookup=collections.defaultdict(set)
for i,r in pending.items():
 m=r['make'];lookup[m,norm(i[len(m)+1:])].add(i)
# source headings with well-known explicit family alias; no broad prefix
for i,r in pending.items():
 m=r['make']; suffix=i[len(m)+1:]
 if m=='BMW' and suffix in ('1_SERIES','2_SERIES','3_SERIES','4_SERIES','5_SERIES','6_SERIES','7_SERIES','8_SERIES'):lookup[m,suffix[0]].add(i)
# Audited model-family heading spellings from PDF, including explicit regional aliases.
manual={
'ALFA_ROMEO_156':['156 / 156 Sportwagon'],'ALFA_ROMEO_159':['159 / 159 Sportwagon'],
'AUDI_A3':['A3 + Cabriolet (8P)','A3 + Cabriolet (8VA/8VS/8V7)'],'AUDI_A4':['A4 + Cabriolet (8E/8H, B6+B7)'],'AUDI_A5':['A5 + A5 Cabriolet + Sportback (F5)','A5 + Cabriolet (8T, 8F)'],'AUDI_TT':['TT / TTS / TTRS II (8J)','TT / TTS / TTRS III (FV)'],
'CITROEN_JUMPER_RELAY':['Jumper II (Relay II)','Jumper III (Relay III)'],'CITROEN_JUMPY_DISPATCH':['Jumpy I (Dispatch I)','Jumpy II (Dispatch II)','Jumpy III (Dispatch III) K0'],
'CHERY_TIGGO_4':['TIGGO 5x (Tiggo 4)'],'CHERY_TIGGO_7':['Tiggo 7 / Tiggo 7 Plus / Pro'],
'CHRYSLER_PT_CRUISER':['PT Cruiser / PT Cruiser Cabrio'],
'FIAT_500':['500 / Nuova 500 (150)'],'FIAT_DUCATO':['Ducato 2002 (244)','Ducato 2007 (250/251/252/254/290)'],'FIAT_TIPO':['Tipo / Egea (356)'],
'FORD_FIESTA':['Fiesta V / Fiesta Mk VI','Fiesta VI / Fiesta Mk VII','Fiesta VII / Fiesta Mk VIII'],'FORD_FUSION':['Fusion / Fusion Plus'],'FORD_TRANSIT':['Transit 2000','Transit 2007','Transit 2014'],'FORD_TRANSIT_CUSTOM':['Transit Custom 2012'],
'HYUNDAI_I30':['i30 + i30 cw (FD)','i30 + i30 cw (PD, PDE)','i30 + i30cw (GD)'],
'HYUNDAI_H_1_GRAND_STAREX':['H-1/H-1 Starex / H 200/ i800 / iLoad / Satellite'],'HYUNDAI_ELANTRA_AVANTE':['Elantra','Elantra III (MD)','Elantra VII'],
'INFINITI_QX60':['QX60 / JX (L50)'],'JAGUAR_XJ':['XJ / XJR (X350)','XJ / XJR (X351)'],
'LAND_ROVER_DISCOVERY':['Discovery 2','Discovery 3 / LR3','Discovery 4 / LR4','Discovery 5 / LR5'],
'MERCEDES_BENZ_V_CLASS':['V-Klasse II (447)'],'MITSUBISHI_TRITON_L200':['L 200'],'NISSAN_HARDBODY':['Navara / Hardbody (D22)'],
'OPEL_ASTRA':['Astra G / Astra G Cabrio/Coupé','Astra H / Astra H GTC/TwinTop','Astra J / Astra J GTC','Astra K','Astra L'],'OPEL_COMBO':['Combo B','Combo D (X12)','Combo E (X19)'],'OPEL_CORSA':['Corsa-C','Corsa-D','Corsa-E','Corsa-F'],'OPEL_GRANDLAND':['Grandland X'],'OPEL_MOVANO':['Movano A','Movano B','Movano C'],'OPEL_MOKKA':['Mokka B','Mokka X'],'OPEL_VECTRA':['Vectra-C'],'OPEL_ZAFIRA':['Zafira A','Zafira B','Zafira Tourer / Zafira C'],
'PEUGEOT_406':['406 + 406 Coupé'],'PEUGEOT_407':['407 + 407 Coupé'],
'SSANGYONG_ACTYON':['Actyon / Actyon Sports'],'SSANGYONG_MUSSO':['Musso / Musso Sports Pickup'],'SSANGYONG_RODIUS_STAVIC':['Rodius II / Turismo / Stavic'],
'SUBARU_TRIBECA':['Tribeca B9'],
'TOYOTA_INNOVA':['Kijang Innova / Condor (TGN4, KUN4)'],
'VAUXHALL_ASTRA':['Astra Mk IV','Astra Mk V','Astra Mk VI / GTC Mk VI','Astra Mk VII','Astra Mk VIII'],'VAUXHALL_CORSA':['Corsa Mk II','Corsa Mk III','Corsa Mk IV','Corsa Mk V'],'VAUXHALL_GRANDLAND':['Grandland X'],'VAUXHALL_MOKKA':['Mokka MK II','Mokka X'],'VAUXHALL_ZAFIRA':['Zafira Mk I','Zafira Mk II','Zafira Mk III / Tourer'],
'VOLKSWAGEN_CRAFTER':['Crafter 30, 35, 50 (2E/2F)','Crafter II 30, 35 (SY, SZ, UZ)'],'VOLKSWAGEN_GOLF':['Golf V / Golf Plus (1K1, 1K5, AJ5, 5M1, 521)','Golf VI/Cabrio VI (5K1/5,AJ5)'],'VOLKSWAGEN_PASSAT':['Passat B5.5 (3B3/3B6)','Passat B8 (3G2, 3G5)'],'VOLKSWAGEN_T_ROC':['T-Roc / T-Roc Cabrio (A1)'],'VOLKSWAGEN_TRANSPORTER_T6':['Transporter/Bus (T6)'],'VOLKSWAGEN_TRANSPORTER':['Transporter/Bus (T5)','Transporter/Bus (T7)']
}
for i,heads in manual.items():
 if i in pending:
  for h in heads:lookup[pending[i]['make'],norm(h)].add(i)
def namekeys(s):
 base=re.sub(r'\s*\([^)]*\)\s*',' ',s).strip()
 # Exact name or explicit generation suffix. Do not drop model descriptors.
 base2=re.sub(r'\s+(?:I|II|III|IV|V|VI|VII|VIII|IX|X)$','',base,flags=re.I)
 return {norm(s),norm(base),norm(base2)}
pdf=fitz.open(C/'mann-2024-26.pdf'); candidates=collections.defaultdict(list); headings=collections.defaultdict(set)
for pi in range(56,511):
 p=pdf[pi]; left=48.2 if pi%2==0 else 36.9; rows=collections.defaultdict(list)
 for b in p.get_text('dict')['blocks']:
  for l in b.get('lines',[]):
   for s in l['spans']:
    y=round(s['origin'][1],1);rows[y].append(s)
 brand=None;head=None;active=None
 def finish():
  global active
  if active and active['valid']:candidates[active['id']].append(active)
  active=None
 for y,spans in sorted(rows.items()):
  spans=sorted(spans,key=lambda s:s['bbox'][0]); first=spans[0];x=first['bbox'][0]-left
  if abs(x)<1.2 and 'BdCn' in first['font'] and 11.8<first['size']<12.2:
   finish();brand=makes.get(norm(first['text']));head=None;continue
  if abs(x)<1.2 and 'BdCn' in first['font'] and 7.8<first['size']<8.1:
   finish();head=first['text'].strip()
   if brand:headings[brand].add(head)
   continue
  if not brand or not head:continue
  # Main data row has exact start x, regular face, and date/power columns.
  is_main=abs(x)<1.2 and 'Cn-Ex' in first['font'] and 5<first['size']<8
  oils=[s['text'].strip() for s in spans if abs(s['bbox'][0]-left-372.7)<1.3 and 'BdCn' in s['font']]
  if not is_main:
   # Any further oil option or restriction associated with previous row invalidates it.
   if oils and active:active['valid']=False
   continue
  finish()
  ids=set().union(*(lookup.get((brand,k),set()) for k in namekeys(head)))
  if len(ids)!=1 or head=='206+':continue
  engine=' '.join(s['text'].strip() for s in spans if 90<s['bbox'][0]-left<160).strip()
  power=' '.join(s['text'].strip() for s in spans if 169<s['bbox'][0]-left<211).strip()
  date=' '.join(s['text'].strip() for s in spans if 220<s['bbox'][0]-left<253).strip()
  if not engine or ',' in engine or '/' in engine or not re.fullmatch(r'[A-Za-z0-9. _-]+',engine):continue
  if not re.fullmatch(r'\d+\s*\(\d+\)',power):continue
  # In this PDF Dingbats © after a month is the open-ended right arrow.
  # Closed ranges preferred; open-ended rows are limited to catalogue edition.
  m=re.fullmatch(r'(\d{2})/(\d{2})-(\d{2})/(\d{2})',date)
  opened=re.fullmatch(r'(\d{2})/(\d{2})\s*©',date)
  if (not m and not opened) or len(oils)!=1:continue
  if m:a,b,c,d=map(int,m.groups())
  else:a,b=map(int,opened.groups());c,d=12,26
  def year(t):return 1900+t if t>50 else 2000+t
  if not(1<=a<=12 and 1<=c<=12 and year(b)<=year(d)):continue
  oil=oils[0]
  if not re.fullmatch(r'(?:W|HU|H|WP|WD)\s+\d[\d /-]*(?:\s*[a-z])?',oil):continue
  ident=next(iter(ids))
  if (ident,engine) in {('CADILLAC_CTS','Y26SE'),('HYUNDAI_PORTER','DC4B'),('HYUNDAI_SONATA','G4KC'),('JEEP_WRANGLER','P00')}:continue
  active=dict(id=ident,head=head,variant=first['text'].strip(),engine=engine,power=power,from_month=f'{year(b)}-{a:02}',to_month=f'{year(d)}-{c:02}' if m else None,part=oil,page=pi+1,valid=True)
 finish()
# Print all exact source mapping candidates for review, newest closed range first.
rows=[]
for i,rr in sorted(candidates.items()):
 r=max(rr,key=lambda r:(r['to_month'] is not None,r['to_month'] or '',r['from_month'])); rows.append(r)
print('candidates',len(rows))
for r in rows:print(r['id'],r['head'],'|',r['variant'],'|',r['engine'],r['from_month'],r['to_month'],r['part'],r['page'])
(C/'mann-candidates.json').write_text(json.dumps(rows,indent=2))
(C/'mann-headings.json').write_text(json.dumps({k:sorted(v) for k,v in headings.items()},indent=2))
# Reject generic manufacturer marker or ambiguous nameplate / engine shorthand.
excluded={'PEUGEOT_4007','FORD_MAVERICK','JEEP_COMMANDER'}
rows=[r for r in rows if r['id'] not in excluded]
source='mann-2024-26-pdf'
url='https://www.mann-filter.com/content/dam/mann-filter/communication-media/brochures-catalogs/mann-filter-catalog-cars-transporters-2024-26-interactive.pdf'
profiles=[];fitments=[]
for r in rows:
 i=r['id'];key='MANN-'+i+'-029'
 locator=f"PDF page {r['page']}; {r['head']}; {r['variant']}; {r['engine']}; {r['from_month']} to {r['to_month'] or 'open in catalogue edition'}; oil-filter column"
 profiles.append(dict(profile_key=key,canonical_model_id_candidate=i,model=r['head'],engine=r['engine'],market='MANN_CATALOGUE_APPLICATION_MARKET_UNSPECIFIED',document_scope='Exact catalogue family, variant, engine, kW/HP and interval; one unambiguous oil-filter column',source_ids=[source],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(pdf_page=r['page'],variant_as_reported=r['variant'],model_heading_as_reported=r['head'],engine_as_reported=r['engine'],power_as_reported=r['power'],build_from=r['from_month'],build_to=r['to_month'],catalogue_edition='2024–2026')))
 fitments.append(dict(model_id=i,profile_key=key,frame_codes=[],engine=r['engine'],variant_as_reported=r['variant'],model_heading_as_reported=r['head'],category='Oil filter',brand='MANN-FILTER',manufacturer_part_number=r['part'],oe_reference=None,from_month=r['from_month'],to_month=r['to_month'],source_id=source,source_locator=locator,status='PENDING_REVIEW',production_eligible=False,commercial_data_reuse_status='NOT_ASSESSED',notes='Catalogue oil-filter cell only; frame/market and VIN must be verified, including production date and OE supersession. Open dates are not confirmation beyond this edition.'))
batch=dict(batch_id='MASTER-EVIDENCE-2026-12-06-029',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='MANN-FILTER passenger/light commercial catalogue oil-filter application sample',production_eligible=False,notes=['One exact application per previously uncovered canonical ID; catalogue nameplate variants are not universal. Original catalogue copyright and data reuse terms are not cleared. Exact original heading, engine, variant and dates retained; frame codes not inferred from parentheses or abbreviations.'],sources={source:dict(publisher='MANN+HUMMEL / MANN-FILTER',url=url,locator='2024–2026 passenger cars and transporters application list, PDF page and model/variant/engine/interval in each row')},profiles=profiles,fitments=fitments,images=[])
(R/'master-evidence-2026-12-06-029.json').write_text(json.dumps(batch,ensure_ascii=False,indent=2)+'\n')
print('batch',len(fitments))
