# YAJA Project Knowledge

> Audit target: AravindSAsok/YAJA, source snapshot on `main` at tree commit `d3ce77c8d09602dc1a9e0ed6e07174e6c5d6424a`. All 25 files present in that source snapshot were inspected. The PR branch adds three documentation files (`AGENTS.md`, `docs/PROJECT_KNOWLEDGE.md`, `docs/CHANGELOG.md`); the updated branch-wide literal search covers all 28 tracked files. Findings use FACT for directly observed source, INFERENCE for reasoned conclusions, and [UNVERIFIED] for gaps. This follow-up branch changes only the three identifier declarations listed below and adds regression tests; the original main snapshot remains the historical audit baseline.

## 1. Inventory and coverage

GitHub recursive tree response: truncated=false. 25 tracked source-snapshot files, no binary/image/build-output/dependency-folder entries. No lockfiles or dependency manifests appeared in the source-snapshot tree; dependency versions remain [UNVERIFIED].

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
| 12 | demo/sample_backlog.jsonl | READ | 4 |
| 13 | demo/sample_resume.md | READ | 4 |
| 14 | pi/companies.json | READ | 3 |
| 15 | pi/digger.py | READ | 3 |
| 16 | pi/digger_seed.txt | READ | 3 |
| 17 | pi/fetch_jobs.py | READ | 3 |
| 18 | pi/judge.py | READ | 3 |
| 19 | pi/llm.py | READ | 3 |
| 20 | pi/pi_agent.py | READ | 3 |
| 21 | run_supervisor.cmd | READ | 1 |
| 22 | supervisor/__init__.py | READ | 1 |
| 23 | supervisor/claude_task.md | READ | 1 |
| 24 | supervisor/supervisor.py | READ | 1 |
| 25 | tests/test_pipeline.py | READ | 4 |

**Batch plan:** Batch 1 (10 files: config, entrypoint, supervisor prompt, package initializers, first core utilities) complete. Batch 2 (5 files: README and remaining agent modules) complete. Batch 3 (7 Pi-side modules/data files) complete. Batch 4 (3 files: demo fixtures and test suite) complete. All 25 source-snapshot files have now been inspected. This order keeps config/entrypoints ahead of core, Pi data, and tests.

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
- **[UNVERIFIED]:** Exact README claims versus current code: cron schedules, collector board coverage, Claude sandbox semantics, Gmail draft-only guarantee, and whether the claimed single-writer file ownership is enforced. README's 92-test count describes the pre-follow-up test snapshot; this branch has 95 test methods.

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


## 6. Batch 3 findings — Pi collector, discovery, judge, model client

### pi/companies.json (1,425 lines)
- **FACT:** Valid JSON configuration with top-level `location_words` (12 entries) and `companies` (280 entries). Every company record contains `name`, `source`, `slug`.
- **FACT:** Supported source distribution: 77 Greenhouse, 21 Lever, 37 Ashby, 132 Workday, 9 SmartRecruiters, 3 Oracle, 1 Amazon.
- **FACT:** Five company names are duplicated: KLA, marvell, visa, equifax, paloaltonetworks. There are no duplicate (source, slug) pairs (case-insensitive) in this file.
- **FACT:** Location words are India, Bengaluru, Bangalore, Mumbai, Pune, Delhi, Gurgaon, Gurugram, Hyderabad, Noida, Chennai, remote.
- **FACT:** Used by `pi/fetch_jobs.py` as collector config and by `pi/digger.py` / `pi/pi_agent.py` as mutable company/location configuration.
- **INFERENCE:** Duplicate company names with distinct slugs may be deliberate for multiple boards/tenants; names alone are not unique identifiers. The duplicate names have distinct source/slug entries in this dataset.
- **[UNVERIFIED]:** Live validity of board slugs, company identities, board availability, and whether every configured source is currently reachable. No live API calls were made during this code audit.

### pi/digger.py (384 lines)
- **FACT — purpose:** Discovers companies and supported public job boards missing from fixed company config. Uses Bing HTML search snippets, visits company-owned pages, detects supported ATS board URLs, validates boards by fetching postings and checking India jobs, then appends accepted boards to companies.json (docstring 1–15; main flow 229–364).
- **FACT — API:** `public_url(url)`, `http_text(url,limit=1_500_000)`, `_strip(s)`, `unbing(link)`, `bing_search(query,fetch=http_text)`, `detect_boards(text)`, `job_links(text,base,keyword=True)`, `ask_json(system,user,max_tokens=300)`, `model_pick_links(ask,company,links)`, `model_company_names(ask,results)`, `own_site_results(company,results)`, `verify_board(source,slug,fetch=fetch_jobs.fetch)`, `registrable(host)`, `candidate_pages(company,own)`, `find_boards(company,search,fetch,ask,max_fetches=8)`, `load_json(path,default)`, `save_json(path,data)`, class `Budget`, `due(state,name,now)`, `run(...)`, `main()`.
- **FACT — dependencies:** Standard library argparse, base64, html, ipaddress, json, re, socket, sys, time, urllib.parse/request, datetime/timedelta/timezone, pathlib. Internal imports `fetch_jobs` and `llm` after adding Pi directory to sys.path (17–34).
- **FACT — external services:** Bing HTML search at bing.com; company websites; ATS APIs via fetch_jobs; configured LLM providers via llm.chat. No API key is needed for Bing in this implementation (98–110, 157–160).
- **FACT — safe URL handling:** `public_url` permits only HTTP(S) hostnames resolving exclusively to global IP addresses; custom redirect handler revalidates redirect destination; `http_text` checks before request and uses 25-second timeout (54–79).
- **FACT — board discovery:** Recognizes Greenhouse, Lever, Ashby, SmartRecruiters URL patterns and Workday tenant/site URLs (114–139). Searches same-site career links, can ask model to choose up to two links, and verifies board with job count and India-location count (142–207).
- **FACT — state/config:** Reads companies.json and digger_state.json; stores company check timestamps/status/detail and daily search count; atomic-ish JSON save via temp file then replace (265–297). Search budget 40/day, spaced 4 seconds; recheck intervals: added 365 days, none 21 days, error 3 days (36–39, 278–297).
- **FACT — run behavior:** optional discovery uses five fixed queries; otherwise reads seeds; processes up to max_companies (default 12); only adds a company when supported board has jobs and India jobs (Workday accepted if total>0 even when india count=0); writes state, pi_outbox and pi_log (300–364).
- **FACT — CLI:** `python3 pi/digger.py [data_dir] [--discover] [--only "A,B"] [--max 12]`; `--only` forces requested names through due check and prevents seed/discover append (367–384).
- **FACT — fixed in `fix/undefined-identifiers`:** The declaration at line 36 is now `UA`, matching the reference in `http_text` at line 76. The previous mismatch caused `NameError` on the HTTP fetch path; the new `DiggerTests.test_http_text_uses_the_declared_user_agent` regression test exercises the request-header path without network access.
- **INFERENCE — security/robustness risks:** DNS is resolved once for validation and again by urllib during connection, leaving a DNS-rebinding/time-of-check-to-time-of-use concern. Host validation rejects any DNS answer that is not global, but does not pin the resolved address. HTML parsing is regex-based and may miss changed markup. Model output JSON extraction uses greedy braces. Workday verification intentionally accepts boards with jobs even if India count is zero.
- **[UNVERIFIED]:** Live Bing HTML structure, ATS patterns against current sites, DNS behavior in target runtime, model response quality, and actual scheduled invocation.

