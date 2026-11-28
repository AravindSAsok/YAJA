# YAJA Roadmap

## Goal
A reliable, zero-cost personal job-discovery and review pipeline that runs on one Windows laptop using one free LLM API key. The user remains in control of every application and message.

## Phase 1: Make it runnable
**Scope:** code and local setup only.
- Fix blocking runtime defects.
- Use an API-backed reviewer by default, reusing the existing reviewer prompt and deterministic output validation; retain Claude CLI as an optional backend.
- Support one free provider key end-to-end (Gemini is the reference setup); provider fallback is optional and must never silently use a paid model.
- Run collector, title judge, company digger, and supervisor on one Windows laptop using existing file-backed state.
- Provide an offline smoke test using sample data and a fake LLM.

**Done when:** a clean Windows setup using Python's standard library, one configured free API key, and local config can execute the documented pipeline; the offline smoke test passes; no paid service or local model is required; no email/application is sent automatically.

## Phase 2: Prove it in daily use
**Scope:** operate the Phase 1 build on the laptop for a few days, observe failures, and make only fixes needed for reliability.
- Schedule existing scripts with Windows Task Scheduler.
- Review run logs and daily call usage.
- Fix reproducible crashes, locking/race issues, and configuration mistakes found during those runs.

**Done when:** the scheduled pipeline completes several consecutive days without an unresolved crash or corrupted shared state, respects the configured LLM-call cap, and produces a usable shortlist/run log. The result must be a runnable app, not open-ended development.

## Current components
- pi/fetch_jobs.py: public-board job collection.
- pi/digger.py: company/board discovery.
- pi/judge.py: title-only LLM screening.
- pi/pi_agent.py: validated inbox actions for companies and locations.
- pi/llm.py: standard-library provider client and fallback.
- supervisor/supervisor.py: sync, shortlist, reviewer orchestration, tracker, notifications, and user updates.
- agent/: deterministic eligibility, ranking, excerpts, pick validation, tracker, and ntfy client.
- supervisor/claude_task.md: reviewer policy and output contract.
- tests/test_pipeline.py: offline unittest suite.

## Out of scope
- New job boards or discovery strategies.
- Ranking/eligibility redesign.
- New ntfy commands or Gmail features.
- Automatic sending of emails or job applications.
- Docker, web UI, databases, frameworks, paid services, or local LLM hosting.
- Broad rewrites or unrelated refactoring.
