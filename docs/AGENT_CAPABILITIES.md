# Agent Capability Register

Last updated: 2026-12-10
Source of truth: `orchestration/agent_registry/agents.json`

## Verified active agents (free tier confirmed)

### Gemini (Google AI Studio)
- **Execution:** GitHub Actions, via `gemini-research-pilot.yml`
- **Secret:** `MY_GEMINI_KEY` (already set; confirmed by GA run 48472073211)
- **Quota model:** Per-day request limit (exact limit: check Google AI Studio dashboard)
- **Cooldown:** 1 hour between task retries
- **Capabilities:** Structured JSON research leads, public source search terms
- **Constraints:** Output marked `UNVERIFIED_LEAD`, `production_eligible: false`.
  Evidence refs require independent verification before promotion to `verified`.

### GitHub Actions
- **Execution:** Deterministic CI, no AI
- **Quota:** 2000 free minutes/month on public repos
- **Capabilities:** Schema validation, test runner, artifact upload, scheduled triggers
- **Constraints:** No secrets in deterministic steps.

### Kiro Crew
- **Execution:** In-session
- **Capabilities:** Orchestration, file authoring, GitHub API reads, ledger maintenance
- **Constraints:** Shell execution requires user approval per-session.

## Connected but quota-unconfirmed

### ChatGPT / Codex Connector (OpenAI GitHub App)
- **Execution:** GitHub App — has `contents:write`, `issues:write`
- **Status:** App is installed (confirmed via issues API)
- **Constraints:** Free quota not confirmed. Do not issue tasks assuming free unlimited access.

## Pending verification (do not assign tasks)

### Hercules
- **Status:** Activation and execution mode not confirmed.
- **Action required:** Confirm whether Hercules can receive programmatic task files
  and what its free-tier limit is.

### Claude (Anthropic)
- **Status:** No programmatic execution path confirmed.
- **Action required:** Treat as a manual review gate. Assign tasks only after confirming
  an API key or GitHub App integration is available at no cost.

### OpenCode
- **Status:** Activation and free-tier limits not confirmed.
- **Action required:** Confirm execution mode and quota.

### GitHub Copilot
- **Status:** Subject to verified activation.
- **Action required:** Confirm activation and whether it supports programmatic
  enrichment tasks (not just IDE suggestions).

## Credit-gated (requires authorisation)

### Antigravity
- **Status:** Authorised in Issue #13 pending credits.
- **Branch prefix:** `antigravity/`
- **Existing branch:** `antigravity/evidence-enrichment-batch-064`
- **Action required:** Confirm credit availability before assigning new tasks.
