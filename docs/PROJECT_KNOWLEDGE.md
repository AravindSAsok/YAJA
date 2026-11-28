# YAJA Project Knowledge

> Audit target: AravindSAsok/YAJA, branch main, tree commit d3ce77c8d09602dc1a9e0ed6e07174e6c5d6424a. This is an incremental audit, not a claim that the whole repository has been read. Findings use FACT for directly observed code, INFERENCE for reasoned conclusions, and [UNVERIFIED] for gaps. Source code has not been changed.

## 1. Inventory and coverage

GitHub recursive tree response: truncated=false. 25 tracked files, no binary/image/build-output/dependency-folder entries. No lockfiles appeared; dependency versions are [UNVERIFIED] pending dependency-file inspection (no dependency manifest appeared in the tree).

| # | Tracked path | Status | Batch |
|---:|---|---|---|
| 1 | .env.example | READ | 1 |
| 2 | .gitignore | READ | 1 |
| 3 | README.md | READ | 2 |
| 4 | agent/__init__.py | READ | 1 |
| 5 | agent/eligibility.py | READ | 1 |
| 6 | agent/excerpt.py | READ | 1 |
| 7 | agent/notify.py | READ | 2 |
| 8 | agent/picks.py | READ | 2 |
| 9 | agent/rank.py | READ | 2 |
| 10 | agent/tracker.py | READ | 2 |
| 11 | config.example.json | READ | 1 |
| 12 | demo/sample_backlog.jsonl | TODO | 3 |
| 13 | demo/sample_resume.md | TODO | 3 |
| 14 | pi/companies.json | TODO | 3 |
| 15 | pi/digger.py | TODO | 3 |
| 16 | pi/digger_seed.txt | TODO | 3 |
| 17 | pi/fetch_jobs.py | TODO | 3 |
| 18 | pi/judge.py | TODO | 3 |
| 19 | pi/llm.py | TODO | 3 |
| 20 | pi/pi_agent.py | TODO | 3 |
| 21 | run_supervisor.cmd | READ | 1 |
| 22 | supervisor/__init__.py | READ | 1 |
| 23 | supervisor/claude_task.md | READ | 1 |
| 24 | supervisor/supervisor.py | READ | 1 |
| 25 | tests/test_pipeline.py | TODO | 4 |

**Batch plan:** Batch 1 (10 files: config, entrypoint, supervisor prompt, package initializers, first core utilities) complete. Batch 2 (5 files: README and remaining agent modules) complete. Batch 3: Pi modules and data/seed files (8 files). Batch 4: demo fixtures and test suite (3 files), then synthesis. This order keeps config/entrypoints ahead of core, Pi data, and tests.

## 2. Batch 1 findings

### .env.example (17 lines)
- **FACT:** Template instructs copying to private .env. Declares LLM_PROVIDERS, GEMINI_API_KEY, GEMINI_MODEL, GROQ_API_KEY, GROQ_MODEL, OPENROUTER_API_KEY, OPENROUTER_MODEL, OPENROUTER_SITE, OPENROUTER_APP_NAME. Example fallback order: gemini,groq,openrouter. Example model IDs: gemini-2.5-flash, llama-3.3-70b-versatile, meta-llama/llama-3.3-70b-instruct.
- **FACT:** No actual secret values are present.
- **[UNVERIFIED]:** Consumers, fallback semantics, whether every variable remains current. Pi/model files will be inspected in a later batch.

### config.example.json (28 lines)
- **FACT:** Config keys: workspace, master_resume, outreach_dir, pi_host, pi_data_dir, local_data_dir, ntfy_topic, ntfy_reply_topic, followup_days, max_age_days, use_pi_verdicts, daily_time, max_wakes_per_day, retry_gap_hours, retry_until, shortlist_size, claude_timeout_s, claude_model, nested profile.grad_year/cgpa/internships_only, profile_md, chars_per_job.
- **FACT:** Example defaults include follow-up 7 days, max age 30 days, daily time 09:00, wake cap 4, retry gap 3 hours until 21:00, shortlist 20, Claude timeout 600 seconds, model sonnet, excerpt 3500 chars. Paths are mostly example Windows paths; local_data_dir is ./pi/data.
- **FACT:** No DB config is declared.
- **[UNVERIFIED]:** Effective defaults and whether every key is consumed; cross-reference pending.
- **Security:** Real ntfy topic names should be treated as sensitive routing secrets. This file contains placeholders only.

