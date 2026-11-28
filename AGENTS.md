# YAJA Agent Guide

## Project summary
YAJA is a Python, file-backed multi-agent job discovery and review pipeline. Pi-side scripts collect public job-board postings, discover company boards, and optionally generate title-level LLM verdicts. The laptop-side supervisor syncs state, ranks/filters jobs, prepares excerpts, invokes the Claude CLI reviewer, validates picks, updates a CSV tracker, and sends ntfy notifications. See docs/PROJECT_KNOWLEDGE.md for the source-audited architecture, data formats, file-by-file notes, risks, and open questions.

## Read before changing anything
- docs/PROJECT_KNOWLEDGE.md — architecture, per-file notes, data flows, configuration, known issues, and audit limitations.
- README.md — user-facing setup and operational commands.
- docs/CHANGELOG.md — documentation and project change history.
- docs/ROADMAP.md — bounded Phase 1 and Phase 2 goals.

## Repository map
- pi/: public ATS collector, company discovery, title judge, LLM API client, Pi inbox agent, company list and discovery seeds.
- agent/: deterministic eligibility, ranking, excerpts, pick validation/digest, CSV tracker and ntfy client.
- supervisor/: laptop-side orchestration and reviewer prompt.
- tests/test_pipeline.py: unittest suite.
- demo/: sample backlog and resume for demo mode.
- docs/PROJECT_KNOWLEDGE.md: detailed source-based onboarding/audit.

## Commands
Run from the repository root:
```bash
python -m supervisor.supervisor --demo
python -m unittest discover -s tests
python -m supervisor.supervisor [--config PATH] [--force] [--demo]
python3 pi/fetch_jobs.py [data_dir]
python3 pi/judge.py [data_dir] [--limit 600]
python3 pi/digger.py [data_dir] [--discover] [--only "CompanyA,CompanyB"] [--max 12]
python3 pi/pi_agent.py [data_dir]
```
Windows supervisor launcher: run_supervisor.cmd.

No dependency manifest, lockfile, Dockerfile, build system, or CI workflow was present in the audited 25-file main-branch tree. Runtime versions and external prerequisites are documented as [UNVERIFIED] in PROJECT_KNOWLEDGE.md. The tracked Python modules use the standard library; external services/CLI dependencies still need their own setup.

## Modification conventions
- Keep job data source-grounded; do not invent dates, links, locations, employer facts, or contact emails.
- Preserve job keys and file schemas unless all readers/writers/tests are updated together.
- Keep model/network boundaries injectable so tests can use fakes.
- Treat model output as untrusted input and validate it deterministically before writing config or tracker state.
- Preserve one-writer ownership for state files; coordinate any change to sync or write ownership.
- Do not commit .env, config.json, tokens, OAuth files, ntfy topics, or runtime data.
- Use unittest tests in tests/test_pipeline.py and temporary directories/fakes for filesystem and integration boundaries.
- Treat supervisor/claude_task.md as runtime policy.
- Update PROJECT_KNOWLEDGE.md and CHANGELOG.md in the same change.

## Standing rules
Every time you change anything in this repo (code, config, schema, deps, endpoints, env vars, behavior, decisions):
1. Read AGENTS.md + docs/PROJECT_KNOWLEDGE.md BEFORE starting. If they conflict with the code, trust the code, then fix the docs.
2. Update the affected section of PROJECT_KNOWLEDGE.md in the same change.
3. Add a CHANGELOG.md entry: date, what, why, files touched, anything that now behaves differently.
4. Update AGENTS.md / README.md if commands, setup, structure, or conventions changed.
5. If I tell you a new fact about the project, add it to the docs.

## Project rules
- Never send emails or job applications without the user's explicit approval for that specific action.
- Reliability first: preserve existing behavior unless a focused fix is required.
- Keep it simple: Python standard library, file-backed state, and APIs before scraping.
- Use deterministic code for validation and LLMs for judgment; never trust model output without validation.
- Do not add a database, framework, dependency, or paid service without a clear, explicit reason and user approval.
- Free-only: no paid API fallback, paid hosting, or paid runtime dependency.
- Keep changes small and focused, with one topic per pull request.


## Cloud dashboard
- yaja_dashboard/ is a standard-library authenticated web control plane for scripts/run_yaja.py.
- Run locally with python -m yaja_dashboard; set YAJA_DASHBOARD_TOKEN, GEMINI_API_KEY, and YAJA_PROFILE_MD first.
- Dashboard tests are in tests/test_dashboard.py; run with python -m unittest discover -s tests.
- Render deployment and ephemeral-storage limitations: docs/RENDER_DASHBOARD.md.
