import json,urllib.request,urllib.parse,collections,re,html,concurrent.futures,pathlib,time
C=pathlib.Path('source-cache')
rows=json.loads((C/'wikidata-images.json').read_text());lookup=json.loads((C/'wikidata-labels.json').read_text())
g=collections.defaultdict(dict)
allowed={'car model','car model series','truck model','bus model','light commercial vehicle','pickup truck','vehicle model','van','mini truck'}
for r in rows:
 d={k:v['value'] for k,v in r.items()}
 if d.get('classLabel') not in allowed:continue
 ids=lookup[d['label']]
 if len(ids)!=1:continue
 i=ids[0];g[i][(d['item'],d['image'])]=d
# one unique entity/image only; exact unambiguous label. No duplicate image across separate models.
candidates={i:next(iter(v.values())) for i,v in g.items() if len(v)==1}
files=collections.defaultdict(list)
for i,r in candidates.items():
 f='File:'+urllib.parse.unquote(r['image'].split('/Special:FilePath/',1)[1]);files[f].append(i)
files={f:i[0] for f,i in files.items() if len(i)==1}
print('unique candidates',len(files),flush=True)
def get(chunk):
 url='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode({'action':'query','format':'json','formatversion':'2','prop':'imageinfo','iiprop':'url|mime|size|extmetadata','iiextmetadatafilter':'Artist|LicenseShortName|LicenseUrl|UsageTerms|AttributionRequired|Copyrighted|Restrictions|ImageDescription','titles':'|'.join(chunk)})
 req=urllib.request.Request(url,headers={'User-Agent':'VinMergeResearch/1.0 (public vehicle catalogue research; metadata only)'})
 try:
  with urllib.request.urlopen(req,timeout=50) as f:return json.load(f).get('query',{})
 except Exception as e:print('failed',str(e),flush=True);return {}
def strip(s):return html.unescape(re.sub('<[^>]+>',' ',s)).strip()
out={}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
 for n,q in enumerate(ex.map(get,[list(files)[i:i+20] for i in range(0,len(files),20)])):
  redirects={a['to']:a['from'] for a in q.get('normalized',[])}
  for p in q.get('pages',[]):
   f=p.get('title');i=files.get(f) or files.get(redirects.get(f))
   if not i or not p.get('imageinfo'):continue
   m=p['imageinfo'][0];meta={k:strip(v['value']) for k,v in m.get('extmetadata',{}).items()}
   lic=meta.get('LicenseShortName','');artist=meta.get('Artist','')
   if not re.match(r'^(CC BY(?:-SA)? [1-4]\.\d|CC0|Public domain)$',lic,re.I) or not artist or not meta.get('LicenseUrl') or meta.get('Restrictions','').strip():continue
   if m.get('mime') not in ('image/jpeg','image/png') or m.get('width',0)<600:continue
   out[i]={**candidates[i],'file_title':f,'pageid':p['pageid'],'imageinfo':{k:v for k,v in m.items() if k!='extmetadata'},'metadata':meta}
  if n%5==0:print(n,len(out),flush=True)
(C/'commons-candidates.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print('done',len(out),flush=True)