### .gitignore (16 lines)
- **FACT:** Ignores config.json, workspace/demo_ws, pi/data, Python cache/bytecode, temp files, .env, token/client JSON patterns, local Claude settings, Google OAuth credentials/client-secret files, and *.token.
- **INFERENCE:** These patterns suggest runtime state and credentials are intended to stay outside version control. Actual generated files/consumers are pending.

### run_supervisor.cmd (4 lines)
- **FACT:** Windows launcher changes directory to repository root and runs python -m supervisor.supervisor, appending stdout/stderr to workspace\supervisor.log. No arguments or venv activation are provided.
- **[UNVERIFIED]:** Task Scheduler setup and expected Python installation.

### supervisor/__init__.py and agent/__init__.py (1 line each)
- **FACT:** Both package initializers are empty; no exports or side effects.

### supervisor/supervisor.py (465 lines)
- **FACT — purpose:** Laptop-side orchestrator. Module docstring says it syncs Pi data, decides when to wake Claude, checks Claude output, updates tracker from user/phone replies, makes Gmail drafts via outreach subprocess, and sends digest/followups to phone (lines 1–11).
- **FACT — imports:** Standard library argparse, csv, json, os, re, shutil, subprocess, sys, datetime/timedelta, pathlib.Path (13–22). Internal modules agent.excerpt, notify, picks, rank, tracker (26).
- **FACT — external process dependencies:** scp (106–116), Claude CLI named claude (257–266), and external Python module outreach executed from configured outreach_dir (313–341). The outreach source is not in this repository tree.
- **FACT — constants:** ROOT and sys.path setup (24–26); WS_FILES initial workspace documents (28–30); HARD_WAKE_CAP=4 (31); protected credential/config paths and Claude deny rules (32–36); regex scrubbing Google sign-in URLs and token/client-secret fields from logged output (37–43).
- **FACT — top-level API:** scrub(text); class Supervisor; load_cfg(path); demo_runner(ws); main(). No explicit __all__.
- **FACT — constructor:** Supervisor(cfg, ws, now=None, runner=None) supports injected clock and runner, creates workspace, default markdown files, inbox and context directories (46–58).
- **FACT — helpers:** log appends JSONL event records and prints; chat appends timestamped markdown; wakes_today counts today's wake events; next_wake reads schedule.md or derives daily_time; set_next_wake writes schedule; wake_cap clamps configured cap to 4; plan_retry schedules a later same-day retry within cap/cutoff (60–103).
- **FACT — Pi sync/data:** _scp runs scp with 60s timeout and logs timeout/OS/nonzero errors; pull_from_pi fetches backlog.jsonl, pi_outbox.md, verdicts.jsonl from remote host or local_data_dir; push_to_pi sends pi_inbox.md; backlog parses JSONL keyed by job key; verdicts parses JSONL keyed by key and ignores malformed records; new_pi_notes uses a line-count marker to return unseen notes (105–180).
- **FACT — user/phone updates:** merge_updates parses my_updates.md, applies tracker changes, archives non-comment input, resets input and leaves parse errors as comments; apply_to_tracker writes tracker and calls outreach_mark_sent for sent status; read_phone_replies polls ntfy reply topic, rejects equality with digest topic, de-duplicates IDs through phone_seen.txt, parses updates, applies them, marks IDs seen, and sends a response; push sends ntfy and catches exceptions (182–243).
- **FACT — followups:** pending_follow_ups uses tracker.follow_ups and picks.follow_up_lines; followups_sent.txt suppresses repeats for the same day (245–254).
- **FACT — Claude invocation:** _run_claude locates claude on PATH and invokes -p with configured model, acceptEdits, allowed Read/Write/Edit, disallowed Bash/PowerShell/WebFetch/WebSearch/Agent plus protected path deny rules, and configured timeout; captures output (257–266).
- **FACT — context preparation:** prepare_context copies profile_md or master_resume into context/profile.md, removes context/master_resume.md, writes candidate excerpts, recent tracker summary and Pi notes, and removes stale picks.json (roughly 268–285).
- **FACT — picks/outreach:** process_picks validates picks.json against shortlist candidates, logs validation problems, appends tracker rows and reviewed keys; _outreach runs python -m outreach from outreach_dir; outreach_draft appends contact info to outreach_contacts.csv and invokes draft; outreach_mark_sent invokes mark_sent for drafted rows (roughly 287–341).
- **FACT — main flow:** run checks STOP, syncs Pi, merges local and phone updates, reads backlog and unseen Pi notes, wakes for force/urgent @claude/due schedule, enforces cap, excludes tracked/reviewed jobs, ranks shortlist with profile/verdict/age/applied-company inputs, prepares Claude context, runs reviewer, marks Pi notes seen, sets default next wake, validates/persists picks, creates digest and per-job notifications, adds followups, pushes instructions to Pi, returns status (343–422).
- **FACT — CLI:** python -m supervisor.supervisor [--config PATH] [--force] [--demo]. JOB_AGENT_CONFIG overrides default root config.json path (442–460). Demo recreates demo_ws, copies sample backlog, uses sample resume and fake runner, and avoids configured external integrations.
- **FACT — config/environment used here:** JOB_AGENT_CONFIG; JSON keys workspace, pi_host, pi_data_dir, local_data_dir, use_pi_verdicts, ntfy_reply_topic, ntfy_topic, followup_days, outreach_dir, claude_model, claude_timeout_s, profile_md/master_resume, chars_per_job, shortlist_size, profile, max_age_days, retry_gap_hours, retry_until, max_wakes_per_day, daily_time.
- **FACT — persistence:** JSONL backlog/verdicts/log; CSV tracker/outreach contacts; markdown workspace state/chat/schedule/user updates/Pi inbox/outbox/candidates/context/digest; text marker files. No DB client, SQL, schema, or migrations in this module.
- **FACT — errors:** scp failures are non-fatal; malformed verdict lines skipped; ntfy poll/send exceptions caught; bad schedule logged; Claude TimeoutExpired caught and partial picks processed. Missing Claude executable raises RuntimeError and run catches only TimeoutExpired around runner. JSON/config/backlog parsing and various filesystem/CSV/subprocess failures can propagate.
- **INFERENCE — risks:** phone message IDs are marked seen even when some reply lines are invalid, so invalid lines are not automatically retried. Non-timeout Claude exceptions can abort run. push_to_pi assumes pi_inbox.md exists (normally created by constructor); failed Pi push is not surfaced to caller. scp arguments depend on trusted config. Claude permission flag semantics need validation against installed CLI.
- **[UNVERIFIED]:** Runtime behavior, Claude CLI compatibility, OS-specific paths, outreach module contract, real credentials, and integration behavior have not been executed.

