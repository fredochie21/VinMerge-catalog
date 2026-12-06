#!/usr/bin/env python3
"""Convert exact title-search candidates to review-only image evidence, not visual approvals."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'enrichment/research';C=ROOT/'source-cache'
ix=json.loads((R/'coverage-index-825.json').read_text())
pending={r['model_id'] for r in ix['records'] if not r['image_candidate_count']}
d=json.loads((C/'commons-title-candidates.json').read_text())
# Exclude sibling, rebadged model, special-purpose/livery or race-car candidates.
exclude={'DAIHATSU_MIRA','DAIHATSU_SIRION','DAIHATSU_DELTA','MITSUBISHI_PAJERO_MONTERO','MITSUBISHI_TRITON_L200','BMW_5_SERIES','KIA_SORENTO','NISSAN_HARDBODY','NISSAN_NV350_CARAVAN'}
accepted={'ISUZU_NMR', 'IVECO_STRALIS', 'FORD_ECOSPORT', 'FIAT_TIPO', 'FORD_FUSION', 'INFINITI_M', 'LAND_ROVER_RANGE_ROVER_SPORT', 'FORD_F_150', 'LAND_ROVER_RANGE_ROVER_VELAR', 'ISUZU_N_SERIES_ELF', 'FORD_KUGA', 'IVECO_TRAKKER', 'INFINITI_Q50', 'ISUZU_N_SERIES', 'DAEWOO_MATIZ', 'JAC_T6', 'LAND_ROVER_DEFENDER', 'DACIA_SANDERO', 'FORCE_MOTORS_TRAX', 'LEXUS_GS', 'LAND_ROVER_RANGE_ROVER_EVOQUE', 'DACIA_DUSTER', 'INFINITI_QX70', 'CITROEN_C5_AIRCROSS', 'KIA_SPORTAGE', 'INFINITI_FX', 'HYUNDAI_ELANTRA_AVANTE', 'ISUZU_NPR', 'LAND_ROVER_FREELANDER'}
seen=set()
for f in R.glob('*-evidence-*.json'):
 b=json.loads(f.read_text())
 if b['batch_id'].endswith('-047'):continue
 for im in b['images']:
  if im.get('source_page'):seen.add(im['source_page'])
p=[];imgs=[]
for i,r in sorted(d.items()):
 if i not in pending or i in exclude or i not in accepted:continue
 m=r['metadata'];v=r['imageinfo']
 if v['descriptionurl'] in seen:continue
 seen.add(v['descriptionurl']);key='IMAGE-TITLE-'+i+'-047'
 p.append(dict(profile_key=key,canonical_model_id_candidate=i,model=r['search_label'],engine=None,market='UNSPECIFIED',document_scope='Exact make/model filename search; community metadata not visual or generation confirmation',source_ids=['commons'],scope_level='IMAGE_IDENTITY_ONLY',source_fact_status='SOURCE_ASSOCIATION_ONLY',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(search_label=r['search_label'],file_title=r['file_title'],description_as_reported=m.get('ImageDescription'))))
 imgs.append(dict(model_id=i,profile_key=key,source_page=v['descriptionurl'],source_page_id=r['pageid'],file_title=r['file_title'],original_url=v['url'],creator=m['Artist'],license=m['LicenseShortName'],license_url=m['LicenseUrl'],attribution_required_as_reported=m.get('AttributionRequired'),copyrighted_as_reported=m.get('Copyrighted'),usage_terms_as_reported=m.get('UsageTerms'),restrictions_as_reported=m.get('Restrictions'),width=v['width'],height=v['height'],mime=v['mime'],source_id='commons',status='PENDING_REVIEW',production_eligible=False,visual_match_status='NOT_CHECKED',generation_variant_status='NOT_CHECKED',commercial_rights_status='LICENSE_METADATA_RECORDED_NOT_APPROVED',notes='Exact filename candidate only; inspect pixels, ensure actual vehicle (not sibling/trim/market variant), review licence and required attribution.'))
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-047',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Exact make/model filename search and Commons file-specific licence metadata; review only',production_eligible=False,notes=['Metadata-only search paused on HTTP 429; no image publication or licence clearance. Special-purpose/sibling candidates excluded where title indicated concern.'],sources={'commons':dict(publisher='Wikimedia Commons contributors',url='https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia/en',locator='File-specific metadata and source page retained for each candidate')},profiles=p,fitments=[],images=imgs)
(R/'master-evidence-2026-12-06-047.json').write_text(json.dumps(b,ensure_ascii=False,indent=2)+'\n')
print('image candidates',len(imgs))
