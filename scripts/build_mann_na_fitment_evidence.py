import fitz,json,re,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'enrichment/research';ix=json.loads((R/'coverage-index-825.json').read_text())
targets={'KIA_SELTOS', 'LINCOLN_MKX', 'VOLVO_XC70', 'VOLVO_XC40', 'GMC_TERRAIN', 'PEUGEOT_106', 'SUBARU_WRX', 'CHRYSLER_300', 'VOLVO_XC90', 'MINI_COUNTRYMAN', 'VOLVO_S60', 'CADILLAC_CT5', 'JEEP_COMMANDER', 'VOLVO_S90', 'FORD_BRONCO', 'JEEP_GLADIATOR', 'VOLVO_XC60', 'GMC_SIERRA', 'SUBARU_TRIBECA', 'CADILLAC_ESCALADE', 'CHEVROLET_EQUINOX', 'CHEVROLET_SILVERADO', 'VOLVO_S80', 'INFINITI_QX80', 'KIA_OPTIMA_K5', 'VOLVO_V70', 'FORD_MAVERICK', 'INFINITI_Q60', 'LINCOLN_NAUTILUS', 'MINI_PACEMAN', 'PORSCHE_718_CAYMAN', 'MERCEDES_BENZ_GLS', 'CHEVROLET_TAHOE', 'CHRYSLER_TOWN_COUNTRY', 'PORSCHE_718_BOXSTER', 'VOLVO_V90', 'GMC_ACADIA', 'FORD_ESCAPE', 'INFINITI_G', 'VOLVO_V60', 'TOYOTA_FORTUNER', 'CADILLAC_CT4', 'KIA_SOUL', 'CADILLAC_XT6', 'GMC_CANYON', 'VOLVO_S40', 'VOLVO_V40', 'CHEVROLET_TRAILBLAZER', 'LINCOLN_MKZ', 'GMC_YUKON', 'MINI_CLUBMAN', 'CHEVROLET_COLORADO', 'FORD_FUSION', 'CHEVROLET_SUBURBAN'}
pending={r['model_id']:r for r in ix['records'] if r['model_id'] in targets}
def norm(s):return re.sub('[^A-Z0-9]','',s.upper())
look=collections.defaultdict(list)
for i,r in pending.items():look[(norm(r['make']),norm(i.removeprefix(r['make']+'_')))].append(i)
manual={
 'CHEVROLET_SILVERADO':['SILVERADO 1500','SILVERADO 2500HD'],'CHEVROLET_SUBURBAN':['SUBURBAN (ALL)','SUBURBAN 2500'],'GMC_SIERRA':['SIERRA 1500','SIERRA 2500HD'],'KIA_OPTIMA_K5':['OPTIMA','K5'],'MINI_HATCH':['COOPER','COOPER S'],'MINI_CLUBMAN':['COOPER CLUBMAN','COOPER CLUBMAN S'],'MINI_COUNTRYMAN':['COOPER COUNTRYMAN','COOPER COUNTRYMAN S'],'MINI_PACEMAN':['PACEMAN','PACEMAN S'],'MINI_CONVERTIBLE':['COOPER CONVERTIBLE','COOPER S CONVERTIBLE'],'MINI_COUPE':['COOPER COUPE','COOPER COUPE S'],'MINI_ROADSTER':['COOPER ROADSTER','COOPER ROADSTER S'],
 'INFINITI_G':['G25','G35','G37'],'MERCEDES_BENZ_GLS':['GLS 450','GLS450','GLS 550','GLS550','GLS 580','GLS580'],'FORD_F_150':['F-150'],'SUBARU_WRX':['WRX','WRX STI'],'CHRYSLER_TOWN_COUNTRY':['TOWN & COUNTRY'],'CHRYSLER_GRAND_VOYAGER':['GRAND VOYAGER'],
 'PORSCHE_718_BOXSTER':['718 BOXSTER','718 BOXSTER S'],'PORSCHE_718_CAYMAN':['718 CAYMAN','718 CAYMAN S'],
 'VOLVO_CARS_S90':['S90'],'VOLVO_CARS_V60':['V60'],'VOLVO_CARS_V90':['V90']}
# Volvo source explicitly Volvo passenger cars; retain separate master IDs for separately mapped source rows, not count alias copies.
for i,heads in manual.items():
 if i in pending:
  for h in heads:look[(norm(pending[i]['make']),norm(h))].append(i)
