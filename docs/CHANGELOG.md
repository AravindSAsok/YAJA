## 2026-11-28

- What: Added an authenticated standard-library dashboard with API-triggered run, status, logs, pause and resume controls; added Render setup documentation and offline safety tests.
  - Why: Allow YAJA to be started from a phone/browser without a laptop or cron, while reusing the existing pipeline runner.
  - Files touched: yaja_dashboard/, tests/test_dashboard.py, docs/RENDER_DASHBOARD.md, README.md, AGENTS.md, docs/PROJECT_KNOWLEDGE.md, .env.example.
  - Behavior change: POST /api/run launches scripts/run_yaja.py; authenticated status/log endpoints expose run progress. The dashboard does not send applications or emails.
  - Verification: Five focused offline dashboard tests pass. Full repository test suite, Render deployment, live API key, and end-to-end job run remain unverified. Render Free storage is ephemeral; see docs/RENDER_DASHBOARD.md.

## 2026-11-28

- **What:** Added a standard-library API reviewer for the laptop supervisor; defaulted provider use to an explicit Gemini-only allowlist; added a shared cross-process daily API-call budget; added a locked Windows pipeline launcher, structured run logs, log rotation, ntfy failure/no-new-job alerts, Task Scheduler install/uninstall scripts, and an operator runbook.
  - **Why:** Make YAJA runnable from free-tier LLM API credentials on one Windows laptop without requiring Claude CLI, a Raspberry Pi, or a local model.
  - **Files touched:** pi/llm.py, pi/usage.py, supervisor/reviewer.py, supervisor/supervisor.py, supervisor/claude_task.md, scripts/run_yaja.py, scripts/run_yaja.cmd, scripts/install_tasks.ps1, scripts/uninstall_tasks.ps1, .env.example, config.example.json, README.md, docs/RUNBOOK.md, docs/ROADMAP.md, docs/PROJECT_KNOWLEDGE.md, docs/CHANGELOG.md.
  - **Behavior change:** Supervisor review now uses the configured API provider; provider calls are capped and restricted to explicitly allowlisted providers. Windows daily orchestration and scheduling are available. No automatic application or email sending was added.
  - **Verification:** Static review only. Windows execution, API account free-tier status, Task Scheduler, notifications, and multi-day operation remain [UNVERIFIED]. No tests were added or run.

# Changelog

## 2026-11-28

- **What:** Added a bounded two-phase roadmap and explicit project rules for safe, reliable, zero-cost development.
  - **Why:** Define a finite runnable milestone and keep future changes aligned with the user's constraints.
  - **Files touched:** docs/ROADMAP.md, AGENTS.md, docs/CHANGELOG.md.
  - **Behavior change:** Documentation only; no application behavior or current-code capability is newly claimed.


Entries below record repository documentation and implementation changes, including branch-specific follow-ups.

## 2026-11-28

- **What:** Fixed the three mismatched identifier declarations: `pi/pi_agent.py:23` (`SYSTEM`), `pi/judge.py:26` (`MAX_SECONDS`), and `pi/digger.py:36` (`UA`). Added three offline regression tests covering the previously broken prompt, time-limit and HTTP User-Agent paths. Updated project knowledge to mark the defects fixed on this branch.
  - **Why:** Restore the three affected execution paths and prevent the same NameError regressions.
  - **Files touched:** `pi/pi_agent.py`, `pi/judge.py`, `pi/digger.py`, `tests/test_pipeline.py`, `docs/PROJECT_KNOWLEDGE.md`, `docs/CHANGELOG.md`.
  - **Behavior change:** The three affected paths now resolve their declared constants correctly. Tests use mocks and make no real API or network calls. Full test execution status remains [UNVERIFIED] until run.

- **What:** Created the initial repository inventory and Batch 1 file-by-file audit notes.
  - **Why:** Establish a source-based baseline before major changes.
  - **Files touched:** `docs/PROJECT_KNOWLEDGE.md`.
  - **Behavior change:** None.
  - **Commit:** `234683f446c677f78a5f60ac7bdb8c5e6bf7b801`.

- **What:** Added Batch 2 notes for README and agent modules; documented tracker, ranking, pick validation, and notification behavior.
  - **Why:** Complete the laptop-side domain module review.
  - **Files touched:** `docs/PROJECT_KNOWLEDGE.md`.
  - **Behavior change:** None.
  - **Commit:** `f2b4f1669cf7ca8e9d9134e0d8d06ed675de4005`.

- **What:** Added Batch 3 notes for Pi configuration, discovery, collection, judge, LLM provider client, and Pi inbox agent.
  - **Why:** Document data collection and model-assisted Pi workflows and record source-confirmed defects.
  - **Files touched:** `docs/PROJECT_KNOWLEDGE.md`.
  - **Behavior change:** None.
  - **Commit:** `d7aac31f4c4c235399a8f60aec4c0a918d2ee39a`.

- **What:** Added Batch 4 fixture and test audit, end-to-end architecture, data model, integrations, commands, known issues, confidence, and open questions.
  - **Why:** Finish the source inventory and synthesize the repository baseline.
  - **Files touched:** `docs/PROJECT_KNOWLEDGE.md`.
  - **Behavior change:** None.
  - **Commit:** `117744e5a3a264c424604ba29a2127cf7b61c75e`.

- **What:** Corrected the demo fixture note after checking the exact supervisor JSONL parser behavior.
  - **Why:** Avoid preserving a false-positive issue; the parser skips blank lines and a trailing newline does not create an empty splitlines() record.
  - **Files touched:** `docs/PROJECT_KNOWLEDGE.md`.
  - **Behavior change:** None.
  - **Commit:** `1e7582bb1f9bc46284ab9a1a53b68ebbe8c6d876`.

- **What:** Added agent onboarding instructions and this change log; appended a Project docs link section to the README without removing existing content.
  - **Why:** Make the audited knowledge reusable by ChatGPT, Codex, Claude, Cursor, OpenCode, and future contributors.
  - **Files touched:** `AGENTS.md`, `README.md`, `docs/CHANGELOG.md`.
  - **Behavior change:** None.
  - **Commit:** `f000f15b7655df862784c0293e10a8ea1845498f` (created AGENTS.md, README docs links, and CHANGELOG.md).

- **What:** Corrected the audit coverage matrix to assign all 25 source-snapshot files to exactly one area with per-file confidence and reasons; added per-file function/input/output/side-effect/path-line reference cards; scanned all 28 tracked PR-branch files for the requested literal and recorded the three source hits; corrected the audit scope/status notes.
  - **Why:** Make file coverage auditable, ensure every source file has a usable contract summary, and record an exhaustive repository-wide text search without modifying code.
  - **Files touched:** `docs/PROJECT_KNOWLEDGE.md`, `docs/CHANGELOG.md`.
  - **Behavior change:** None. Application code and the three source declarations remain unchanged.
