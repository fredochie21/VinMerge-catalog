#!/usr/bin/env python3
"""Review-only evidence from explicit model names in official France/Japan data.
Inputs are source snapshots fetched from the URLs below; never infer VIN/fitment."""
import pandas as pd, json, zipfile, hashlib, re, unicodedata, argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; R=ROOT/'enrichment/research'
def norm(x):return re.sub('[^A-Z0-9]','',unicodedata.normalize('NFKD',str(x)).upper())
def clean(x):return None if pd.isna(x) or not str(x).strip() else str(x).strip()
def numeric(x):
 try:return float(str(x).replace(',','.')) if pd.notna(x) else None
 except ValueError:return None
def main():
 p=argparse.ArgumentParser();p.add_argument('--cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 ix=json.loads((R/'coverage-index-825.json').read_text()); target={r['model_id']:r for r in ix['records'] if not r['documented_configuration_count']}; keys={}
 for ident in target:keys.setdefault(norm(ident),[]).append(ident)
 result={};sources={}
 def source(id,filename,publisher,url,locator,license=None):
  f=a.cache/filename;sources[id]=dict(publisher=publisher,url=url,locator=locator,snapshot_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),license=license)
 def add(ident,market,model,engine,sid,claims):
  if ident not in target or ident in result:return
  result[ident]=dict(profile_key=market+'-'+ident+'-REG008',canonical_model_id_candidate=ident,market=market,document_scope='Named source configuration only; publication snapshot, not build date',model=model,engine=engine,source_ids=[sid],claims=claims,scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None)
 # France current data: labels must match full make and model; skip ambiguous duplicate IDs.
 source('fr-ademe-current','ademe-current.csv','ADEME','https://data.ademe.fr/data-fair/api/v1/datasets/ademe-car-labelling/raw','Source CSV, current snapshot as retrieved 2026-12-06; data portal: https://www.data.gouv.fr/datasets/ademe-car-labelling','Licence Ouverte 2.0')
 d=pd.read_csv(a.cache/'ademe-current.csv',sep=';',encoding='utf-8-sig')
 for n,row in d.iterrows():
  ids=keys.get(norm(row['Marque'])+norm(row['Modèle']),[])
  if len(ids)!=1:continue
  ident=ids[0];fuel=clean(row['Energie']);desc=clean(row['Description Commerciale'])
  if ident=='MG_ZS' and (fuel is None or 'ELEC' in norm(fuel)):continue
  if not fuel or not desc or (numeric(row['Puissance maximale']) is None and numeric(row['Puissance nominale électrique']) is None):continue
  add(ident,'FR',desc,None,'fr-ademe-current',dict(source_row_1_based=int(n)+2,source_make=clean(row['Marque']),source_model=clean(row['Modèle']),source_description=desc,fuel_as_reported=fuel,displacement_cc=numeric(row['Cylindrée']),power_kw=numeric(row['Puissance maximale']),nominal_electric_power_kw=numeric(row['Puissance nominale électrique']),transmission_as_reported=clean(row['Type de boite']),gear_count=numeric(row['Nombre rapports']),body_type_as_reported=clean(row['Carrosserie']),notes='No engine code, exact vehicle year, approval number or fitment inferred.'))
 source('fr-ademe-2015','ademe-2015.zip','ADEME / UTAC','https://static.data.gouv.fr/resources/emissions-de-co2-et-de-polluants-des-vehicules-commercialises-en-france/20151015-121340/fic_etiq_edition_40-mars-2015.zip','2015 edition; data portal https://www.data.gouv.fr/datasets/emissions-de-co2-et-de-polluants-des-vehicules-commercialises-en-france','Licence Ouverte')
 with zipfile.ZipFile(a.cache/'ademe-2015.zip') as z:
  name=z.namelist()[0]; d=pd.read_csv(z.open(name),sep=';',encoding='latin1',low_memory=False)
 for n,row in d.iterrows():
  ids=keys.get(norm(row['lib_mrq_doss'])+norm(row['lib_mod_doss']),[])
  if len(ids)!=1:continue
  desc=clean(row['dscom']);tvv=clean(row['tvv']);cnit=clean(row['cnit'])
  if not (desc and tvv and cnit and clean(row['energ'])):continue
  if ids[0]=='FIAT_FIORINO' and not norm(desc).startswith('FIORINO'):continue
  add(ids[0],'FR',desc,None,'fr-ademe-2015',dict(source_member=name,source_row_1_based=int(n)+2,source_make=clean(row['lib_mrq_doss']),source_model=clean(row['lib_mod_doss']),source_description=desc,french_cnit=cnit,type_variant_version=tvv,fuel_code_as_reported=clean(row['energ']),power_kw=numeric(row['puiss_max']),transmission_as_reported=clean(row['typ_boite_nb_rapp']),source_update_label=clean(row['date_maj']),notes='TVV and CNIT are as reported; not inferred chassis/VIN prefixes. No engine code or year inferred.'))
 # Commercial names explicitly present in source. Exclude unlabelled rows, and separate alias decisions.
 jp={('Fuso','ふそうファイター'):'FUSO_FIGHTER',('Fuso','ふそうキャンター'):'FUSO_CANTER',('Fuso','ふそうローザ'):'FUSO_ROSA',('Hino','日野デュトロ'):'HINO_300_DUTRO',('Hino','日野レンジャー'):'HINO_500_RANGER',('Hino','日野プロフィア'):'HINO_700_PROFIA',('Hino','日野リエッセＩＩ'):'HINO_LIESSE',('Isuzu','ギガ'):'ISUZU_GIGA',('Mazda','タイタン'):'MAZDA_TITAN',('Toyota','ダイナ'):'TOYOTA_DYNA',('Toyota','トヨタコースター'):'TOYOTA_COASTER',('UD','カゼット'):'UD_TRUCKS_KAZET',('UD','コンドル'):'UD_TRUCKS_CONDOR',('Volvo','FH'):'VOLVO_TRUCKS_FH'}
 for f,u,sid in [('jp-truck25.xlsx','10.1.truck_jh25.xlsx','mlit-2026-heavy-trucks'),('jp-bus25.xlsx','9.1.bus_jh25.xlsx','mlit-2026-heavy-buses')]:
  source(sid,f,'Japan MLIT','https://www.mlit.go.jp/jidosha/content/'+u,'March 2026 annual type-approval table; JH25; worksheet & row below')
  x=pd.ExcelFile(a.cache/f)
  for sheet in x.sheet_names:
   d=pd.read_excel(x,sheet_name=sheet,header=None)
   for n,row in d.iterrows():
    ident=jp.get((sheet,clean(row.iloc[2]))); code=clean(row.iloc[3]);engine=clean(row.iloc[4])
    if not ident or not code or not re.fullmatch(r'[A-Z0-9]{2,4}-[A-Z0-9]+',code) or not engine or numeric(row.iloc[5]) is None:continue
    add(ident,'JP',clean(row.iloc[2]),engine,sid,dict(source_sheet=sheet,source_row_1_based=int(n)+1,manufacturer_type_approval_code=code,engine_code_as_reported=engine,displacement_l=numeric(row.iloc[5]),power_kw=numeric(row.iloc[7]),transmission_as_reported=clean(row.iloc[8]),gross_vehicle_weight_kg=numeric(row.iloc[10]),notes='Approval code is not a verified chassis prefix. Nameplate alias candidates stay separate; no regional interchange.'))
 out=dict(batch_id='MASTER-EVIDENCE-2026-12-06-008',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='French official current and historical passenger vehicle configurations and Japanese commercial type-approval records',production_eligible=False,notes=['Exact normalized make/model or explicitly reviewed source label; no fuzzy matching.','No fitment or imagery implied; review required.'],sources=sources,profiles=[result[k] for k in sorted(result)],fitments=[],images=[])
 a.output.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n');print('new',len(result),'FR',sum(p['market']=='FR' for p in result.values()),'JP',sum(p['market']=='JP' for p in result.values()))
if __name__=='__main__':main()