### pi/digger_seed.txt (49 lines)
- **FACT:** Plain-text seed list with 46 company names (comments/blank lines excluded), including Indian employers and global technology/engineering companies; passed to digger run when no `--only` override is used.
- **FACT:** File says digger checks a company's own careers page for supported Greenhouse, Lever, Ashby, Workday, or SmartRecruiters board and only adds it when India jobs exist (lines 1–2).
- **FACT:** No code, environment variables, external APIs, or secrets.
- **[UNVERIFIED]:** Whether every seed still has a live company-owned careers site or matching ATS board.

### pi/fetch_jobs.py (459 lines)
- **FACT — purpose:** Standard-library job collector for Greenhouse, Lever, Ashby, Workday, SmartRecruiters, Oracle Recruiting, and Amazon public careers search. Normalizes results into a common job record and appends new records to JSONL backlog (docstring 1–14).
- **FACT — API:** `_get(url)`, `_post(url,payload)`, `_plain(text,limit)`, `_iso_ms(ms)`, `_lever_text(raw)`, `normalize(source,company,raw)`, `is_internship(job)`, `worth_reading(title)`, `_find_facet(nodes,wanted,param=None)`, `_india_places(nodes,param=None,found=None)`, `workday_jobs(...)`, `smartrecruiters_jobs(...)`, `oracle_jobs(...)`, `_oracle_text(d)`, `_amazon_date(text)`, `amazon_jobs(...)`, `hydrate(job,getter=_get)`, `fetch(source,company)`, `location_ok(loc,words)`, `load_keys(path)`, `run(cfg,data_dir,...)`, `fetcher_for(cfg)`, `main()`.
- **FACT — dependencies:** Python standard library html, json, re, sys, time, urllib.error/request, datetime/timezone, pathlib.Path. No third-party imports, no env vars, no database.
- **FACT — board APIs:** Greenhouse boards API; Lever postings API; Ashby posting API; Workday CXS jobs and detail endpoints; SmartRecruiters postings/detail endpoints; Oracle Recruiting REST endpoints; Amazon jobs search JSON endpoint (161–355, 287–313, 338–355).
- **FACT — common normalized fields:** key, company, title, location, url, posted, updated, description. List-only boards add detail_url/detail_kind until hydrated; optional level, posted_note; run adds company_name and fetched timestamp (70–95, 193–207, 211–232, 257–263, 303–309, 316–335, 415–417).
- **FACT — filtering:** `is_internship` trusts title, explicit level="internship", or description prefix "Job type: intern"; it does not count incidental mentions (112–117). Large boards skip senior titles and mostly request descriptions for tech titles; internship title can pass unless clearly another field (101–125). SmartRecruiters skips selected seniority IDs (128–132, 211–232).
- **FACT — Workday behavior:** Searches intern/graduate/new grad/entry level, paginates up to 10 pages per query, discovers India facet or India place IDs, then creates detail URL records; default detail caps 30 and 11-second delay (99–100, 128–130, 161–208).
- **FACT — persistence/rate handling:** Backlog JSONL append-only and de-duplicated by key loaded from existing file; per-board detail caps; one retry after 429 with 65-second wait, then blocks that board for remainder of run; errors on one company don't stop other companies (378–436).
- **FACT — location behavior:** accepts if any configured non-remote location word appears in location; otherwise accepts only exact global remote labels; remote explicitly tied to a non-India country is excluded (358–367).
- **FACT — CLI/config:** `python3 pi/fetch_jobs.py [data_dir]`; loads companies.json from Pi module directory; config also supports `internships_only` and `detail_caps` (378–459).
- **INFERENCE — risks:** Existing malformed JSONL line causes load_keys to raise and abort the run before per-company handling. Description request budget is consumed only after successful hydration. `location_ok` uses substring matching for city words and can accept accidental matches. Backlog append is not atomic across the whole batch; interrupted write may leave a partial final line (readers generally handle malformed lines differently).
- **[UNVERIFIED]:** Current public API schemas, board rate limits, actual completeness/accuracy of job fields, and integration tests.

### pi/judge.py (100 lines)
- **FACT — purpose:** Local LLM title-only first filter; explicit "no" is used to drop a role; unclear/model failure leaves it for later retry (docstring 1–13).
- **FACT — API:** `ask_model(title)`, `read_jsonl(path)`, `parse(answer)`, `run(data_dir,ask=ask_model,limit=600,clock=time.monotonic,now=None)`, CLI `python3 pi/judge.py [data_dir] [--limit 600]`.
- **FACT — dependencies:** Standard library argparse, json, sys, time, urllib.request (urllib.request is not referenced later in the file), datetime/timezone, pathlib; imports sibling `llm`.
- **FACT — prompt:** Student graduating 2028, software/ML/AI/data/security engineering; rejects non-engineering and senior roles; one-word yes/no (29–36).
- **FACT — persistence:** Reads backlog.jsonl, appends verdicts.jsonl with key/v/title and pi_log.jsonl event; reuses verdict by lowercased title for repeated titles (43–91).
- **FACT — failure behavior:** malformed JSONL lines skipped; model exception stops current run and logs short error; unparseable answer increments unclear and is not persisted, so retried later; limit defaults 600.
- **FACT — fixed in `fix/undefined-identifiers`:** The declaration at line 26 is now `MAX_SECONDS`, matching the use in `run` at line 70. The previous mismatch raised `NameError` when at least one todo job was present; `JudgeTests.test_run_uses_the_declared_time_limit_constant` now exercises that path offline.
- **INFERENCE — semantic caveat:** Reusing a prior verdict by title assumes identical title means identical role classification across companies and locations. The prompt is hard-coded to a 2028 student and is not user-profile-configurable.
- **[UNVERIFIED]:** Prompt benchmark claim (44/45), runtime local model availability, actual call count/cost and cron cadence.

### pi/llm.py (102 lines)
- **FACT — purpose:** Standard-library multi-provider LLM HTTP client with sequential fallback (docstring 1–4).
- **FACT — API:** `_load_dotenv()`, `_request(url,payload,headers=None,timeout=90)`, `_openai_compatible(provider,system,user,max_tokens,timeout)`, `_gemini(system,user,max_tokens,timeout)`, `chat(system,user,max_tokens=300,timeout=90)`.
- **FACT — env vars:** `LLM_PROVIDERS`; `GEMINI_API_KEY`, `GEMINI_MODEL`; `GROQ_API_KEY`, `GROQ_MODEL`; `OPENROUTER_API_KEY`, `OPENROUTER_MODEL`, `OPENROUTER_SITE`, `OPENROUTER_APP_NAME`. Loads root .env only when key is not already present in process environment (17–29, 43–77, 80–101).
- **FACT — external APIs:** Google Gemini generateContent endpoint; Groq OpenAI-compatible chat completions; OpenRouter chat completions. Defaults: Gemini gemini-2.5-flash; Groq llama-3.3-70b-versatile; OpenRouter meta-llama/llama-3.3-70b-instruct. Provider order defaults gemini,groq,openrouter (43–77, 80–90).
- **FACT — error handling:** HTTPError response body limited to 2000 bytes and wrapped in RuntimeError; any provider exception or empty response is recorded and next provider tried; raises RuntimeError if all fail (32–40, 80–102).
- **INFERENCE — risks:** Provider exception strings may include response details and are included in final aggregate exception; callers may log these. Gemini response parsing assumes candidates/content/parts structure and can raise KeyError/IndexError. .env parser is intentionally minimal and does not support export syntax, interpolation, or inline comments.
- **[UNVERIFIED]:** Provider model availability, quotas, endpoint compatibility and actual response schemas at runtime.

