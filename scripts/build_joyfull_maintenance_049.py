#!/usr/bin/env python3
"""Curated specific JP supplier oil capacity rows from Joyfull magnet power catalogue."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1]/'enrichment/research'
ix=json.loads((R/'coverage-index-825.json').read_text());pending={r['model_id'] for r in ix['records'] if not r['maintenance_evidence_count']}
sid='joyfull-mag-power-v1v2'
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-049',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Japanese-market vehicle-specific supplier oil-only and oil-plus-filter reference quantities',production_eligible=False,notes=['Supplier warns that oil quantities can differ even where type and year match; confirm OEM manual, exact engine and level. No specification, service interval or universal capacity inferred. The locator includes the explicit model heading, frame, engine and original date range.'],sources={sid:dict(publisher='Joyfull',url='https://www.joy-full.co.jp/assets/download/magnet-power-oil-filter-vol1ver2.pdf',locator='Magnet Power Oil Filter catalogue; model-specific table heading and frame/engine row retained')},profiles=[],fitments=[],images=[],maintenance=[])
rows=[
('DAIHATSU_ATRAI','ATRAI WAGON','S700V','KF-VET turbo','2021-12',None,3.15,3.35,'R3.12 onward'),
('DAIHATSU_BOON','BOON','M700S','1KR-FE','2022-09',None,2.9,3.1,'R4.9 onward'),
('DAIHATSU_HIJET','HIJET TRUCK','S500P','KF-VE','2014-09',None,3.15,3.35,'H26.9 onward'),
('DAIHATSU_TANTO','TANTO','LA650S','KF-VE','2019-07',None,3.05,3.25,'R1.7 onward'),
('DAIHATSU_WAKE','WAKE','LA700S','KF-VE','2014-11','2022-08',2.7,2.9,'H26.11–R4.8'),
('HONDA_AIRWAVE','AIRWAVE','GJ1','L15A','2005-04','2010-08',3.4,3.6,'H17.4–H22.8'),
('HONDA_GRACE','GRACE','GM6','L15B','2015-06','2020-07',3.1,3.3,'H27.6–R2.7'),
('HONDA_FIT_JAZZ','FIT','GE6','L13A','2007-10','2013-09',3.0,3.2,'H19.10–H25.9'),
('HONDA_MOBILIO','MOBILIO','GB1','L15A','2005-12','2008-06',3.4,3.6,'H17.12–H20.6'),
('HONDA_N_BOX','N-BOX','JF5','S07B','2023-10',None,2.4,2.8,'R5.10 onward'),
('HONDA_N_ONE','N-ONE','JG3','S07B','2020-11',None,2.4,2.8,'R2.11 onward'),
('HONDA_N_WGN','N-WGN','JH3','S07B','2019-08',None,2.4,2.8,'R1.8 onward'),
('HONDA_SHUTTLE','SHUTTLE','GK8','L15B','2015-05','2022-11',3.1,3.3,'H27.5–R4.11'),
('HONDA_STEPWGN','STEP WGN','RG1','K20A','2005-05','2009-10',4.0,4.2,'H17.5–H21.10'),
('LEXUS_ES','LEXUS ES','AXZH10','A25A-FXS','2018-10','2020-08',4.2,4.5,'H30.10–R2.8'),
('LEXUS_NX','LEXUS NX','TAZA25','T24A-FTS turbo','2021-11',None,5.0,5.3,'R3.11 onward'),
('LEXUS_RX','LEXUS RX','TALA10','T24A-FTS turbo','2022-11',None,5.0,5.3,'R4.11 onward'),
('LEXUS_UX','LEXUS UX','MZAA10','M20A-FKS','2018-11',None,4.3,4.6,'H30.11 onward'),
('TOYOTA_CROWN','CROWN HYBRID','AZSH20','A25A-FXS','2018-06','2022-07',4.6,5.0,'H30.6–R4.7'),
('TOYOTA_PASSO','PASSO','M700A','1KR-FE','2022-09','2023-10',2.9,3.1,'R4.9–R5.10'),
('TOYOTA_NOAH','NOAH HYBRID','ZWR90W','2ZR-FXE','2022-01',None,3.9,4.2,'R4.1 onward'),
('TOYOTA_VOXY','VOXY HYBRID','ZWR80G','2ZR-FXE','2017-09','2022-01',3.9,4.2,'H29.9–R4.1'),
('TOYOTA_LAND_CRUISER_PRADO','LAND CRUISER PRADO 3DOOR','RZJ125W','3RZ-FE','2002-10','2004-08',4.4,5.1,'H14.10–H16.8'),
('TOYOTA_VITZ_YARIS','YARIS','MXPA10','M15A-FKS','2020-02',None,3.2,3.4,'R2.2 onward'),
('SUZUKI_EVERY','EVERY VAN','DA17V','R06A','2015-02',None,2.7,2.8,'H27.2 onward'),
('SUZUKI_SOLIO','SOLIO','MA27S','K12C','2020-12',None,3.1,3.3,'R2.12 onward'),
('SUZUKI_WAGON_R','WAGON R','MH35S','R06A','2017-02','2020-01',2.4,2.6,'H29.2–R2.1'),
('SUZUKI_SPACIA','SPACIA','MK53S','R06A','2017-12','2023-11',2.4,2.6,'H29.12–R5.11'),
]
for i,m,f,e,s,t,a,z,d in rows:
 assert i in pending
 key='JOYFULL-'+i+'-049';loc=f'{m} heading, {f}, {e}, {d}; oil-only and oil-plus-filter columns'
 b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=m,engine=e,market='JP_SUPPLIER_CATALOGUE',document_scope='Exact stated frame and engine row; supplier reference',source_ids=[sid],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(source_locator=loc,frame_code_as_reported=f,date_range_as_reported=d)))
 b['maintenance'].append(dict(model_id=i,profile_key=key,category='ENGINE_OIL_REFILL_REFERENCE',source_id=sid,source_locator=loc,market='JP_SUPPLIER_CATALOGUE',frame_codes=[f],engine=e,from_month=s,to_month=t,oil_only_l=a,oil_and_filter_l=z,status='PENDING_REVIEW',production_eligible=False,notes='Supplier reference only, not OEM-confirmed; verify service manual and final dipstick/level procedure.'))
(R/'master-evidence-2026-12-06-049.json').write_text(json.dumps(b,ensure_ascii=False,indent=2)+'\n')
print(len(b['maintenance']))