# avoid ambiguous duplicate model IDs; prioritize VOLVO namespace before distinct modern duplicate in same make mapping
pdf=fitz.open(ROOT/'source-cache/mann-us-2024.pdf')
c=collections.defaultdict(list)
for pi in range(12,min(len(pdf),523)):
 base=63 if pi%2==0 else 33.3; # inspect actual x rather than rely on parity (pi=112 odd printed page)
 p=pdf[pi];ss=[]
 for b in p.get_text('dict')['blocks']:
  for l in b.get('lines',[]):ss+=l['spans']
 # look for model headings Arial Black at x=33 or63; choose base from 'Model/Modelo' header
 h=next((s for s in ss if s['text']=='Model/Modelo/Modèle'),None)
 if h is None:continue
 base=h['origin'][0]-54.9
 groups=collections.defaultdict(list)
 for s in ss:
  y=round(s['origin'][1],1)
  if y>118:groups[y].append(s)
 make=year=model=None;active=None
 def finish():
  global active
  if active and active['valid']:c[active['id']].append(active)
  active=None
 for y,spans in sorted(groups.items()):
  spans=sorted(spans,key=lambda s:s['origin'][0])
  m=next((s for s in spans if s['font']=='ArialNarrow-Bold' and 11.5<s['size']<12.5),None)
  if m:
   finish();make=norm(m['text'].split(' (Cont')[0].strip());year=model=None;continue
  yr=next((s for s in spans if s['font']=='ArialNarrow' and 9.5<s['size']<10.5 and re.fullmatch(r'\d{4}',s['text'])),None)
  if yr:finish();year=int(yr['text']);model=None;continue
  mh=next((s for s in spans if s['font']=='Arial-Black' and abs(s['origin'][0]-base)<2 and 8.5<s['size']<9.5),None)
  if mh:finish();model=mh['text'].strip();continue
  if not make or not year or not model:continue
  row=next((s for s in spans if abs(s['origin'][0]-base-2)<1.8 and s['font']=='ArialNarrow' and 6.5<s['size']<7.4 and re.match(r'(?:[LVHWF]\s*\d|Electric|0 0L|\d\.\d)',s['text'])),None)
  parts=[]
  for s in spans:
   x=s['origin'][0]-base;v=s['text'].strip()
   cat=next((cat for pos,cat in [(220.6,'Oil filter'),(292.6,'Engine air filter'),(364.6,'Cabin air filter'),(436.6,'Fuel filter')] if abs(x-pos)<2),None)
   if not cat or not re.fullmatch(r'(?:W|HU|H|C|CU|CUK|FP|WK|PU|P|WDK|MW)\s*\d[\d /-]*(?:\s*[a-zA-Z]{1,3})?(?:\s+KIT)?',v):continue
   # superscript footnote anywhere near the part's horizontal cell and baseline
   if any(t['size']<5.5 and abs(t['origin'][1]-y)<4.0 and s['origin'][0]-1<=t['origin'][0]<=s['bbox'][2]+6 for t in ss):continue
   parts.append((cat,v))
  if not row:
   if active and any(cat==active['category'] for cat,v in parts):active['valid']=False
   continue
  finish()
  ids=set(look.get((make,norm(model)),[]))
  if len(ids)!=1 or not parts:continue
  ident=next(iter(ids));code=' '.join(s['text'].strip() for s in spans if 164<s['origin'][0]-base<199 and s['size']>6)
  vin=' '.join(s['text'].strip() for s in spans if 200<s['origin'][0]-base<218 and s['size']>6)
  cat,part=next(((cat,v) for cat,v in parts if cat=='Oil filter'),parts[0])
  active=dict(id=ident,make=make,model=model,year=year,engine_desc=row['text'],engine=code or None,vin=vin or None,category=cat,part=part,page=pi+1,valid=True)
 finish()
res=[]
for i,rr in sorted(c.items()):
 r=max(rr,key=lambda r:(bool(r['engine']),r['year'],r['category']=='Oil filter'))
 res.append(r);print(i,r['page'],r['year'],r['model'],r['engine_desc'],r['engine'],r['vin'],r['category'],r['part'],sep=' | ')

source='mann-north-america-2024'
url='https://content21.blob.core.windows.net/web-hosting/clients/mann-hummel/estore/catalogs/2024/2024%20Mann%20Filter%20Catalog.pdf'
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-039',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='MANN-FILTER North American application catalogue; model year and engine row',production_eligible=False,notes=['Only explicitly listed source model/variant/year. US/Canada/Mexico edition; no cross-market extrapolation. Superscript-restricted cells excluded. No cross-reference claims.'],sources={source:{'publisher':'MANN+HUMMEL / MANN-FILTER','url':url,'locator':'2024 North American catalogue; PDF page, model year, model heading, engine row and component column in each record'}},profiles=[],fitments=[],images=[],maintenance=[])
for r in res:
 i=r['id'];key=f'MANN-NA-{i}-039';code=r['engine'] if r['engine']!='Hybrid' else None
 loc=f"PDF page {r['page']}; {r['make']}; model year {r['year']}; {r['model']}; {r['engine_desc']}; engine code field {r['engine'] or 'not specified'}; {r['category']} column"
 b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=r['model'],engine=code,market='NORTH_AMERICAN_CATALOGUE',document_scope='Exact model year and engine descriptor in supplier listing; no universal fitment',source_ids=[source],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims={'source_locator':loc,'model_year':r['year'],'engine_description_as_reported':r['engine_desc'],'engine_code_field_as_reported':r['engine'],'vin_code_as_reported':r['vin']}))
 b['fitments'].append(dict(model_id=i,profile_key=key,frame_codes=[],engine=code,variant_as_reported=r['model'],category=r['category'],brand='MANN-FILTER',manufacturer_part_number=r['part'],oe_reference=None,from_month=None,to_month=None,model_year=r['year'],source_id=source,source_locator=loc,status='PENDING_REVIEW',production_eligible=False,commercial_data_reuse_status='NOT_ASSESSED',notes='Catalogue row only; verify actual vehicle VIN, build date, engine and regional applicability. Model year is not production date.'))
assert {r['id'] for r in res}==targets
(R/'master-evidence-2026-12-06-039.json').write_text(json.dumps(b,indent=2,ensure_ascii=False)+'\n')
print('batch',len(b['fitments']))