### pi/pi_agent.py (158 lines)
- **FACT — purpose:** Processes Claude-authored Pi inbox lines with an LLM-produced constrained JSON action list; code validates actions before modifying companies.json (docstring 1–9).
- **FACT — API:** `ask_model(message)`, `slug_candidates(name)`, `find_board(name,fetcher=fetch_jobs.fetch)`, `apply(actions,cfg,fetcher=fetch_jobs.fetch)`, `unanswered(message,actions)`, `new_messages(inbox,seen_file)`, `run(data_dir,cfg_path,ask=ask_model,fetcher=fetch_jobs.fetch,now=None)`, CLI `python3 pi/pi_agent.py [data_dir]`.
- **FACT — dependencies:** Standard library hashlib, json, re, sys, urllib.request (urllib.request appears unused), datetime/timezone, pathlib; sibling fetch_jobs and llm.
- **FACT — allowed actions:** add_company (only if a board with jobs is found among Greenhouse/Lever/Ashby), remove_company (only existing company), add_location (letters-only 3–30 chars). At most 10 actions are applied (62–100).
- **FACT — inbox/idempotency:** Handles lines beginning `- [claude`; SHA-1 prefix 16 chars is seen marker; writes replies to pi_outbox.md, seen hashes to pi_inbox_seen.txt, and log to pi_log.jsonl (103–151).
- **FACT — error behavior:** Per-message exceptions become @claude error reply; message is still marked seen and not retried automatically (132–150). JSON parsing failures in ask_model propagate into this per-message handler.
- **FACT — fixed in `fix/undefined-identifiers`:** The declaration at line 23 is now `SYSTEM`, matching the reference in `ask_model` at line 39. The previous mismatch raised `NameError`; `PiAgentTests.test_ask_model_uses_the_declared_system_prompt` exercises the model-call wrapper with a mocked response and no real API request.
- **INFERENCE — security/data risks:** Company additions are checked for board existence but do not validate company identity against the discovered board; model action shape can trigger exceptions (for example non-dict actions). Inbox hash based on full line means identical messages are deduplicated even if appended again later; changed timestamps make them distinct.
- **[UNVERIFIED]:** Runtime behavior, local model server, real board discovery, and whether Pi scripts are scheduled with expected working directory.

## 7. Batch 3 cross-file observations
- **FACT:** `agent.rank` imports `is_internship` from `pi.fetch_jobs`, and `pi.fetch_jobs` has no import-time network call; the coupling itself does not trigger an API request during import.
- **FACT:** The Pi model client is shared by digger, judge, and pi_agent; provider selection and secrets are centralized in pi/llm.py.
- **FACT:** The original main snapshot contained three identifier mismatches in digger.py, judge.py and pi_agent.py. They are corrected on branch `fix/undefined-identifiers`; see the per-file notes and regression tests below.
- **INFERENCE:** These three migration-like defects likely indicate a broad find/replace or rename regression, but the cause cannot be established from current source alone.
- **[UNVERIFIED]:** Whether current main has tests that catch these defects; test suite is next batch.



## 8. Batch 4 findings — fixtures and tests

### demo/sample_backlog.jsonl (5 lines)
- **FACT:** Four JSONL records: Machine Learning Intern in Bengaluru with contact email, Senior Sales Director in Mumbai, Security Research Intern in Pune, and Software Engineer New Grad with Remote location. Each includes key, company/company_name, title, location, URL, posted/updated, description and fetched timestamp (lines 1–4).
- **FACT:** File ends with a newline after the fourth JSON record; Python splitlines() does not produce an extra blank record for a single trailing newline. Supervisor.backlog also explicitly skips whitespace-only lines (supervisor/supervisor.py:147–153), so this fixture does not exhibit the suspected blank-line parsing defect.
- **FACT:** URLs/employer/contact data are illustrative example.com/sample values, not live job postings.
- **[UNVERIFIED]:** Demo command end-to-end success still requires execution; no runtime command was run.

### demo/sample_resume.md (3 lines)
- **FACT:** Demo-only sample resume says Student, PyTorch image classifier with verified 90% accuracy, and FastAPI service on Raspberry Pi (lines 1–2).
- **FACT:** No personal user resume or secrets are present.
- **[UNVERIFIED]:** Whether the sample content is sufficient for all prompt instructions; no live Claude run performed.

### tests/test_pipeline.py (1,144 lines)
- **FACT — structure:** One unittest module, 30 test classes, 95 methods named `test_*` (92 existing plus three identifier-regression tests) (tests/test_pipeline.py:1–1144). README's earlier count of 92 describes the pre-follow-up snapshot.
- **FACT — imports:** Standard library json, sys, tempfile, unittest, datetime, pathlib; imports all agent modules, Pi digger/judge/fetch_jobs/pi_agent, and Supervisor (1–16). No third-party test dependency declared in this file.
- **FACT — execution:** `python -m unittest discover -s tests` per README; module also supports direct unittest.main() (1096–1098).
- **FACT — areas tested:** Board normalization and location filtering; dedupe and per-board failure; Workday facets/pagination; SmartRecruiters/Oracle/Amazon hydration; 429 retry/caps; digger URL parsing/SSRF guard/board detection/validation/budget; rank and internship filters; pick validation; tracker updates; excerpt clipping; eligibility; Pi action validation/idempotency; judge title dedupe/retry semantics; supervisor scheduling/cap/STOP/context/tracker; Claude deny rules; secret scrubbing; Pi sync timeout; ntfy polling/replies/digest splitting/click URLs; follow-ups; max-age; applied-company exclusion (25–1093).
- **FACT — dependency injection:** Tests heavily inject fake fetchers, model functions, clocks, runners and HTTP functions, so most tests avoid live network/provider/Claude/Gmail/ntfy calls.
- **FACT — regression coverage added:** `DiggerTests.test_http_text_uses_the_declared_user_agent`, `JudgeTests.test_run_uses_the_declared_time_limit_constant`, and `PiAgentTests.test_ask_model_uses_the_declared_system_prompt` directly exercise the three previously broken paths with mocked/offline dependencies. They are designed to raise NameError against the pre-fix declarations. Execution status is recorded as [UNVERIFIED] until the suite is run.
- **FACT — untested visible paths:** No test class directly exercises `pi.llm.chat` provider order/fallback or real provider response parsing. The digger tests pass injected `fetch`, so they do not execute `http_text` and do not catch UA mismatch. PiAgentTests inject `ask`, so they do not execute ask_model and do not catch SYSTEM mismatch.
- **INFERENCE — coverage limitation:** Tests focus on deterministic unit behavior and injected boundaries; they do not establish compatibility with current external ATS/ntfy/provider/Claude CLI APIs or real deployment scheduling.
- **[UNVERIFIED]:** Actual test pass/fail report, Python version compatibility, coverage percentage, integration behavior and timing. No test command was executed because this audit used GitHub file access, not an executable clone.

## 9. End-to-end architecture (source-derived)

### What the project does
- **FACT:** YAJA is a file-backed job discovery and candidate-review pipeline aimed by its current prompts/rules at student, internship and entry-level engineering/data opportunities (README.md:1–48; pi/judge.py:28–36; agent/rank.py; supervisor/claude_task.md).
- **FACT:** It separates broad public job collection (Pi-side Python) from shortlist/review and user interaction (laptop-side supervisor). LLMs are used for title filtering, small company/link extraction actions, and final candidate judgment; deterministic code validates/filters and persists state.
- **INFERENCE:** There are two operational nodes: a Raspberry Pi (collector/discovery/judge/inbox agent) and a laptop (supervisor/Claude/outreach/ntfy). Local-only mode exists via `local_data_dir` and `demo`, but actual deployment topology is configuration-dependent.

