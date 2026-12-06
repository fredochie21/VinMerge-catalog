#!/usr/bin/env python3
"""Transcribe explicit model applications from the Power HMD supplier catalogue, review only."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]/'enrichment/research';ix=json.loads((R/'coverage-index-825.json').read_text())
s='powerhmd-cn'
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-037',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Chinese vehicle distributor catalogue application leads',production_eligible=False,notes=['Distributor catalogue only, not manufacturer or OE verification. Reference number may be a supplier cross-reference and is not established as OE or manufacturer part number. Row year range and exact listed variant retained.'],sources={s:{'publisher':'Power HMD catalogue hosted by Benitomo','url':'https://benitomo.com/wp-content/uploads/2025/01/CATALOGO-DE-REPUESTO-AUTOS-CHINOS.pdf','locator':'Application column, catalogue reference and item ID; PDF page in each record'}},profiles=[],fitments=[],images=[],maintenance=[])
rows=[
('GAC_GS4','GAC GS4','2023 onward','Oil filter','10110442010100','330980',2),
('JAC_T6','JAC T6','2020–2023','Engine air filter','1109130P3030','331011',3),
('JAC_T8','JAC T8','2020–2023','Engine air filter','1109130P3030','331011',3),
('CHANGAN_HUNTER','Changan Hunter','2023 onward','Cabin air filter','8119030-BU02','330976',4),
('CHERY_TIGGO_2','Chery Tiggo 2 Pro',None,'Fuel filter','B14-1117110','331012',6),
]
for i,variant,years,cat,ref,sku,page in rows:
    key=f'POWERHMD-{i}-037';loc=f'PDF page {page}; item {sku}; reference {ref}; {variant}; {years or "year not stated"}'
    b['profiles'].append(dict(profile_key=key,canonical_model_id_candidate=i,model=variant,engine=None,market='SUPPLIER_APPLICATION_MARKET_AS_LISTED',document_scope='Distributor application list, exact described variant only',source_ids=[s],scope_level='DOCUMENTED_CONFIGURATION',source_fact_status='DOCUMENTED',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims={'source_locator':loc,'year_range_as_reported':years}))
    b['fitments'].append(dict(model_id=i,profile_key=key,engine=None,frame_codes=[],variant_as_reported=variant,category=cat,brand='POWER HMD (catalogue publisher)',manufacturer_part_number=None,oe_reference=None,catalogue_reference=ref,catalogue_item_id=sku,from_month=None,to_month=None,source_id=s,source_locator=loc,status='PENDING_REVIEW',production_eligible=False,commercial_data_reuse_status='NOT_ASSESSED',notes='Distributor-listed applicability only; obtain OE reference, exact build, engine and dimensions before release.'))
(R/'master-evidence-2026-12-06-037.json').write_text(json.dumps(b,indent=2,ensure_ascii=False)+'\n')
