#!/usr/bin/env python3
"""Convert exact label, class & rights metadata to review-only image candidates.
No pixels are downloaded or checked, so a candidate is not a visual match approval.
"""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'enrichment/research'
ix=json.loads((R/'coverage-index-825.json').read_text())
d=json.loads((ROOT/'source-cache/commons-candidates.json').read_text())
# No duplicate image scope added to existing candidates, other than the same generated batches on rerun.
excl=set()
for f in sorted(R.glob('*-evidence-*.json')):
 b=json.loads(f.read_text())
 if b['batch_id'] in {f'MASTER-EVIDENCE-2026-12-06-{j:03}' for j in range(12,16)}:continue
 for image in b['images']:
  if image.get('model_id'):excl.add(image['model_id'])
  elif image.get('profile_key'):
   for p in b['profiles']:
    if (p.get('profile_key') or p.get('key'))==image['profile_key']:excl.add(p['canonical_model_id_candidate'])
rows=[(i,r) for i,r in sorted(d.items()) if i not in excl]
sources={'wikidata':{'publisher':'Wikidata community','url':'https://query.wikidata.org/','locator':'Exact English rdfs:label and P18, P31 plus English class; item links in each profile; not OEM technical facts'},'commons':{'publisher':'Wikimedia Commons contributors','url':'https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia/en','locator':'Commons imageinfo and extmetadata; individual file page, creator, licence URL and page ID in each image; metadata-only review'}}
for n in range(0,len(rows),100):
 num=12+n//100;profiles=[];images=[]
 for i,r in rows[n:n+100]:
  key='IMAGE-IDENTITY-'+i+f'-{num:03}'
  m=r['metadata'];v=r['imageinfo']
  profiles.append(dict(profile_key=key,canonical_model_id_candidate=i,market='UNSPECIFIED',document_scope='Image identity candidate via exact Wikidata English label; not OEM configuration, generation or VIN evidence',model=r['label'],engine=None,source_ids=['wikidata','commons'],scope_level='IMAGE_IDENTITY_ONLY',source_fact_status='SOURCE_ASSOCIATION_ONLY',publication_status='PENDING_REVIEW',production_eligible=False,exact_build_date=None,exact_trim=None,claims=dict(wikidata_item=r['item'].replace('http://','https://'),wikidata_class=r['classLabel'],wikidata_label=r['label'],notes='Association from community metadata only; no independent visual or generation validation.')))
  images.append(dict(model_id=i,profile_key=key,source_page=v['descriptionurl'],source_page_id=r['pageid'],file_title=r['file_title'],original_url=v['url'].split('?')[0],creator=m['Artist'],license=m['LicenseShortName'],license_url=m['LicenseUrl'],attribution_required_as_reported=m.get('AttributionRequired'),copyrighted_as_reported=m.get('Copyrighted'),usage_terms_as_reported=m.get('UsageTerms'),restrictions_as_reported=m.get('Restrictions'),width=v['width'],height=v['height'],mime=v['mime'],source_id='commons',identity_source_id='wikidata',status='PENDING_REVIEW',production_eligible=False,visual_match_status='NOT_CHECKED',generation_variant_status='NOT_CHECKED',commercial_rights_status='LICENSE_METADATA_RECORDED_NOT_APPROVED',notes='Confirm actual image pixels, generation, body and trim; check file-page source and terms again, attribute and comply with licence; no commercial publication authorised.'))
 batch=dict(batch_id=f'MASTER-EVIDENCE-2026-12-06-{num:03}',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Exact unambiguous Wikidata model-image association and Commons license metadata, candidate only',production_eligible=False,notes=['Image identity profiles cannot satisfy technical configuration coverage. No visual match inspection or rights approval. Some source filenames or P18 associations may be wrong. Creative Commons obligations depend on the file and modifications. No image downloaded; no hotlinking or production publish.'],sources=sources,profiles=profiles,fitments=[],images=images)
 (R/f'master-evidence-2026-12-06-{num:03}.json').write_text(json.dumps(batch,ensure_ascii=False,indent=2)+'\n')
 print(num,len(images))