### Stack and versions
- **FACT:** Python source uses standard-library modules only for tracked runtime modules (imports enumerated above). No requirements file, pyproject.toml, setup.py, Pipfile or lockfile exists in the 25-file tree.
- **FACT:** Integrations include public ATS HTTP APIs, Bing HTML search, Gemini/Groq/OpenRouter HTTP APIs, Claude CLI, scp, ntfy HTTP endpoints, and external outreach module.
- **[UNVERIFIED]:** Exact Python version, OS, Raspberry Pi model, local inference server/model/version, Claude CLI version, scp version, and any runtime requirements of external outreach module. No dependency lockfile exists.

### Architecture diagram

```mermaid
flowchart TD
  subgraph PI["Pi-side jobs"]
    C["companies.json + location_words"]
    F["fetch_jobs.py: ATS collection"]
    B["backlog.jsonl"]
    D["digger.py: Bing + careers pages"]
    S["digger_seed.txt"]
    J["judge.py: title-only LLM verdict"]
    V["verdicts.jsonl"]
    A["pi_agent.py: Claude inbox actions"]
    L["llm.py: Gemini / Groq / OpenRouter"]
    O["pi_outbox.md / pi_log.jsonl"]
    C --> F --> B
    S --> D
    D --> C
    B --> J
    J --> L
    J --> V
    A --> L
    A --> C
    A --> O
    D --> O
    F --> O
  end
  subgraph LAPTOP["Laptop-side supervisor"]
    SY["supervisor.py: sync + merge updates"]
    R["rank.py + eligibility.py + tracker.py"]
    E["excerpt.py + candidates.md"]
    CL["Claude CLI + claude_task.md"]
    P["picks.py validation"]
    T["tracker.csv / state files"]
    N["notify.py -> ntfy"]
    X["outreach subprocess (external module)"]
    SY --> R --> E --> CL --> P --> T
    T --> N
    T --> X
  end
  B --> SY
  V --> SY
  O --> SY
  SY -->|"pi_inbox.md"| A
  N -->|"phone replies via ntfy"| SY
```

### Main flow, step by step
1. **Collection:** `pi/fetch_jobs.py` reads `pi/companies.json`, calls public ATS endpoints, filters locations and optionally internships, hydrates list-only records subject to per-board caps, de-duplicates by key against `backlog.jsonl`, then appends jobs and operational notes.
2. **Company discovery:** `pi/digger.py` uses Bing snippets/seeds, identifies a company's own career page, detects supported ATS links, fetches board listings to verify postings and India availability, then adds board config and state.
3. **Title pre-filter:** `pi/judge.py` reads backlog, asks one LLM question per unseen title (reuses same-title verdicts), appends yes/no verdicts; unclear answers are not stored.
4. **Sync:** laptop `Supervisor.pull_from_pi` copies backlog, Pi notes and verdicts from remote host via scp or local data directory; laptop can push `pi_inbox.md` back.
5. **User/phone updates:** supervisor parses `my_updates.md`; optionally polls ntfy reply topic, parses status updates, updates CSV tracker, de-duplicates ntfy message IDs, and sends confirmation.
6. **Eligibility/ranking:** supervisor excludes tracked/reviewed keys; rank applies explicit "no" verdict, eligibility rules, internship-only profile option, max age and applied-company filters; positive-score jobs are sorted and deduplicated; shortlist size comes from config.
7. **Context preparation:** excerpts are clipped to configured character count while retaining beginning plus likely requirements; profile, recent tracker summary and Pi notes are written to Claude context.
8. **Final review:** Claude CLI reads task prompt and context, writes picks/state/schedule/Pi inbox/chat files; no shell/web/agent tools are permitted in invocation args according to code.
9. **Validation and tracking:** picks validator checks candidate keys, duplicate keys, hooks, email evidence and max 10 picks; accepted picks become tracker rows; all shown shortlist keys are marked reviewed.
10. **Outreach/notifications:** configured external outreach subprocess can create Gmail drafts or mark drafts sent; supervisor creates digest and per-pick ntfy notifications and sends follow-up reminders.
11. **Scheduling:** schedule.md stores next wake; hard cap of four supervisor wakes per day; zero picks can trigger retry based on retry gap/cutoff; STOP file halts processing.

### Data models and persistence
- **Job record:** key, company, title, location, url, posted, updated, description; optional company_name, fetched, level, posted_note, detail_url, detail_kind. No relational DB.
- **Pi JSONL files:** backlog.jsonl, verdicts.jsonl, pi_log.jsonl; append-oriented records.
- **Company config JSON:** location_words plus company records {name,source,slug}; digger mutates this config.
- **Digger state JSON:** companies keyed by lowercase name with checked/status/detail; searches date/count.
- **Laptop CSV tracker:** id,key,company,title,location,url,posted,picked_on,why,hook,draft,status,updated_on,notes.
- **Supervisor workspace:** markdown files state/chat/schedule/candidates/digest/recent_updates/pi_notes/my_updates/pi_inbox/pi_outbox; JSON picks; marker files reviewed, phone_seen, followups_sent, Pi note line marker; JSONL log; CSV outreach contacts.
- **[FACT]:** No database tables, migrations, SQL schema or ORM are present in the tracked repository.

### Endpoints, webhooks, jobs and commands
- **HTTP endpoints:** This is not a web server; there are no inbound HTTP routes or webhooks in the tracked code.
- **Outbound HTTP:** Greenhouse boards API, Lever postings API, Ashby job board API, Workday CXS jobs/details, SmartRecruiters postings/details, Oracle recruitingCEJobRequisitions/details, Amazon search JSON, Bing search HTML, Gemini generateContent, Groq/OpenRouter chat completions, ntfy publish and JSON poll endpoints.
- **CLI commands:** `python -m supervisor.supervisor [--config PATH] [--force] [--demo]`; `python3 pi/fetch_jobs.py [data_dir]`; `python3 pi/judge.py [data_dir] [--limit 600]`; `python3 pi/digger.py [data_dir] [--discover] [--only "A,B"] [--max 12]`; `python3 pi/pi_agent.py [data_dir]`; `python -m unittest discover -s tests`; Windows `run_supervisor.cmd`.
- **Scheduled jobs:** README documents cron examples for collector, judge, digger, Pi agent and supervisor (README.md:103–139). Actual installed cron/Task Scheduler definitions are not tracked: [UNVERIFIED].
- **Auth:** Public board/search APIs are unauthenticated in code; Gemini uses query-string API key; Groq/OpenRouter use bearer token; ntfy topic is topic-based capability; Claude CLI uses local CLI account; scp uses host's configured SSH authentication; external outreach handles Google OAuth outside this repo. No inbound route auth exists.

### Environment variables and configuration
- **LLM env:** LLM_PROVIDERS, GEMINI_API_KEY, GEMINI_MODEL, GROQ_API_KEY, GROQ_MODEL, OPENROUTER_API_KEY, OPENROUTER_MODEL, OPENROUTER_SITE, OPENROUTER_APP_NAME (pi/llm.py:43–101).
- **Supervisor env:** JOB_AGENT_CONFIG (supervisor/supervisor.py:442–445).
- **JSON config:** config.json (ignored, copied from config.example.json) keys documented above; Pi board config companies.json; optional digger state and local data directory.
- **Secret handling:** .env, config.json, token/client JSON files and OAuth credentials are gitignored; supervisor scrubs selected Google sign-in/token fields in subprocess output. **INFERENCE:** Scrubbing is regex-based and cannot guarantee removal of every possible secret format.