### supervisor/claude_task.md (36 lines)
- **FACT:** Prompt makes Claude a stateless reviewer. Reads state.md, context/profile.md, candidates.md, recent_updates.md, pi_notes.md in that order (4–9).
- **FACT:** Writes picks.json (up to 10 picks), state.md (under 60 lines), schedule.md, pi_inbox.md, chat.md (10–31).
- **FACT:** Requires evidence from profile only; no invented experience; rejects postings without clear job duties; checks batch-year/CGPA; contact email must be literally in posting; supervisor validates keys/emails; Pi agent can only add/remove company or add location word; do not create other files (10–36).
- **INFERENCE:** Prompt is runtime policy, not merely documentation, and changes to it should be reviewed like code.
- **[UNVERIFIED]:** Output schema/constraints have not yet been compared with agent.picks validator and tests.

### agent/eligibility.py (48 lines)
- **FACT:** Deterministic hard eligibility checks for explicit graduation year, degree deadline, and CGPA/GPA constraints; unknown/unstated constraints do not exclude (docstring lines 1–5).
- **FACT — API:** check(job, profile) returns empty string for eligible/unknown or a reason string for exclusion; private _years(match) extracts parsed year(s) (18 onward).
- **FACT — dependencies:** Python standard-library re only.
- **FACT — input fields:** job.title, job.description, profile.grad_year, profile.cgpa. No env vars, filesystem, external API, or DB.
- **FACT — behavior:** scans both year-after/year-before regex forms; compares profile grad year against parsed allowed years and earliest deadline; parses CGPA/GPA thresholds but only considers values 5–10; excludes only if the minimum parsed threshold exceeds profile CGPA (7–47).
- **INFERENCE:** Regex heuristic can miss uncommon phrasing or misread numbers; actual false positive/negative rate and test coverage remain unknown.

