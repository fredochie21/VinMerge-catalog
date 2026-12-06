#!/usr/bin/env python3
"""Additional source-specific CAP Style rows with explicit curated model-family mappings.
Compound frame expressions are kept verbatim, not expanded."""
from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1]/'enrichment/research'
ix=json.loads((R/'coverage-index-825.json').read_text());pending={r['model_id'] for r in ix['records'] if not r['maintenance_evidence_count']}
sid='cap-oil-2024'
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-051',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='CAP Style Japanese supplier reference refill amounts for explicitly mapped model families and frame expressions',production_eligible=False,notes=['Supplier warns quantities are estimates. Compound frame codes are verbatim source expressions, not expanded or normalized. Exact frame/engine verification and OEM manual required.'],sources={sid:dict(publisher='CAP Style Co., Ltd.',url='https://www.cap-style.co.jp/wp-content/uploads/2025/12/860bc5c179adf0b790d5c36051c2ca42-4.pdf',locator='Vol.1, March 2024 data; oil-only and oil-plus-filter columns',snapshot_sha256=hashlib.sha256((R.parents[1]/'source-cache/cap-oil.pdf').read_bytes()).hexdigest())},profiles=[],fitments=[],images=[],maintenance=[])
rows=[
('TOYOTA_WISH','WISH',10,'ZNE10･14G','1ZZFE','2005-09','2009-04',4.0,4.2),
('TOYOTA_RUSH','RUSH',19,'J200･210E','3SZVE','2006-01','2016-03',2.9,3.2),
('NISSAN_AD','AD・EXPERT',22,'VAY12','CR12DE','2007-01','2013-05',3.2,3.4),
('NISSAN_NV350_CARAVAN','CARAVAN van',24,'VR2E26','QR20DE','2021-10','2022-07',4.9,5.2),
('NISSAN_SKYLINE','SKYLINE',25,'V･NV36','VQ25HR','2006-11','2013-11',4.6,4.9),
('MITSUBISHI_RVR_ASX','RVR',37,'GA3W','4B10','2010-02','2012-10',4.0,4.3),
('MITSUBISHI_PAJERO_MONTERO','PAJERO 4WD',40,'V83･93W','6G72','2006-10','2014-07',4.3,4.6),
('MITSUBISHI_DELICA','DELICA D:5',40,'CV4W','4B11','2010-01','2011-12',4.0,4.3),
('MAZDA_AXELA_MAZDA3','AXELA・SPORT',43,'BMEFS','PEVPR','2013-11','2016-07',4.0,4.2),
('MAZDA_ATENZA_MAZDA6','ATENZA・SPORT・WAGON',43,'GJEFP･FW','PEVPR','2012-11','2018-06',4.0,4.2),
('MAZDA_FAMILIA','FAMILIA VAN',46,'BVAY12','CR12DE','2007-01','2013-05',3.2,3.4),
('MAZDA_BONGO','BONGO',47,'SK82V･M･T･L','F8','1999-05','2010-08',3.6,3.9),
('SUBARU_EXIGA','EXIGA・CROSSOVER7',51,'YA9','EJ25','2009-02','2012-07',4.0,4.2),
('SUBARU_XV_CROSSTREK','XV AWD',51,'GP7','FB20','2012-10','2017-05',4.6,4.8),
('SUBARU_SAMBAR','SAMBAR VAN・TRUCK',51,'S500･510J','KFVE','2014-09','2018-06',3.2,3.4),
('SUBARU_WRX','WRX S4 turbo 4WD',52,'VAG','FA20','2014-08','2016-05',4.9,5.1),
('SUZUKI_CARRY','CARRY・SUPER CARRY',61,'DA16T','R06A','2013-09','2015-08',2.8,3.0),
]
for i,m,p,f,e,s,t,a,z in rows:
 assert i in pending,i
 key='CAP-'+i+'-051';loc=f'PDF page {p}; {m}; {f}; {e}; {s} to {t}'
 b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=m,engine=e,market='JP_SUPPLIER_CATALOGUE',document_scope='Exact dated source row; family mapping limited to named variant',source_ids=[sid],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(pdf_page=p,source_locator=loc,frame_expression_as_reported=f)))
 b['maintenance'].append(dict(model_id=i,profile_key=key,category='ENGINE_OIL_REFILL_REFERENCE',source_id=sid,source_locator=loc,market='JP_SUPPLIER_CATALOGUE',frame_codes=[f],engine=e,from_month=s,to_month=t,oil_only_l=a,oil_and_filter_l=z,status='PENDING_REVIEW',production_eligible=False,notes='Supplier reference only. Frame expression retained exactly as printed (may be a shorthand for multiple codes); verify OEM documentation and exact frame/engine.'))
(R/'master-evidence-2026-12-06-051.json').write_text(json.dumps(b,ensure_ascii=False,indent=2)+'\n')
print(len(rows))
