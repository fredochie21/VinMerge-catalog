# Vehicle identity corrective research

This folder contains a research-only, data-driven VIN/JDM identity resolver and its evidence-backed configuration records for corrective assignment A.

## Run

```bash
python -m unittest discover -s enrichment/research/agent-inbox/task-chatgpt-20261213T073000Z-c01313/vehicle-identity -p 'test_*.py' -v
python -m pytest tests/test_vehicle_identity_resolver.py -v
```

## Boundaries

- Standard VIN resolution uses WMI plus manufacturer-specific VDS/type-code descriptors; no sample-VIN allow-list.
- JDM frame resolution uses normalized, longest-prefix chassis rules and preserves distinct prefixes.
- Type-code and frame-family results are not exact build identity.
- Exact production date, grade, option codes, engine/transmission serials and component fitment remain unresolved unless independently evidenced.
- Subaru SH5 detailed configuration remains with the existing Gemini worker reservation; no image or gearbox product research is duplicated.
- No catalogue promotion, production deployment, paid API, inventory, fitment or image changes.