### agent/excerpt.py (36 lines)
- **FACT:** Pure helper to retain the start of a long posting plus a dense requirements stretch for LLM review (docstring lines 1–6).
- **FACT — API:** excerpt(text, limit) -> string; constants SIGNALS, GAP, LEAD.
- **FACT — dependencies:** Python standard-library re only.
- **FACT — algorithm:** return original if within limit; otherwise reserve 35% for beginning, scan requirement-related signals after head, score windows by distinct matched phrases then total occurrences, choose best window (earliest on tie), and join with [...] ; if no signal, append tail. If selected stretch begins at head, return first limit chars (13–36).
- **INFERENCE:** limit is not validated; small/negative limits may produce surprising slicing behavior. Signal density is a heuristic, not semantic relevance.
- **[UNVERIFIED]:** Callers/tests and real-world excerpt quality pending.

## 3. Open cross-file questions after Batch 1
- [UNVERIFIED] Which Pi modules consume .env.example variables and how provider fallback is implemented.
- [UNVERIFIED] Which config.example.json keys are actually used and effective defaults.
- [UNVERIFIED] Tracker CSV schema/status vocabulary, pick validation, ranking behavior, notification HTTP details, test coverage.
- [UNVERIFIED] External outreach module interface and Google OAuth implementation (not in tracked tree).
- [UNVERIFIED] Actual scheduling/deployment and installed Python, Claude CLI, and scp versions.


## 4. Batch 2 findings

### README.md (154 lines)
- **FACT:** Describes YAJA as a multi-agent job discovery and application-support system focused on internships and early-career roles. It documents the collector, API-backed agent, digger, title judge, laptop supervisor, Claude reviewer, and human phone workflow (lines 1–48).
- **FACT:** README architecture depicts the collector fetching public job-board APIs, agent/digger updating companies, judge generating title verdicts, supervisor generating candidates, Claude returning picks/state/schedule, and ntfy phone notifications/replies (lines 13–34).
- **FACT:** Design principles include small bounded candidate excerpts, file-based state, model-generated judgment but source-grounded job metadata, public APIs before scraping, cheap keyword pre-ranking, deterministic eligibility checks, no automatic email sending, title-only judge, follow-up reminders, and separate ntfy reply topic (lines 50–87).
- **FACT:** Safety documentation includes STOP file, Claude restricted to Read/Write/Edit, protected credential paths, gitignored runtime/config data, hard timeout and max-four daily wakes, logging, and resume evidence restrictions (lines 89–101).
- **FACT:** Documented commands: `python -m supervisor.supervisor --demo`; `python -m unittest discover -s tests`; Linux cron examples for collector, Pi agent, digger, judge, supervisor; single-machine and remote-Pi configuration; provider setup using .env (lines 103–139).
- **FACT:** README states tests number 92 (line 105); this count is **[UNVERIFIED]** until test suite is read and run.
- **FACT:** README's layout lists all Pi and agent modules and supervisor files; next items are more boards/scrapers and reply-rate statistics (lines 141–154).
- **INFERENCE:** README is a useful high-level map but it is not authoritative for implementation. Several operational/security claims (e.g. Claude tool restrictions, no send endpoint, test count, cron cadence) need code/test corroboration in later batches.
- **[UNVERIFIED]:** Exact README claims versus current code: cron schedules, collector board coverage, Claude sandbox semantics, Gmail draft-only guarantee, all 92 tests, and whether the claimed single-writer file ownership is enforced.

