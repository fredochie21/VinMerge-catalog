#!/usr/bin/env python3
"""Promote previous OEM/ADAC tyre configuration claims into maintenance candidates, no new inferred facts."""
from pathlib import Path
import copy,json
R=Path(__file__).resolve().parents[1]/'enrichment/research'
ix=json.loads((R/'coverage-index-825.json').read_text()); pending={r['model_id'] for r in ix['records'] if not r['maintenance_evidence_count']}
b=dict(batch_id='MASTER-EVIDENCE-2026-12-06-048',collected_on='2026-12-06',baseline_lfs_sha256=ix['baseline']['lfs_sha256'],scope='Existing OEM or automobile club tyre specification documented in prior model-specific profile; explicit maintenance classification',production_eligible=False,notes=['Only nonempty existing source claims are copied; original configuration, source, trim and market retained. These are tyre-size candidates, not universal replacement specs; confirm axle, tyre placard, load and speed rating.'],sources={},profiles=[],fitments=[],images=[],maintenance=[])
for fn in sorted(R.glob('*-evidence-*.json')):
 if fn.name.endswith('-048.json'):continue
 old=json.loads(fn.read_text())
 for p in old['profiles']:
  i=p['canonical_model_id_candidate'];claims=p.get('claims',{});sizes=claims.get('oem_tyre_size') or claims.get('tyre_size_candidates')
  if not sizes or i not in pending or p.get('scope_level')!='DOCUMENTED_CONFIGURATION' or len(p['source_ids'])!=1:continue
  sid=p['source_ids'][0];newid=old['batch_id']+'-'+sid;b['sources'][newid]=copy.deepcopy(old['sources'][sid])
  q=copy.deepcopy(p);q['profile_key']='TYRE-RECLASS-'+i+'-048';q['source_ids']=[newid];q['claims']['prior_evidence_profile_key']=p['profile_key'];b['profiles'].append(q)
  b['maintenance'].append(dict(model_id=i,profile_key=q['profile_key'],category='TYRE_SIZE_REFERENCE',source_id=newid,source_locator=old['sources'][sid]['locator'],market=p['market'],frame_codes=[],engine=p.get('engine'),tyre_size_candidates_as_reported=[sizes] if isinstance(sizes,str) else sizes,service_condition='Specific documented configuration only',status='PENDING_REVIEW',production_eligible=False,notes='Confirm exact build, wheel/axle compatibility, load/speed index and tyre placard; no substitution or installer approval.'))
  pending.remove(i)
(R/'master-evidence-2026-12-06-048.json').write_text(json.dumps(b,ensure_ascii=False,indent=2)+'\n')
print('maintenance candidates',len(b['maintenance']))
