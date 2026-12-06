#!/usr/bin/env python3
"""Search Commons for exact make/model filenames, with review-only rights metadata."""
import json, urllib.request, urllib.parse, pathlib, html, re, concurrent.futures, time
ROOT=pathlib.Path(__file__).resolve().parents[1];R=ROOT/'enrichment/research'; C=ROOT/'source-cache'
ix=json.loads((R/'coverage-index-825.json').read_text())
pending=[r for r in ix['records'] if not r['image_candidate_count']]
labels=json.loads((C/'wikidata-labels.json').read_text())
inverse={}
for label,ids in labels.items():
 if len(ids)==1:inverse.setdefault(ids[0],[]).append(label)
# Explicit alias alternatives only, avoid crossing nameplate families.
aliases={'HONDA_VEZEL_HR_V':'Honda Vezel','MAZDA_ATENZA_MAZDA6':'Mazda Atenza','MAZDA_AXELA_MAZDA3':'Mazda Axela','MAZDA_DEMIO_MAZDA2':'Mazda Demio','NISSAN_MARCH_MICRA':'Nissan March','NISSAN_NV350_CARAVAN':'Nissan NV350 Caravan','NISSAN_QASHQAI_DUALIS':'Nissan Qashqai','TOYOTA_VITZ_YARIS':'Toyota Vitz','MITSUBISHI_PAJERO_MONTERO':'Mitsubishi Pajero','MITSUBISHI_RVR_ASX':'Mitsubishi RVR','MITSUBISHI_TRITON_L200':'Mitsubishi Triton','TOYOTA_4RUNNER_SURF':'Toyota 4Runner','SUZUKI_DZIRE_SWIFT_DZIRE':'Suzuki Dzire','SUZUKI_GRAND_VITARA_ESCUDO':'Suzuki Grand Vitara','KIA_CERATO_FORTE':'Kia Cerato','KIA_OPTIMA_K5':'Kia Optima','HYUNDAI_ELANTRA_AVANTE':'Hyundai Elantra','HYUNDAI_H_1_GRAND_STAREX':'Hyundai Grand Starex','ISUZU_N_SERIES_ELF':'Isuzu Elf'}
def norm(s):return re.sub(r'[^a-z0-9]+',' ',s.lower()).strip()
def strip(s):return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',s))).strip()
def search(r):
 i=r['model_id']; ls=inverse.get(i,[])
 if not ls:return i,None,'no unique search label'
 name=aliases.get(i,ls[0]); name=re.sub(r'\b([A-Z]) (\d+)\b',r'\1\2',name)
 # Search phrase exactly; retain query, source metadata and actual title.
 q={'action':'query','format':'json','formatversion':'2','generator':'search','gsrsearch':f'intitle:"{name}" filetype:bitmap','gsrnamespace':6,'gsrlimit':12,'prop':'imageinfo','iiprop':'url|mime|size|extmetadata','iiextmetadatafilter':'Artist|LicenseShortName|LicenseUrl|UsageTerms|AttributionRequired|Copyrighted|Restrictions|ImageDescription'}
 url='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(q)
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'VinMergeResearch/1.0 (public vehicle catalogue research; metadata only)'})
  with urllib.request.urlopen(req,timeout=22) as f:d=json.load(f)
 except Exception as e:return i,None,str(e)
 hits=[]
 for p in d.get('query',{}).get('pages',[]):
  t=p.get('title',''); n=norm(t)
  if ' '+norm(name)+' ' not in ' '+n+' ':continue
  if re.search(r'\b(logo|badge|interior|dashboard|engine|model car|diecast|toy|scale model|brochure|advertisement|rendering|concept|wreck|crash|prototype|wheel|rearview|headlight|taillight|chassis|diagram)\b',n):continue
  if not p.get('imageinfo'):continue
  v=p['imageinfo'][0]; m={k:strip(z['value']) for k,z in v.get('extmetadata',{}).items()}
  if not re.match(r'^(CC BY(?:-SA)? [1-4]\.\d|CC0|Public domain)$',m.get('LicenseShortName',''),re.I) or not m.get('Artist') or not m.get('LicenseUrl') or m.get('Restrictions'):continue
  if v.get('mime') not in ('image/jpeg','image/png') or v.get('width',0)<800 or v.get('height',0)<500:continue
  hits.append((0 if 'front' in n.split() else 1,p.get('index',999),p,v,m))
 if not hits:return i,None,'no qualifying exact title'
 _,_,p,v,m=min(hits,key=lambda h:h[:2]);return i,dict(search_label=name,file_title=p['title'],pageid=p['pageid'],imageinfo={k:z for k,z in v.items() if k!='extmetadata'},metadata=m),None
outpath=C/'commons-title-candidates.json';out=json.loads(outpath.read_text()) if outpath.exists() else {};errpath=C/'commons-title-attempts.json';errors=json.loads(errpath.read_text()) if errpath.exists() else {}
# Bounded request groups. Pause immediately on HTTP 429 and allow a later
# invocation (after provider cooldown) to retry temporary errors.
targets=[x for x in pending if x['model_id'] not in out and
         (x['model_id'] not in errors or "429" in errors[x['model_id']] or "timed out" in errors[x['model_id']])]
for off in range(0,len(targets),3):
    throttled=False
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        for i,r,e in ex.map(search,targets[off:off+3]):
            if r:
                out[i]=r
                errors.pop(i,None)
            else:
                errors[i]=e
                if "429" in (e or ""):throttled=True
            outpath.write_text(json.dumps(out,ensure_ascii=False,indent=2));errpath.write_text(json.dumps(errors,ensure_ascii=False,indent=2))
            print(i,'candidate' if r else e,'totals',len(out),len(errors),flush=True)
    if throttled:
        print("Paused on provider rate limit. Do not retry until cooldown.",flush=True)
        break
    time.sleep(2)
