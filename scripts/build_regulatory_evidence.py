#!/usr/bin/env python3
"""Create review-only source evidence from locally downloaded official regulatory snapshots.
No fuzzy or prefix-only model matching; do not use these profiles as VIN decodes or fitments.
Requires pandas, xlrd, openpyxl. See regulatory-source-manifest.json for input URLs and hashes.
"""
import argparse, hashlib, json, re, unicodedata
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
RESEARCH=ROOT/'enrichment/research'
def norm(x):
    return re.sub(r'[^0-9A-Z\u3040-\u30ff\u3400-\u9fff]','',unicodedata.normalize('NFKC', str(x)).upper())
def clean(x):
    return None if pd.isna(x) or str(x).strip() in ('','―','-','—','－','nan') else str(x).strip()
def num(x):
    try:
        return float(x) if pd.notna(x) else None
    except (ValueError,TypeError):return None
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8'))
# Explicit source labels; no inference from similar names or platform relationships.
JP_LABELS={
'スズキ':{'イグニス':'SUZUKI_IGNIS','ソリオ':'SUZUKI_SOLIO','ジムニー':'SUZUKI_JIMNY','エスクード':'SUZUKI_GRAND_VITARA_ESCUDO','アルト':'SUZUKI_ALTO','ワゴンＲ':'SUZUKI_WAGON_R','スペーシア':'SUZUKI_SPACIA','ハスラー':'SUZUKI_HUSTLER','エブリイ':'SUZUKI_EVERY','キャリイ':'SUZUKI_CARRY','フロンクス':'SUZUKI_FRONX'},
'スバル':{'BRZ':'SUBARU_BRZ','WRX':'SUBARU_WRX','レガシィ':'SUBARU_LEGACY','レヴォーグ':'SUBARU_LEVORG','サンバー':'SUBARU_SAMBAR','サンバー*':'SUBARU_SAMBAR'},
'ダイハツ':{'ミラ':'DAIHATSU_MIRA','ムーヴ':'DAIHATSU_MOVE','タント':'DAIHATSU_TANTO','ウェイク':'DAIHATSU_WAKE','コペン':'DAIHATSU_COPEN','アトレーワゴン':'DAIHATSU_ATRAI','ハイゼット':'DAIHATSU_HIJET','ハイゼットトラック':'DAIHATSU_HIJET','Gran Max':'DAIHATSU_GRAN_MAX'},
'トヨタ':{'プリウス':'TOYOTA_PRIUS','カムリ':'TOYOTA_CAMRY','カローラ':'TOYOTA_COROLLA','クラウン':'TOYOTA_CROWN','ラクティス':'TOYOTA_RACTIS','オーリス':'TOYOTA_AURIS','ウィッシュ':'TOYOTA_WISH','ラッシュ':'TOYOTA_RUSH','マークＸ':'TOYOTA_MARK_X','ＦＪクルーザー':'TOYOTA_FJ_CRUISER','Ｃ－ＨＲ':'TOYOTA_C_HR','アルファード':'TOYOTA_ALPHARD','ハイエース':'TOYOTA_HIACE','ダイナ':'TOYOTA_DYNA','ヴェルファイア':'TOYOTA_VELLFIRE','ノア':'TOYOTA_NOAH','ヴォクシー':'TOYOTA_VOXY'},
'ニッサン':{'キューブ':'NISSAN_CUBE','スカイライン':'NISSAN_SKYLINE','フーガ':'NISSAN_FUGA','ウィングロード':'NISSAN_WINGROAD','シルフィ':'NISSAN_SYLPHY','ティアナ':'NISSAN_TEANA','エルグランド':'NISSAN_ELGRAND','NV350 キャラバン':'NISSAN_NV350_CARAVAN','キャラバン':'NISSAN_CARAVAN','ＡＤ':'NISSAN_AD','バネット':'NISSAN_VANETTE','キックス':'NISSAN_KICKS','マーチ':'NISSAN_MARCH_MICRA','ラティオ':'NISSAN_LATIO'},
'ホンダ':{'ＧＲＡＣＥ':'HONDA_GRACE','ＳＨＵＴＴＬＥ':'HONDA_SHUTTLE','アコード　ハイブリッド':'HONDA_ACCORD','アコード':'HONDA_ACCORD','ＶＥＺＥＬ':'HONDA_VEZEL_HR_V','ＣＲ－Ｚ':'HONDA_CR_Z','ステップワゴン':'HONDA_STEPWGN','ＣＲ－Ｖ':'HONDA_CR_V','オデッセイ':'HONDA_ODYSSEY','シビック':'HONDA_CIVIC','Ｎ－ＷＧＮ':'HONDA_N_WGN','Ｎ－ＯＮＥ':'HONDA_N_ONE','Ｎ－ＢＯＸ':'HONDA_N_BOX','アクティ':'HONDA_ACTY'},
'マツダ':{'プレマシー':'MAZDA_PREMACY','ビアンテ':'MAZDA_BIANTE','ＭＰＶ':'MAZDA_MPV','ＣＸ－３０':'MAZDA_CX_30','ＣＸ－８':'MAZDA_CX_8','キャロル':'MAZDA_CAROL','ファミリアバン':'MAZDA_FAMILIA','ボンゴ':'MAZDA_BONGO'},
'三菱':{'ギャラン':'MITSUBISHI_GALANT','エクリプス クロス':'MITSUBISHI_ECLIPSE_CROSS','ミラージュ':'MITSUBISHI_MIRAGE'},
'レクサス':{'CT200h':'LEXUS_CT','IS300h':'LEXUS_IS','RC300h':'LEXUS_RC','GS300h':'LEXUS_GS','NX300h':'LEXUS_NX','RX450h':'LEXUS_RX','LS460':'LEXUS_LS','LX570':'LEXUS_LX','ＬＭ３５０ｈ':'LEXUS_LM','ES300h':'LEXUS_ES','UX250h':'LEXUS_UX','LC500h':'LEXUS_LC'},
'いすゞ':{'エルフ':'ISUZU_ELF'},
}
SHEETS={'Suzuki':'スズキ','Subaru':'スバル','Daihatsu':'ダイハツ','Toyota':'トヨタ','Nissan':'ニッサン','Nissan MT':'ニッサン','ニッサンMT':'ニッサン','Honda':'ホンダ','HONDA':'ホンダ','SUZUKI':'スズキ','TOYOTA':'トヨタ','Mazda':'マツダ','Mitsubishi':'三菱','Lexus':'レクサス','Isuzu':'いすゞ'}
# Imported JP models: deliberately narrow, explicit patterns for named variants.
IMPORT_PATTERNS={
 'AUDI':{'AUDI_A1':r'^A1(?=\s|/)','AUDI_Q2':r'^Q2\s'},
 'VOLKSWAGEN':{'VOLKSWAGEN_POLO':r'^Polo(?:\s|$)','VOLKSWAGEN_T_CROSS':r'^T-Cross(?:\s|$)','VOLKSWAGEN_T_ROC':r'^T-Roc(?:\s|$)','VOLKSWAGEN_GOLF':r'^Golf (?:eTSI|TSI|TDI|GTI)','VOLKSWAGEN_TOURAN':r'^Golf Touran\s','VOLKSWAGEN_SHARAN':r'^Sharan\s'},
 'CITROEN':{'CITROEN_C3':r'^C3\s*$','CITROEN_C4':r'^C4\s*$','CITROEN_C3_AIRCROSS':r'^C3\s*エアクロス','CITROEN_C5_AIRCROSS':r'^C5\s*エアクロス','CITROEN_BERLINGO':r'^ベルランゴ$'},
 'PEUGEOT':{'PEUGEOT_'+str(n):rf'^{n}(?:\.0)?$' for n in (208,2008,308,3008,508,5008)},
 'LAND_ROVER':{'LAND_ROVER_RANGE_ROVER_EVOQUE':r'^レンジローバー(?:イヴォーク|Evoque)\s*$','LAND_ROVER_RANGE_ROVER_VELAR':r'^レンジローバーベラール\s*（'},
 'RENAULT':{'RENAULT_CLIO':r'^ルーテシア$','RENAULT_CAPTUR':r'^キャプチャー$','RENAULT_KANGOO':r'^カングー$'},
 'MERCEDES_BENZ':{'MERCEDES_BENZ_B_CLASS':r'^B(?:180|200d|250)(?:\s|$)','MERCEDES_BENZ_GLB':r'^GLB(?:180|200d|250)(?:\s|$)','MERCEDES_BENZ_CLA':r'^CLA(?:180|200d|250)(?:\s|$)','MERCEDES_BENZ_CLS':r'^CLS450(?:\s|$)','MERCEDES_BENZ_GLA':r'^GLA180(?:\s|$)','MERCEDES_BENZ_GLC':r'^GLC300(?:\s|$)','MERCEDES_BENZ_GLE':r'^GLE450(?:\s|$)','MERCEDES_BENZ_GLS':r'^GLS580(?:\s|$)'},
 'PORSCHE':{'PORSCHE_718_BOXSTER':r'^718 Boxster$','PORSCHE_718_CAYMAN':r'^718 Cayman$'},
 'VOLVO':{'VOLVO_'+m:rf'^ボルボ{m}$' for m in ('V40','S60','V60','V90','XC40','XC60','XC90')},
 'MINI':{'MINI_HATCH':r'^MINI (?:One|Cooper|Cooper S)(?: 5 Door)?$','MINI_CLUBMAN':r'^MINI (?:One|Cooper) Clubman$','MINI_CONVERTIBLE':r'^MINI クーパ- コンバーチブル$'},
}
IMPORT_SHEETS={'audi':'AUDI','Audi':'AUDI','フォルクスワーゲン':'VOLKSWAGEN','Volkswagen':'VOLKSWAGEN','Citroen':'CITROEN','シトロエン':'CITROEN','Peugeot':'PEUGEOT','プジョー':'PEUGEOT','Land Rover':'LAND_ROVER','ランドローバー':'LAND_ROVER','ルノー':'RENAULT','Mercedes Benz':'MERCEDES_BENZ','メルセデスベンツ':'MERCEDES_BENZ','Porsche':'PORSCHE','ポルシェ':'PORSCHE','Volvo':'VOLVO','ボルボ':'VOLVO','BMW':'MINI','Renault':'RENAULT','Mercedes-Benz':'MERCEDES_BENZ'}
# Explicit EPA base family aliases. Source's raw model label is preserved; region remains US.
EPA_ALIASES={
 'TOYOTA_4RUNNER_SURF':('Toyota','4Runner'),
 'KIA_CERATO_FORTE':('Kia','Forte'),'KIA_OPTIMA_K5':('Kia','K5'),
 'HONDA_VEZEL_HR_V':('Honda','HR-V'),'HYUNDAI_ELANTRA_AVANTE':('Hyundai','Elantra'),
 'LAND_ROVER_RANGE_ROVER_EVOQUE':('Land Rover','Evoque'),
 'MERCEDES_BENZ_CLA':('Mercedes-Benz','CLA-Class'),'MERCEDES_BENZ_CLS':('Mercedes-Benz','CLS-Class'),'MERCEDES_BENZ_GLA':('Mercedes-Benz','GLA-Class'),'MERCEDES_BENZ_GLB':('Mercedes-Benz','GLB-Class'),'MERCEDES_BENZ_GLC':('Mercedes-Benz','GLC-Class'),'MERCEDES_BENZ_GLE':('Mercedes-Benz','GLE-Class'),'MERCEDES_BENZ_GLK':('Mercedes-Benz','GLK-Class'),'MERCEDES_BENZ_GLS':('Mercedes-Benz','GLS-Class'),
 'MITSUBISHI_PAJERO_SPORT':('Mitsubishi','Montero Sport'),
 'SUZUKI_GRAND_VITARA_ESCUDO':('Suzuki','Grand Vitara'),
 'VOLKSWAGEN_GOLF':('Volkswagen','Golf/GTI'),
 'PORSCHE_718_BOXSTER':('Porsche','718 Boxster'),'PORSCHE_718_CAYMAN':('Porsche','718 Cayman'),
}
# Overlapping regional canonical IDs: not automatically conflated.
DISALLOW_EPA={'HYUNDAI_ELANTRA_AVANTE','VOLVO_CARS_S40','VOLVO_CARS_S60','VOLVO_CARS_S80','VOLVO_CARS_S90','VOLVO_CARS_V40','VOLVO_CARS_V60','VOLVO_CARS_V70','VOLVO_CARS_V90','VOLVO_CARS_XC40','VOLVO_CARS_XC60','VOLVO_CARS_XC70','VOLVO_CARS_XC90'}
def profile(ident,market,model,engine,sid,scope,claims):
    return {'profile_key':f'{market}-{ident}-REG005','canonical_model_id_candidate':ident,'market':market,'document_scope':scope,'model':model,'engine':engine,'source_ids':[sid],'claims':claims,'scope_level':'DOCUMENTED_CONFIGURATION','source_fact_status':'DOCUMENTED','publication_status':'PENDING_REVIEW','production_eligible':False,'exact_build_date':None,'exact_trim':None}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--cache',type=Path,required=True);ap.add_argument('--manifest',type=Path,default=RESEARCH/'regulatory-source-manifest.json');ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    m=load(a.manifest);i=load(RESEARCH/'coverage-index-825.json')
    target=set(m['target_model_ids']); valid={r['model_id']:r for r in i['records']}
    if not target<=set(valid):raise ValueError('unknown target ID')
    result={};sources={};lookup={norm(k):{norm(v):ident for v,ident in d.items()} for k,d in JP_LABELS.items()}
    for file in m['files']:
        p=a.cache/file['filename']
        if sha(p)!=file['sha256']:raise ValueError('source checksum mismatch '+str(p))
        if file['kind']!='mlit':continue
        # Only layouts explicitly reviewed in these workbooks.
        for sheet in pd.ExcelFile(p).sheet_names:
            jp_sheet=SHEETS.get(sheet,sheet); labels=lookup.get(norm(jp_sheet),{})
            patterns=IMPORT_PATTERNS.get(IMPORT_SHEETS.get(sheet,''),{})
            if file['category']=='import':labels=lookup.get(norm(jp_sheet),{}) if sheet in ('Nissan MT','ニッサンMT','Suzuki','スズキ','Mitsubishi','三菱') else {}
            else:patterns={}
            if not labels and not patterns:continue
            d=pd.read_excel(p,sheet_name=sheet,header=None); last=None
            commercial=file['category'] in ('van','keivan','truck')
            for rowno,row in enumerate(d.itertuples(index=False,name=None),1):
                if len(row)<8:continue
                name=clean(row[2]); 
                if name:last=name
                if not last or len(row)<8:continue
                kind=clean(row[3]); engine=clean(row[4 if commercial else 5]); disp=num(row[5 if commercial else 6]); trans=clean(row[6 if commercial else 7])
                # Full approval type, not a guessed short chassis. Never derive an engine suffix.
                if commercial and (disp is None or not engine or not trans):
                    engine=clean(row[5]);disp=num(row[6]);trans=clean(row[7])
                if not kind or not re.fullmatch(r'[A-Z0-9]{2,4}-[A-Z0-9]+',kind) or not engine or not disp or not trans:continue
                ident=labels.get(norm(last))
                if not ident and jp_sheet=='トヨタ' and '\n' in last:
                    # Official source name cell explicitly co-lists these models with the approval.
                    choice=[labels.get(norm(v)) for v in last.splitlines()]
                    ident=next((v for v in choice if v in target and v not in result),None)
                if not ident:
                    label=unicodedata.normalize('NFKC',last).strip()
                    found=[k for k,pat in patterns.items() if re.search(pat,label,re.I)]
                    if len(found)==1:ident=found[0]
                if ident not in target or ident in result:continue
                sid=f'mlit-{file["id"]}'
                sources[sid]={'publisher':'Japan MLIT','url':file['url'],'locator':f'{file["edition"]} annual fuel economy type-approval table; individual sheet and row cited in profile','snapshot_sha256':file['sha256'],'terms_url':'https://www.mlit.go.jp/page/kanbo01_hy_003776.html'}
                result[ident]=profile(ident,'JP',last,engine,sid,f'MLIT {file["edition"]} publication snapshot; not manufacture date',{'source_sheet':sheet,'source_row_1_based':rowno,'source_model_label':last,'manufacturer_type_approval_code':kind,'engine_code_as_reported':engine,'displacement_l':disp,'transmission_as_reported':trans,'type_classification':None if commercial else clean(row[4]),'notes':'Only this regulatory configuration is evidenced; engine code may be abbreviated or include electric motor code. No chassis-prefix, exact trim or parts interchange inference.'})
    # EPA exact *baseModel* join, with explicit make/model exceptions above. One representative record per unmatched model.
    epafile=next(f for f in m['files'] if f['kind']=='epa');p=a.cache/epafile['filename']
    df=pd.read_csv(p,compression='zip',low_memory=False)
    df['key_make']=df.make.map(norm);df['key_base']=df.baseModel.map(norm)
    groups={k:g for k,g in df.groupby(['key_make','key_base'])}
    for ident in sorted(target-set(result)-DISALLOW_EPA):
        rec=valid[ident]; default=(rec['make'],ident[len(rec['make'])+1:])
        mk,base=EPA_ALIASES.get(ident,default); rows=groups.get((norm(mk),norm(base)))
        if rows is None:continue
        # Avoid rows with competing subfamily labels where the base family is broader than the master ID.
        if ident=='FORD_BRONCO':rows=rows[~rows.model.str.contains('Bronco Sport',case=False,na=False)]
        if ident=='SUBARU_WRX':rows=rows[~rows.model.str.contains('STI',case=False,na=False)]
        if ident=='VOLKSWAGEN_GOLF':rows=rows[rows.model.str.match(r'^Golf(?:\s|$)',case=False,na=False)]
        if rows.empty:continue
        # Prefer a representative 2017-2024 model year for EA used-car sourcing; fallback to latest documented row.
        preferred=rows[rows.year.between(2017,2024)]
        rows=preferred if not preferred.empty else rows
        row=rows.sort_values(['year','id'],ascending=[False,True]).iloc[0]
        sid=f'epa-{int(row.id)}'
        sources[sid]={'publisher':'US EPA / DOE FuelEconomy.gov','url':f'https://www.fueleconomy.gov/ws/rest/vehicle/{int(row.id)}','locator':f'Official dataset record id {int(row.id)}; source snapshot {epafile["sha256"]}','dataset_url':epafile['url']}
        claims={'source_record_id':int(row.id),'source_make':row.make,'source_base_model':row.baseModel,'source_model_label':row.model,'model_year':int(row.year),'displacement_l':num(row.displ),'cylinders':int(row.cylinders) if pd.notna(row.cylinders) else None,'transmission_as_reported':clean(row.trany),'drivetrain_as_reported':clean(row.drive),'fuel_type':clean(row.fuelType),'vehicle_class_as_reported':clean(row.VClass),'match_method':'EXPLICIT_BASE_MODEL_ALIAS' if ident in EPA_ALIASES else 'EXACT_NORMALIZED_MAKE_BASEMODEL','notes':'US market model-year configuration only; no JDM, European, Kenya or exact VIN inference. No engine code reported; leave null; no component compatibility asserted.'}
        result[ident]=profile(ident,'US',row.model,None,sid,f'US EPA model year {int(row.year)} record {int(row.id)}; representative configuration, not exact build date',claims)
    out={'batch_id':'MASTER-EVIDENCE-2026-12-06-005','collected_on':'2026-12-06','baseline_lfs_sha256':i['baseline']['lfs_sha256'],'scope':'Regulatory data: representative JP type-approval and US model-year configurations for previously unresearched model IDs only','production_eligible':False,'notes':['Selected factual configuration fields from official datasets; attribution and original record locator retained. No complete variant coverage or exact VIN claims.','Source data snapshots are hash-bound in regulatory-source-manifest.json. MLIT engine designation is recorded verbatim, not expanded. US EPA data cannot overwrite JDM, market-specific or VIN-resolved data.','No fitment or image claims from these sources. Commercial reuse and production approval still require review.'], 'sources':sources,'profiles':[result[x] for x in sorted(result)],'fitments':[],'images':[]}
    a.output.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Documented model IDs:',len(result),'JP:',sum(p['market']=='JP' for p in result.values()),'US:',sum(p['market']=='US' for p in result.values()),'Unmatched:',len(target-set(result)))
if __name__=='__main__':main()