### agent/notify.py (42 lines)
- **FACT — purpose/API:** Minimal ntfy client. Public functions `send(topic, title, body, server="https://ntfy.sh", click="")` and `poll(topic, server="https://ntfy.sh", get=_get_text)`; private `_get_text(url)`; constants `LIMIT=3900` (lines 1–42).
- **FACT — dependencies:** Standard library `json`, `urllib.parse`, `urllib.request`. No third-party package, env var, database, or local persistence.
- **FACT — send behavior:** UTF-8 encodes body; truncates over 3900 bytes while decoding with errors ignored and appends a note directing to digest.md; sets ASCII Title and Tags headers; includes Click header only for http(s) links and percent-encodes unsafe characters; POSTs to `{server}/{topic}` with 20-second timeout; returns HTTP status (10–25).
- **FACT — poll behavior:** GETs `{server}/{topic}/json?poll=1&since=all`; reads at most 500,000 bytes; splits newline-delimited JSON; ignores malformed JSON; returns (id,message) pairs only for event=message (28–42).
- **FACT — errors:** urllib HTTP/network/timeouts propagate from send and _get_text; JSON decode errors in individual poll lines are ignored. Supervisor catches exceptions around notification operations.
- **INFERENCE — risks:** Topic is a bearer-like secret as module docstring says; URLs are assembled directly from server/topic without explicit validation. Byte truncation is UTF-8-safe via ignore, but the appended suffix can make the final payload exceed LIMIT slightly. Poll cap can truncate a large response. [UNVERIFIED] Whether ntfy's current API/header semantics match the installed service behavior.

### agent/picks.py (102 lines)
- **FACT — purpose/API:** Validates Claude-proposed picks against candidate map and formats digest/notifications. Public functions: `validate(raw_text,candidates)`, `show_date(posted)`, `follow_up_lines(due)`, `digest(rows,today,extra_lines=())`, `messages(rows,today)`; private `_headline`, `_details`; constants `MAX_PICKS=10`, `EMAIL`, `REPLY_HELP` (1–102).
- **FACT — dependencies:** Standard library json and re only. No environment, DB, filesystem, or network calls.
- **FACT — validation:** Parses JSON; malformed JSON returns no picks plus a problem. Reads dict key "picks" or defaults to empty; requires candidate key to exist; drops unknown keys, duplicate keys, and empty hooks; accepts contact email only if regex-valid and literal email occurs in candidate description; otherwise strips email and records problem; returns at most 10 records with key/why/hook/contact_name/contact_email (13–43).
- **FACT — formatting:** Missing posted date becomes "date not listed"; follow-up text identifies waiting tracker rows and suggests replying followed; digest contains title/location/date, why, draft status, URL, and reply instructions; phone messages comprise a summary plus one notification per pick (46–102).
- **INFERENCE — validation edge risks:** The validator assumes each pick is mapping-like; a non-object item can raise AttributeError. An unhashable key can raise TypeError during dictionary membership. A malformed top-level "picks" value can raise TypeError. These are malformed-model-output robustness gaps, not proven exploitable externally.
- **[UNVERIFIED]:** Exact alignment with Claude prompt and tests.

