# Changelog

All entries below describe documentation changes made on branch `docs/project-knowledge`. No application source code was changed.

## 2026-11-28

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