### Third-party integrations
- Job boards: Greenhouse, Lever, Ashby, Workday, SmartRecruiters, Oracle Recruiting, Amazon.
- Search: Bing HTML results.
- LLM API providers: Google Gemini, Groq, OpenRouter.
- Local final reviewer: Claude CLI.
- Notifications/replies: ntfy.
- Remote transfer: scp/SSH.
- Outreach: external `outreach` Python module and Google OAuth/Gmail, not included in this repo.

### Install/run/test/build/deploy
- **FACT:** No build system or package installer manifest is present. Standard library is used by the checked-in Python runtime code.
- **Commands documented in README:** copy config.example.json to config.json and .env.example to .env; configure paths and providers; run `python -m supervisor.supervisor --demo`; run `python -m unittest discover -s tests`; schedule Pi and supervisor commands via cron as shown in README.md:103–139.
- **[UNVERIFIED]:** Exact installation steps for Claude CLI, local model server, Pi OS, scp/SSH, outreach module, cron environment and Google OAuth. No deployment script/container is tracked.

### Conventions and modification guidance
- Keep collector output source-grounded; missing dates remain empty, never fabricated.
- Preserve stable job keys and JSONL schema; update consumers/tests when changing fields.
- Keep network/model boundaries injectable for deterministic tests.
- Keep model tasks narrow; validate every model-generated action/pick in deterministic code.
- Keep one writer per state file as documented in module docstrings; coordinate changes to ownership/merge behavior.
- Do not add secrets or runtime state to Git; preserve .gitignore and protected-path rules.
- Maintain tests in tests/test_pipeline.py; use unittest and temporary directories/fakes.
- Treat supervisor/claude_task.md as runtime policy.
- **[UNVERIFIED]:** No formal formatter, linter, type checker, naming convention, or CI workflow is present in the tracked file inventory.

### Test coverage and gaps
- 95 test methods exist statically (92 pre-existing plus three regression tests); they exercise core parsing, filters, ranking, persistence, notification formatting, supervisor orchestration, injected integration boundaries, and the three corrected identifier paths.
- **[UNVERIFIED]:** The test suite has not yet been executed in this workflow; pass/fail and coverage percentage are unknown.
- Three offline regression tests now cover the previously untested digger HTTP header, Pi agent prompt, and judge time-limit paths. Existing injected tests remain in place.
- No direct tests for provider fallback/real LLM response schema, actual ntfy server behavior, scp authentication, Claude CLI permission semantics, external outreach module, cron deployment, or live ATS compatibility.

### Known issues, tech debt, risks
1. **FACT — fixed on `fix/undefined-identifiers`:** The three declaration/use mismatches are corrected: `pi/digger.py:36` declares `UA` for `pi/digger.py:76`; `pi/judge.py:26` declares `MAX_SECONDS` for `pi/judge.py:70`; `pi/pi_agent.py:23` declares `SYSTEM` for `pi/pi_agent.py:39`. Regression tests cover all three paths. Test execution remains [UNVERIFIED] until run.
2. **FACT:** duplicate company names exist in companies.json; board slugs are unique by source+slug.
3. **FACT:** picks.validate assumes expected model JSON types; malformed nested structures can raise exceptions.
4. **FACT:** external outreach module is absent from repo; supervisor invokes it as subprocess when configured.
5. **INFERENCE:** digger DNS validation has a potential DNS rebinding/time-of-check/time-of-use gap because validation and connection resolution are separate.
6. **FACT:** no DB, migrations, web server, endpoints, Dockerfile, dependency manifest, or CI config are in tracked tree.
7. **[UNVERIFIED]:** real provider/ATS/ntfy/Claude CLI compatibility, deployment schedules, runtime OS/Python/model versions, concurrency behavior and actual test outcomes for this branch.
8. **FACT — repository-wide exact-token search:** the requested case-sensitive text search across all 28 tracked files on the PR branch found exactly three hits: `pi/digger.py:36`, `pi/judge.py:26`, and `pi/pi_agent.py:23`. The matching declarations are mismatched identifiers; no other tracked file contains the token. The full scope and result are recorded in section 13.

### Open questions for maintainer
1. What Python version and OS are actually used on Pi and laptop?
2. Is Pi local inference served by llama-server? Which model/runtime/version and how is it started?
3. Is the external `outreach` project maintained separately, and what exact CLI contract/version does it expose?
4. Are cron/Task Scheduler definitions maintained outside this repository? Can they be added or documented?
5. Is the intended audience still student/intern/new-grad only, or is YAJA being adapted for experienced roles?
6. Are duplicate company-name entries intentional (e.g. multiple ATS sites), and should company names be normalized/uniqueness-checked?
7. [RESOLVED DURING STATIC REVIEW] The demo backlog ends with a newline, not an extra blank JSON record; the supervisor parser also skips whitespace-only lines.
8. Which Claude CLI permission flags/version are expected in production?
9. Should malformed provider/model output be treated as recoverable and retried, or surfaced as an operator-visible error?
10. What is the intended source of truth for company board configuration when digger and Pi agent both mutate companies.json?

## 10. Audit limitations and confidence

- All 25 files in the original main-branch source snapshot were fetched and inspected. On the PR branch, the repository contains those 25 files plus three added documentation files; all 28 tracked text files were included in the literal search. No source-snapshot files were skipped.
- No source files were changed. Only documentation files were created/updated on the documentation branch.
- No local clone/runtime environment was available in this audit; tests and live integrations were not run.
- Confidence: high for static module responsibilities, data formats and the three identifier defects; medium for cross-file end-to-end behavior inferred from static call paths; low/unverified for runtime, deployment, external service compatibility and non-repository integrations.


## 11. Corrected coverage matrix — all 25 source-snapshot files

Each of the 25 files from the audited `main` snapshot appears exactly once below. Confidence is confidence in the static description of that file, not confidence that its external integrations work at runtime.