### agent/rank.py (105 lines)
- **FACT — purpose/API:** Cheap keyword pre-ranking before Claude review. Public `score(job)`, `too_old(job,today,max_age_days)`, `shortlist(jobs,exclude_keys,n=30,profile=None,verdicts=None,today=None,max_age_days=30,applied_companies=())`; private `_same_posting(job)`; constants POSITIVE, GRAD_TERMS, INTERN_WORD, NEGATIVE, YEARS (1–105).
- **FACT — dependencies:** Standard library re and datetime.date; internal `agent.eligibility`, `agent.tracker`; imports `is_internship` from `pi.fetch_jobs` (5–7).
- **FACT — scoring:** Positive terms score title at 3x or description at 1x; intern matching uses word-boundary regex; graduate/new-grad bonus applies only when title also contains intern; title-only negative terms penalize senior/non-target roles; experience-year regex applies penalties (9–66).
- **FACT — shortlist filters:** Excludes explicit keys, judge verdict "no", deterministic eligibility failures, non-internship jobs when profile.internships_only, postings older than max_age_days, and companies already applied to. Keeps only positive scores, sorts descending by score then posted date, de-duplicates same company/title/location/description, and returns first n (76–105).
- **FACT — date behavior:** Missing/unreadable posted date is not considered old; max_age_days=None disables age filtering (68–74).
- **INFERENCE — architectural coupling:** Agent ranking imports a predicate from Pi collector module, coupling domain ranking to data-collection implementation. Inspecting pi.fetch_jobs next will show whether this causes import side effects or circular dependencies.
- **INFERENCE — ranking risks:** Keyword scoring is not semantic; terms can over/under-score context. Negative terms are title-only. Duplicate identity uses full normalized description and may fail to merge materially identical postings with different description text. Missing dates are retained by design.
- **[UNVERIFIED]:** Weight calibration, intended role scope (README says internships/early-career), tests and actual collector import side effects.

### agent/tracker.py (95 lines)
- **FACT — purpose/API:** Single CSV job pipeline tracker. Public `company_id(name)`, `applied_companies(rows)`, `read(path)`, `write(path,rows)`, `next_id(rows)`, `parse_updates(text)`, `apply_updates(rows,updates,today)`, `follow_ups(rows,today,after_days)`; constants PIPE_COLS, YOUR_COLS, COLUMNS, STATUSES, WAITING, APPLIED, LINE (1–95).
- **FACT — schema:** Columns are id,key,company,title,location,url,posted,picked_on,why,hook,draft,status,updated_on,notes. Pipeline columns are code/Claude-managed; status/updated_on/notes are user-managed by updates.
- **FACT — status model:** statuses = sent, skip, applied, followed, replied, interview, rejected, offer. WAITING = sent/applied. APPLIED set includes applied/followed/replied/interview/rejected/offer, so any of those statuses excludes company from future shortlist.
- **FACT — persistence:** read uses csv.DictReader; missing file returns empty list. write creates temp file in same parent directory, writes header/rows, then os.replace for atomic replacement (roughly lines 25–43). No DB or env vars.
- **FACT — updates:** company_id lowercases and removes non-alphanumeric characters; parse_updates accepts one numeric ID + valid status + optional note; blank/comment lines ignored; apply_updates mutates matching rows, updates date, appends note with " | ", and reports unknown IDs (47–82).
- **FACT — follow-ups:** only sent/applied rows considered; invalid/missing updated_on skipped; emits rows whose elapsed days >= after_days (85–95).
- **INFERENCE — data integrity risks:** write assumes parent directory exists and doesn't clean up temp file if writing fails before os.replace. CSV duplicate IDs collapse in apply_updates lookup to last row. No concurrency lock is implemented here; README's one-writer assumption must be checked against runtime scheduling.
- **[UNVERIFIED]:** CSV compatibility with external outreach tool, test coverage, behavior with malformed rows and concurrent processes.

## 5. Batch 2 cross-file observations
- **FACT:** The supervisor's tracker/status flow delegates CSV schema and status logic to agent.tracker, and message rendering to agent.picks.
- **FACT:** Supervisor's ranking call uses agent.rank.shortlist; rank in turn calls eligibility, tracker, and Pi collector's is_internship predicate.
- **INFERENCE:** A change to internship detection in Pi collector can change supervisor shortlist behavior even without editing agent/rank.py.
- **[UNVERIFIED]:** Full end-to-end schema agreement among Claude prompt, picks validator, tracker rows, collector job records, and tests remains pending.
