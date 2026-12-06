import json, urllib.request, urllib.parse, time, concurrent.futures, re, pathlib, collections
root=pathlib.Path.cwd()
idx=json.loads((root/'enrichment/research/coverage-index-825.json').read_text())
def get(url,params):
 req=urllib.request.Request(url+'?'+urllib.parse.urlencode(params),headers={'User-Agent':'VinMergeResearch/1.0 (public vehicle catalogue research; metadata only)','Accept':'application/json'})
 with urllib.request.urlopen(req,timeout=40) as f:return json.load(f)
def labels(r):
 make=r['make'];model=r['model_id'][len(make)+1:]; m={'VOLVO_CARS':'Volvo','VOLVO_TRUCKS':'Volvo','MERCEDES_BENZ':'Mercedes-Benz','BMW':'BMW','BYD':'BYD','MG':'MG','MINI':'Mini','GWM':'GWM','UD_TRUCKS':'UD Trucks','MITSUBISHI_FUSO':'Mitsubishi Fuso','NISSAN_DIESEL_UD':'Nissan Diesel','ALFA_ROMEO':'Alfa Romeo','LAND_ROVER':'Land Rover','DS_AUTOMOBILES':'DS','RENAULT_TRUCKS':'Renault Trucks','FAW':'FAW','JAC':'JAC','BAIC':'BAIC','DFSK':'DFSK','JMC':'JMC','GAC':'GAC','FUSO':'Mitsubishi Fuso','MARUTI_SUZUKI':'Maruti Suzuki'}.get(make,make.replace('_',' ').title())
 a=model.replace('_',' ')
 return {m+' '+a,m+' '+a.title(),m+' '+a.replace(' ','-'),m+' '+a.title().replace(' ','-')}
lookup=collections.defaultdict(set)
for r in idx['records']:
 for l in labels(r):lookup[l].add(r['model_id'])
# Query literal English labels. Exact, globally unambiguous matches only; source class retained.
keys=list(lookup)
def query(chunk):
 q='SELECT ?label ?item ?image ?classLabel ?description WHERE { VALUES ?label { '+ ' '.join(json.dumps(x)+'@en' for x in chunk)+' } ?item rdfs:label ?label; wdt:P18 ?image; wdt:P31 ?class. OPTIONAL { ?item schema:description ?description FILTER(LANG(?description)="en") } OPTIONAL { ?class rdfs:label ?classLabel FILTER(LANG(?classLabel)="en") } }'
 try:return get('https://query.wikidata.org/sparql',{'query':q,'format':'json'})['results']['bindings']
 except Exception as e:print('query failure',str(e),flush=True);return []
allrows=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
 for k,res in enumerate(ex.map(query,[keys[i:i+45] for i in range(0,len(keys),45)])):
  allrows.extend(res)
  if k%5==0:print(k,len(allrows),flush=True)
(root/'source-cache/wikidata-images.json').write_text(json.dumps(allrows,ensure_ascii=False))
(root/'source-cache/wikidata-labels.json').write_text(json.dumps({k:sorted(v) for k,v in lookup.items()},ensure_ascii=False))
print('done',len(allrows),flush=True)