| # | File | Area (exactly one) | Confidence | One-line reason |
|---:|---|---|---|---|
| 1 | `.env.example` | Configuration & operations | High | Entire short template inspected and provider variables cross-checked against `pi/llm.py`. |
| 2 | `.gitignore` | Configuration & operations | High | Entire ignore list inspected; its credential/runtime patterns are directly visible. |
| 3 | `README.md` | Configuration & operations | High | Entire original README inspected and operational claims cross-checked against source; cron installation itself remains unverified. |
| 4 | `config.example.json` | Configuration & operations | High | Complete JSON template inspected and keys cross-referenced with supervisor reads. |
| 5 | `run_supervisor.cmd` | Configuration & operations | High | Four-line launcher inspected; exact command and redirection are explicit. |
| 6 | `agent/__init__.py` | Agent/domain logic | High | Empty package initializer; no hidden behavior or exports. |
| 7 | `agent/eligibility.py` | Agent/domain logic | High | Entire 48-line deterministic eligibility implementation inspected. |
| 8 | `agent/excerpt.py` | Agent/domain logic | High | Entire 36-line excerpt algorithm inspected; quality outside its heuristic is not assumed. |
| 9 | `agent/notify.py` | Agent/domain logic | High | Entire HTTP publish/poll implementation inspected; live ntfy service behavior not exercised. |
| 10 | `agent/picks.py` | Agent/domain logic | High | Entire validator and formatting helpers inspected; malformed-input edge cases are static analysis. |
| 11 | `agent/rank.py` | Agent/domain logic | High | Entire scoring/shortlist implementation inspected and its eligibility/collector dependencies traced. |
| 12 | `agent/tracker.py` | Agent/domain logic | High | Entire CSV schema, update parsing, status transitions and persistence code inspected. |
| 13 | `pi/companies.json` | Pi collection & discovery | High | Entire JSON document parsed and all 280 company records counted; live board validity is not implied. |
| 14 | `pi/digger.py` | Pi collection & discovery | High | Entire 384-line discovery flow inspected; Bing/ATS runtime compatibility remains untested. |
| 15 | `pi/digger_seed.txt` | Pi collection & discovery | High | Entire seed list inspected and non-comment entries counted. |
| 16 | `pi/fetch_jobs.py` | Pi collection & discovery | High | Entire 459-line collector and all seven board adapters inspected; external API behavior remains unverified. |
| 17 | `pi/judge.py` | Pi collection & discovery | High | Entire 100-line title judge inspected; time-limit declaration now matches its use after the regression fix. |
| 18 | `pi/llm.py` | Pi collection & discovery | High | Entire provider client inspected, including fallback order and response parsing; live provider calls not run. |
| 19 | `pi/pi_agent.py` | Pi collection & discovery | High | Entire 158-line action parser/validator inspected; prompt declaration now matches its use after the regression fix. |
| 20 | `supervisor/__init__.py` | Laptop supervisor | High | Empty package initializer; no hidden behavior or exports. |
| 21 | `supervisor/claude_task.md` | Laptop supervisor | High | Entire reviewer prompt inspected and its output contract compared with the picks validator. |
| 22 | `supervisor/supervisor.py` | Laptop supervisor | High | Entire 465-line orchestration module inspected and cross-referenced with its imported modules; live subprocesses not run. |
| 23 | `demo/sample_backlog.jsonl` | Tests & demo fixtures | High | All four JSON records inspected; fixture values are illustrative rather than live postings. |
| 24 | `demo/sample_resume.md` | Tests & demo fixtures | High | Entire three-line demo resume inspected; no personal data is present. |
| 25 | `tests/test_pipeline.py` | Tests & demo fixtures | High | Entire 1,144-line unittest module inspected; 95 test methods counted; execution status remains [UNVERIFIED]. |

**Coverage accounting:** Configuration & operations = 5; Agent/domain logic = 7; Pi collection & discovery = 7; Laptop supervisor = 3; Tests & demo fixtures = 3. Total = 25. Every source-snapshot file is assigned to exactly one area.

### PR-added documentation files (outside the 25-file source-snapshot matrix)

- `AGENTS.md` (60 lines): agent entrypoint, read-first links, commands, conventions and verbatim standing rules. Inputs: repository conventions and maintainer rules. Outputs: instructions for coding agents. Side effects: none at runtime. Key sections: summary 1–8, read-first 10–14, map 16–22, commands 24–34, conventions 36–45, standing rules 47–60.
- `docs/PROJECT_KNOWLEDGE.md` (this file): source audit and onboarding reference. Inputs: tracked source snapshot and static cross-file inspection. Outputs: file notes, architecture, data models, known issues and open questions. Side effects: documentation only. This file is not executable; section and source line references identify audited code.
- `docs/CHANGELOG.md`: records documentation changes by date, rationale, touched files and commit. Inputs: completed documentation commits. Outputs: human-readable change history. Side effects: none at runtime.

## 12. Per-file reference cards — functions, contracts and side effects

These cards provide a compact contract index for every one of the 25 source-snapshot files. “No runtime I/O” means the file itself has no such side effect; callers may of course use its returned values.

### Configuration and operations

#### `.env.example`
- **Functions:** None; environment template only.
- **Inputs:** None. Human copies it to `.env` and fills provider credentials/settings.
- **Outputs:** Environment-variable template: `LLM_PROVIDERS`, Gemini/Groq/OpenRouter keys, model IDs, OpenRouter site/app metadata (lines 1–17).
- **Side effects:** None until consumed by a process; contains placeholders, not credentials.
- **Path/lines:** `.env.example:1–17`.

#### `.gitignore`
- **Functions:** None; Git configuration.
- **Inputs:** Git's path matching.
- **Outputs:** Exclusion patterns for runtime config/workspace/Pi data, Python cache, .env, tokens and OAuth/client secrets.
- **Side effects:** Changes which untracked files Git reports/adds; it does not delete files or revoke already tracked content.
- **Path/lines:** `.gitignore:1–16`.

#### `README.md`
- **Functions:** None; human-facing documentation.
- **Inputs:** None at runtime; describes setup, workflow, safety principles, commands, scheduling examples and layout.
- **Outputs:** Operator instructions and high-level architecture; original README body lines 1–154, PR-added Project docs links at lines 156–160.
- **Side effects:** None at runtime.
- **Path/lines:** `README.md:1–160` on the PR branch (original source snapshot body: 1–154).

#### `config.example.json`
- **Functions:** None; JSON configuration template.
- **Inputs:** Operator copies to ignored `config.json` and fills local paths/topics/profile values.
- **Outputs:** Supervisor settings for workspace, resume/outreach, Pi host/data, ntfy, schedule/retries, Claude, shortlist and profile (lines 1–28).
- **Side effects:** None until loaded by supervisor; template values are examples, not guaranteed working local paths.
- **Path/lines:** `config.example.json:1–28`.

#### `run_supervisor.cmd`
- **Functions:** Windows command script, not Python functions.
- **Inputs:** Current Windows environment, Python on PATH, repository-relative workspace.
- **Outputs:** Starts `python -m supervisor.supervisor`.
- **Side effects:** Changes working directory and appends stdout/stderr to `workspace\supervisor.log`; it does not create/activate a virtual environment.
- **Path/lines:** `run_supervisor.cmd:1–4`.

### Agent/domain logic

#### `agent/__init__.py`
- **Functions:** None.
- **Inputs/outputs:** No inputs or exports.
- **Side effects:** None; empty package initializer.
- **Path/lines:** `agent/__init__.py` (empty file).

#### `agent/eligibility.py`
- **Functions:** `_years(match)`, `check(job, profile)` (lines 18–48).
- **Inputs:** Job title/description and profile graduation year/CGPA; regexes parse year windows/deadlines and GPA thresholds.
- **Outputs:** Empty string when no explicit disqualifying constraint is found; reason string when graduation/CGPA requirement fails.
- **Side effects:** None; deterministic in-memory computation.
- **Path/lines:** `agent/eligibility.py:1–48`.

#### `agent/excerpt.py`
- **Functions:** `excerpt(text, limit)` (lines 13–36).
- **Inputs:** Posting text and maximum character budget.
- **Outputs:** Original or clipped text preserving the head and a requirements-dense window, with an ellipsis marker.
- **Side effects:** None; deterministic in-memory string processing.
- **Path/lines:** `agent/excerpt.py:1–36`.

#### `agent/notify.py`
- **Functions:** `_get_text(url, timeout=20)`, `send(topic,title,body,server,click)`, `poll(topic,server,get)` (lines 8–42).
- **Inputs:** ntfy server/topic/title/body/click URL; poll accepts injectable GET function.
- **Outputs:** `send` returns the HTTP response result; `poll` returns parsed event dictionaries from newline-delimited JSON.
- **Side effects:** Outbound HTTP POST to ntfy publish and GET to ntfy JSON poll endpoint; network errors propagate to caller.
- **Path/lines:** `agent/notify.py:1–42`.

#### `agent/picks.py`
- **Functions:** `validate`, `show_date`, `follow_up_lines`, `digest`, `messages`, plus private headline/detail formatters (lines 1–102).
- **Inputs:** Model-produced picks JSON, shortlist candidate mapping, tracker/follow-up data and current date.
- **Outputs:** Validated pick records/errors; formatted digest, per-pick notifications and follow-up messages.
- **Side effects:** No direct filesystem/network writes; callers persist tracker rows and send notifications.
- **Path/lines:** `agent/picks.py:1–102`.

