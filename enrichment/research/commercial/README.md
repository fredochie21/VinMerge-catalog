# Commercial verification workstream (review-only)

This sidecar does not replace the master or the research index. It separates source corroboration from commercial approval. Original validator passed locally against all 63 actual batch files, the actual index, full Phase 1 identifier slices, and unchanged LFS pointer (not the 6 MB payload). Run on a full checkout with LFS before release.

- `preflight-825.json`: reproducible model-level gap and risk inventory; batch hashes identify input bytes. Counts reflect original research snapshot, not the scoped new observations in the JDM pilot.
- `pilot-jdm-2026-12-07.md`: source-level recheck of four priority JDM configurations, five supplier applications, four photographic license declarations and additional OEM maintenance reference observations. No production promotion.
- `scripts/audit_commercial_readiness.py`: run after existing coverage validator. Rebuild with `python scripts/audit_commercial_readiness.py --output enrichment/research/commercial/preflight-825.json`.

## Gates, not milestones inferred from counts

1. Canonical model/alias/generation identity: resolve shared labels, source page collisions and regional markets. Never deduplicate solely on image or model label.
2. Vehicle configuration: OEM/regulatory source, precise locator, source revision, engine/gearbox/body/market/build range, exclusions; individual serial verification separate.
3. Fitment: actual part identifier, correct position, exact application window, independent OEM or authorized cross-check, revision/supersession, safety review. Missing frame may be legitimately substituted by a sufficiently restrictive approved alternative, never a generic match.
4. Maintenance: independently establish applicability per engine, gearbox and service condition. Distinguish oil-only/filter change, service refill vs system/reference capacity, tyre placard/wheel/axle/load rating, battery dimensions/chemistry/polarity/CCA and registration. Mark systems not applicable only with review, not from missing evidence.
5. Rights: document commercial data reuse authority for each source. Image creator/license declaration, actual file review/hash/hosting, attribution and privacy/other rights. No hotlink.
6. Reviewer and evidence integrity: record reviewer, date, source revision, field-level decision and conflicts, immutable provenance; do not infer approval from this machine preflight or source match.
7. Runtime acceptance: map only approved exact-scope data to existing contracts; preserve verified records; test rejection, no-stock, ambiguous variants, readback and idempotence on staging. Approval of a claim does not approve all configurations of a model.
8. Release: pinned full master LFS checksum, CI, independent approval and authorized import/deployment. DDS #34 precedes #35; no automatic research merge.

No commercial-ready models claimed. For the 825-model universe, the preflight identifies missing candidate categories, not necessarily missing applicable systems. All 825 remain held until relevant gates are satisfied.

- `source-rights-and-fitment-exceptions-2026-12-07.md`: high-volume publisher terms and five part-reference exceptions; conditional source-level review only.
