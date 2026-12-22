# Deterministic bulk EPC population pipeline

Review-only ingestion/reconciliation utility. Python standard library only; no Qwen,
LLM, network fetch, paid inference, schema migration, or production write.

## Run
\`python -m unittest discover -s tools/tests -v\`

\`python tools/epc_bulk_pipeline.py --input ./branch-export-a --input ./branch-export-b --out ./build/epc-review --checkpoint-every 250\`

Export each synchronized branch's research JSON files into separate directories first.
The tool never modifies source records. It writes:
- \`reconciled-review-only.json\` (original record payloads, source locators, evidence union)
- \`validation-report.json\` (counts, per-vehicle/system coverage, asset gaps, validation)
- \`checkpoint-NNNNN.json\` deterministic resumable chunks.

Duplicate identity prefers original record ID. Conflicting payloads sharing an ID are
retained in \`variants\`; evidence is unioned without deleting source evidence. Records
without stable IDs use a conservative composite key and emit a warning.

Exact-VIN verification is recognized only from explicit exact-VIN flags/status.
Configuration-level evidence is reported separately; ambiguous records remain unresolved.
The pipeline does not infer fitment or elevate review status. Every output record is
explicitly \`production_eligible: false\`. Image and diagram presence are inventory
signals only; they do not imply rights approval or exact-SKU identity. Rights review
must remain a separate gate.

The runner requires read-only exports of all synchronized research branches, including
PR #23 and the issue #27 worker lanes. Do not point output at the master catalogue.