#### `agent/rank.py`
- **Functions:** `score`, `too_old`, `shortlist`, `_same_posting` (lines 1–105).
- **Inputs:** Job records, Pi verdict mapping, profile constraints, max-age, applied-company set and shortlist size.
- **Outputs:** Ranked/de-duplicated job list; score and age decisions.
- **Side effects:** No direct writes/network; imports `is_internship` from `pi.fetch_jobs`.
- **Path/lines:** `agent/rank.py:1–105`.

#### `agent/tracker.py`
- **Functions:** `company_id`, `applied_companies`, `read`, `write`, `next_id`, `parse_updates`, `apply_updates`, `follow_ups` (lines 1–95).
- **Inputs:** CSV tracker path, job/pick rows, user update text, status and date.
- **Outputs:** Tracker dictionaries, parsed status updates, updated rows and pending follow-ups.
- **Side effects:** Reads/writes CSV; writes through a temporary file then replaces target; no database or locking.
- **Path/lines:** `agent/tracker.py:1–95`.

### Pi collection and discovery

#### `pi/companies.json`
- **Functions:** None; data/configuration only.
- **Inputs:** Read by collector, digger and Pi inbox agent; digger/Pi agent can update it.
- **Outputs:** `location_words` and 280 company records with `name`, `source`, `slug`.
- **Side effects:** None on read; mutating scripts rewrite the JSON file.
- **Path/lines:** `pi/companies.json:1–1425`.

#### `pi/digger.py`
- **Functions:** `public_url`, `http_text`, `_strip`, `unbing`, `bing_search`, `detect_boards`, `job_links`, `ask_json`, `model_pick_links`, `model_company_names`, `own_site_results`, `verify_board`, `registrable`, `candidate_pages`, `find_boards`, `load_json`, `save_json`, `Budget`, `due`, `run`, `main` (lines 54–384).
- **Inputs:** Seed company names or Bing discovery queries; company config; injected search/fetch/model functions; data directory and CLI flags.
- **Outputs:** Discovered/verified supported board records and operational summary.
- **Side effects:** Outbound Bing/company-site/ATS/LLM HTTP; updates companies.json, digger_state.json, pi_outbox.md and pi_log.jsonl.
- **Path/lines:** `pi/digger.py:1–384`; declaration `UA` at line 36 matches the `http_text` request-header reference at line 76.

#### `pi/digger_seed.txt`
- **Functions:** None; plain-text seed data.
- **Inputs:** Read by digger when no explicit company list is supplied.
- **Outputs:** 46 non-comment company-name candidates; comments explain supported ATS verification requirement.
- **Side effects:** None on read; no network or secret values.
- **Path/lines:** `pi/digger_seed.txt:1–49`.

#### `pi/fetch_jobs.py`
- **Functions:** `_get`, `_post`, `_plain`, `_iso_ms`, `_lever_text`, `normalize`, `is_internship`, `worth_reading`, `_find_facet`, `_india_places`, `workday_jobs`, `smartrecruiters_jobs`, `oracle_jobs`, `_oracle_text`, `_amazon_date`, `amazon_jobs`, `hydrate`, `fetch`, `location_ok`, `load_keys`, `run`, `fetcher_for`, `main` (lines 17–459).
- **Inputs:** Company/source/slug config, optional data directory and caps, HTTP responses from public ATS endpoints.
- **Outputs:** Normalized job dictionaries and appended JSONL backlog records.
- **Side effects:** Outbound HTTP GET/POST to public board APIs; reads companies.json and existing backlog; appends backlog.jsonl and operational log.
- **Path/lines:** `pi/fetch_jobs.py:1–459`.

#### `pi/judge.py`
- **Functions:** `ask_model`, `read_jsonl`, `parse`, `run`, `main` (lines 20–100).
- **Inputs:** backlog.jsonl, optional limit, title strings, injected ask function/clock.
- **Outputs:** yes/no title verdicts and run counters.
- **Side effects:** Calls configured LLM provider through `pi.llm`; appends verdicts.jsonl and pi_log.jsonl.
- **Path/lines:** `pi/judge.py:1–100`; declaration `MAX_SECONDS` at line 26 matches the `run` time-limit reference at line 70.

#### `pi/llm.py`
- **Functions:** `_load_dotenv`, `_request`, `_openai_compatible`, `_gemini`, `chat` (lines 17–102).
- **Inputs:** System/user prompt, max token count, timeout, provider-order and credential/model environment variables.
- **Outputs:** Provider response text; raises RuntimeError when every configured provider fails.
- **Side effects:** Loads root .env when variables are absent from process environment; makes outbound HTTP requests to Gemini, Groq and/or OpenRouter sequentially.
- **Path/lines:** `pi/llm.py:1–102`.

#### `pi/pi_agent.py`
- **Functions:** `ask_model`, `slug_candidates`, `find_board`, `apply`, `unanswered`, `new_messages`, `run`, `main` (lines 17–158).
- **Inputs:** Pi inbox Markdown, companies.json, model-generated JSON action list, injected model/fetcher and data/config paths.
- **Outputs:** Replies describing accepted/rejected actions; constrained add/remove company and add-location operations.
- **Side effects:** LLM request; board lookups; rewrites companies.json; updates inbox seen markers, pi_outbox.md and pi_log.jsonl.
- **Path/lines:** `pi/pi_agent.py:1–158`; declaration `SYSTEM` at line 23 matches the `ask_model` prompt reference at line 39.

### Laptop supervisor

#### `supervisor/__init__.py`
- **Functions:** None.
- **Inputs/outputs:** No inputs or exports.
- **Side effects:** None; empty package initializer.
- **Path/lines:** `supervisor/__init__.py` (empty file).

#### `supervisor/claude_task.md`
- **Functions:** None; prompt template.
- **Inputs:** Supervisor-prepared state.md, context/profile.md, candidates.md, recent_updates.md and pi_notes.md.
- **Outputs:** Instructions for Claude to write picks.json, state.md, schedule.md, pi_inbox.md and chat.md, with evidence and safety constraints.
- **Side effects:** None by itself; its contents are supplied to the Claude CLI workflow.
- **Path/lines:** `supervisor/claude_task.md:1–36`.

#### `supervisor/supervisor.py`
- **Functions:** `scrub`, class `Supervisor` (methods include logging, schedule, Pi sync, update merge, ntfy replies, follow-ups, Claude invocation, context preparation, pick processing, outreach, run), `load_cfg`, `demo_runner`, `main` (lines 37–465).
- **Inputs:** JSON config/config path, workspace, optional clock/runner, local or remote Pi files, user/phone updates, Claude output.
- **Outputs:** Run status, ranked candidates, tracker updates, digest and phone notifications.
- **Side effects:** Creates/updates workspace files, reads/writes JSONL/CSV/Markdown/markers, invokes scp, Claude CLI and external `python -m outreach`, publishes/polls ntfy.
- **Path/lines:** `supervisor/supervisor.py:1–465`.

### Tests and demo fixtures

#### `demo/sample_backlog.jsonl`
- **Functions:** None; four JSONL fixture records.
- **Inputs:** Loaded by `demo_runner` to populate isolated demo workspace.
- **Outputs:** Four illustrative job records: ML Intern, Senior Sales Director, Security Research Intern, Software Engineer New Grad.
- **Side effects:** None in fixture itself; demo runner copies it into demo workspace.
- **Path/lines:** `demo/sample_backlog.jsonl:1–4`.

