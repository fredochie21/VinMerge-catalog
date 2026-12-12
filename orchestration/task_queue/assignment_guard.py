"""Fail-closed assignment scope checks for the shared research queue.

This is an invariant check, not a distributed lock. The queue coordinator
must commit reservations against the latest authoritative branch using a
non-force fast-forward, then re-read the accepted commit before work starts.
"""
from __future__ import annotations

TERMINAL_STATUSES = {"completed", "cancelled"}
# The founder reserved all 20 models, not merely the original fluid slice.
PROTECTED_MODEL_TASKS = {
    "task-gemini-20261210T063739Z-ffe45f": frozenset({
        "ALFA_ROMEO_147",
        "ALFA_ROMEO_156",
        "ALFA_ROMEO_159",
        "ALFA_ROMEO_166",
        "ALFA_ROMEO_4C",
        "ALFA_ROMEO_GIULIA",
        "ALFA_ROMEO_GIULIETTA",
        "ALFA_ROMEO_MITO",
        "ALFA_ROMEO_STELVIO",
        "ALFA_ROMEO_TONALE",
        "ASHOK_LEYLAND_BOSS",
        "ASHOK_LEYLAND_CAPTAIN",
        "ASHOK_LEYLAND_DOST",
        "ASHOK_LEYLAND_ECOMET",
        "ASHOK_LEYLAND_LYNX",
        "ASHOK_LEYLAND_MITR",
        "ASHOK_LEYLAND_OYSTER",
        "ASHOK_LEYLAND_PARTNER",
        "ASHOK_LEYLAND_VIKING",
        "AUDI_A1",
    }),
}
ACTIVE_STATUSES = {"queued", "claimed", "in_progress", "checkpoint", "awaiting_review", "failed"}


def assignment_errors(tasks: list[dict], ledger: dict | None = None) -> list[str]:
    errors: list[str] = []
    canonical = None
    if ledger is not None:
        canonical = {
            r["canonical_model_id"]: set(r.get("slices", {}))
            for r in ledger.get("records", [])
        }
    pairs: dict[tuple[str, str], str] = {}
    # Persistent until reviewed policy change; a quota failure/cancelled or
    # archived task cannot silently release the founder reservation.
    protected = {mid: tid for tid, mids in PROTECTED_MODEL_TASKS.items() for mid in mids}
    seen_ids: set[str] = set()
    if any(not isinstance(task, dict) for task in tasks):
        return ["Task queue contains a non-object record"]
    for task in sorted(tasks, key=lambda t: str(t.get("task_id", ""))):
        tid = task.get("task_id")
        if not isinstance(tid, str) or not tid:
            errors.append("Task missing stable task_id")
            continue
        if tid in seen_ids:
            errors.append(f"Duplicate task ID: {tid}")
        seen_ids.add(tid)
        if task.get("status") not in ACTIVE_STATUSES | TERMINAL_STATUSES:
            errors.append(f"{tid}: invalid task status")
        mids, slices = task.get("model_ids"), task.get("slices")
        if (not isinstance(mids, list) or not mids
                or not all(isinstance(x, str) and x.strip() for x in mids)
                or not isinstance(slices, list) or not slices
                or not all(isinstance(x, str) and x.strip() for x in slices)):
            errors.append(f"{tid}: nonempty model_ids and slices required")
            continue
        if len(mids) != len(set(mids)) or len(slices) != len(set(slices)):
            errors.append(f"{tid}: duplicate model_ids or slices")
        for mid in set(mids):
            if canonical is not None:
                if mid not in canonical:
                    errors.append(f"{tid}: unknown canonical model {mid}")
                else:
                    for sl in set(slices) - canonical[mid]:
                        errors.append(f"{tid}: unknown ledger slice {mid}/{sl}")
        if tid in PROTECTED_MODEL_TASKS and set(mids) != PROTECTED_MODEL_TASKS[tid]:
            errors.append(f"{tid}: protected model reservation changed")
        if task.get("status") in TERMINAL_STATUSES:
            continue
        for mid in sorted(set(mids)):
            if mid in protected and protected[mid] != tid:
                errors.append(f"Protected model reservation {mid}: {protected[mid]} conflicts with {tid}")
            for sl in sorted(set(slices)):
                key = (mid, sl)
                prior = pairs.setdefault(key, tid)
                if prior != tid:
                    errors.append(f"Overlapping active assignment {mid}/{sl}: {prior} conflicts with {tid}")
    return errors


def assert_disjoint_assignments(tasks: list[dict]) -> None:
    errors = assignment_errors(tasks)
    if errors:
        raise RuntimeError("Assignment guard blocked: " + "; ".join(errors))