#### `demo/sample_resume.md`
- **Functions:** None; demo-only resume text.
- **Inputs:** Used by supervisor demo runner as sample profile/resume context.
- **Outputs:** Short fictional profile with student, PyTorch classifier and FastAPI/Raspberry Pi project details.
- **Side effects:** None in fixture itself; demo runner reads/copies it for context.
- **Path/lines:** `demo/sample_resume.md:1–3`.

#### `tests/test_pipeline.py`
- **Functions:** 92 `test_*` methods across 30 unittest classes; imports modules under test and exposes `unittest.main()`.
- **Inputs:** Temporary directories/files, fixture jobs, fake HTTP/model/clock/runner functions and explicit configuration values.
- **Outputs:** unittest assertions for collector adapters, digger, judge, rank, picks, tracker, eligibility, excerpts, Pi agent, supervisor, notifications and scheduling.
- **Side effects:** Creates temporary test files/directories and invokes only injected fakes for most external boundaries; test execution was not performed in this audit.
- **Path/lines:** `tests/test_pipeline.py:1–1144`; direct test runner at lines 1142–1144.

## 13. Whole-repository literal search (requested token)

### Search scope and method
- **FACT:** Searched every tracked text file on PR branch `docs/project-knowledge` at the updated tree snapshot: 28 files total (the original 25 source-snapshot files plus three added documentation files). The exact, case-sensitive token requested by the maintainer was checked line-by-line in each fetched file.
- **FACT:** The GitHub code-search endpoint returned no indexed results for this query, so the reported inventory is based on fetching and scanning the contents of all 28 tracked files, not on that index.
- **FACT:** Three matching lines exist, all source-code declarations. No matches were found in the remaining 25 tracked files; the audit documentation deliberately describes the matches without repeating the searched token.
- **Scope note:** This is a repository-file text search. It does not inspect Git history, ignored/untracked local files, generated runtime state, external dependencies or binary content.

### Every match (path:line)

| # | Path:line | Matching context |
|---:|---|---|
| 1 | `pi/digger.py:36` | Header-variable declaration has an extra prefix; later use is `UA` at line 76. |
| 2 | `pi/judge.py:26` | Time-limit constant declaration has an extra prefix; later use is `MAX_SECONDS` at line 70. |
| 3 | `pi/pi_agent.py:23` | Prompt constant declaration has an extra prefix; later use is `SYSTEM` at line 39. |



- **FACT — follow-up:** `fix/undefined-identifiers` changes only the three requested declaration names and adds three offline regression tests. No provider calls, network requests, or runtime configuration changes are introduced by the tests. The test suite has not yet been executed; see [UNVERIFIED] status above.

### Known-issue interpretation
- **FACT — historical snapshot:** The three source matches were identifier declarations whose names did not match executable references. This follow-up branch corrects all three declarations; the repository-wide search table above records the earlier audit snapshot, not the current branch state.
- **FACT:** The audit documentation contains no occurrence of the searched token, so it does not add self-referential matches.
- **FACT:** No additional occurrences were found in the rest of the tracked repository at the searched PR-branch snapshot.
- **[UNVERIFIED]:** This search does not prove the absence of dynamically constructed strings, differently cased variants (such as `Undefined`), or runtime values equal to Python's `None` or JavaScript's absent-value primitive.

## 14. Corrected audit confidence and limitations
- **High confidence:** Static file descriptions, exact file inventory, visible function signatures/contracts, data structures, direct filesystem/network/subprocess side effects, and exact literal-search matches.
- **Medium confidence:** Cross-file runtime sequencing and likely exception paths inferred from static call relationships.
- **Low confidence / [UNVERIFIED]:** Actual test outcomes, live ATS/provider/ntfy compatibility, deployment schedules, installed versions, external outreach behavior, and operational concurrency.
- No source code was changed; this follow-up changes documentation only.


## 15. Implementation follow-up — API reviewer and Windows operations (2026-11-28)

This section records the implementation branch, not a claim of successful laptop operation.

### API-backed laptop reviewer
- Added supervisor/reviewer.py. It sends the existing reviewer instructions plus state, profile, candidate, recent-update and Pi-note context through pi.llm. The model returns a JSON object; the module persists picks.json, bounded state/chat updates, a validated-format schedule line, and limited Pi inbox requests. The supervisor still passes picks through agent.picks.validate before tracker insertion.
- supervisor/supervisor.py now selects the API reviewer by default. A reviewer exception is logged and re-raised so the top-level runner records a failed stage and can alert.
- No Claude CLI is required for the default reviewer path. The old prompt filename is retained for compatibility, but its instructions are provider-neutral.

### Provider safety and usage accounting
- pi/llm.py now defaults to Gemini only. Other existing providers are skipped unless explicitly listed in both LLM_PROVIDERS and LLM_FREE_PROVIDERS.
- pi/usage.py reserves each attempted API request in a shared date/provider counter protected by a Windows msvcrt or POSIX flock lock. Failed requests count toward LLM_MAX_CALLS_PER_DAY (default 50). The default state file is pi/data/llm_usage.json; YAJA_DATA_DIR can select another shared data directory.
- This allowlist prevents unintended provider fallback; it cannot inspect an API account's billing configuration or guarantee that an operator-selected model remains free. Verify provider/model quota and billing settings independently.

### Windows daily runner
- scripts/run_yaja.py runs collector, digger, collector refresh, title judge, constrained inbox agent, and supervisor sequentially under logs/yaja.lock. It records per-stage status, counts, provider usage, errors, timestamps and overall status in logs/last_run.json, and appends console output to logs/yaja-YYYY-MM-DD.log.
- The runner stops before stages when workspace/STOP exists, rotates dated yaja logs older than 14 days, and sends one failure alert per day or one no-new-jobs alert after three consecutive successful daily runs when ntfy_topic is configured.
- scripts/run_yaja.cmd is the Windows entry point. scripts/install_tasks.ps1 and scripts/uninstall_tasks.ps1 create/remove a daily interactive-user task with StartWhenAvailable and three 15-minute failure retries.
- docs/RUNBOOK.md covers first run, healthy log shape, key/quota errors, no jobs, locks, pause/stop, and rollback.

### Verification limits
- Static review only. No Windows laptop, real API key, Task Scheduler, or live provider account was exercised in this implementation environment.
- The offline test suite was not modified or run. Syntax/runtime integration, free-tier account status, ntfy delivery, and multi-day success remain [UNVERIFIED].
- Do not create v1-running until the scheduled pipeline has run successfully for several consecutive days on the user's laptop and has produced a usable shortlist without silent failures.


## 16. API-triggered Render dashboard (2026-11-28)

- FACT: Added yaja_dashboard/ using Python standard-library http.server; it serves a same-origin dashboard and authenticated API endpoints for run, status, logs, pause and resume.
- FACT: POST /api/run starts the existing scripts/run_yaja.py runner as a child process, sets JOB_AGENT_CONFIG and YAJA_DATA_DIR, and rejects concurrent active runs. The existing runner's lock remains the second concurrency guard.
- FACT: Runtime config/profile files are generated from Render environment variables; dashboard token and LLM keys are never returned by status endpoints. Log responses redact configured secrets.
- FACT: Added offline tests for setup readiness, bearer-token enforcement, missing logs, invalid PIDs and secret redaction.
- INFERENCE / LIMITATION: The free Render service uses temporary local storage by default. Since the pipeline is file-backed, collected jobs, workspace/tracker state, usage counters and logs may be lost after service restart/redeploy. The deployment is a smoke-test environment, not durable production hosting.
- UNVERIFIED: No Render deployment or live pipeline/API-key run has yet been confirmed. Full existing test-suite execution and live ATS/provider behavior remain separate verification steps.
