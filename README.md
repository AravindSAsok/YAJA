# job-agent

A small multi-agent system that finds internship and early-career roles for me, picks the ones that
actually fit my background, drafts outreach emails and pings my phone with a daily shortlist.

**How it was built:** this project was built with Claude Code (Anthropic's coding agent), which wrote the code
and tests. I set the goals and run it on one always-on laptop or VPS for my job search.
Claude also runs inside the system as the reviewer described below.

A reviewer (Claude) and API-backed agents (Gemini, Groq and OpenRouter with automatic fallback) plus plain scripts, with one human in charge:

```mermaid
flowchart LR
    subgraph Pi["Job runner (laptop / VPS)"]
        F[collector<br/>fetch_jobs.py, cron every 6h]
        A[Agent<br/>Gemini / Groq / OpenRouter API, every 30 min]
        A -- companies.json --> F
        G[digger<br/>daily: finds new job boards]
        G -- companies.json --> F
        J[judge<br/>yes/no on job titles]
        F -- backlog.jsonl --> J
    end
    subgraph Laptop["Laptop (supervisor)"]
        S[supervisor.py<br/>every 30 min]
        C[Claude Code<br/>headless, 10 min max]
        O[outreach tool<br/>Gmail drafts only]
    end
    B[(Greenhouse / Lever / Ashby / Workday /<br/>SmartRecruiters / Oracle / Amazon)] --> F
    F -- backlog.jsonl, pi_outbox.md --> S
    J -- verdicts.jsonl --> S
    S -- candidates.md, state.md --> C
    C -- picks.json, state.md, schedule.md --> S
    S --> O
    S -- digest --> P[my phone<br/>ntfy]
    P -. "3 sent / 7 skip<br/>(private reply topic)" .-> S
    S -- pi_inbox.md --> A
    A -- pi_outbox.md --> S
```

| Agent | Runs on | Job |
|---|---|---|
| **Collector** | Laptop / VPS | Pulls public job-board APIs every 6 hours, keeps new India / remote roles (only internships, with `internships_only` in its company list). Keeps working while the laptop is off. |
| **Agent** | Laptop / VPS, API LLM | Reads Claude's requests ("add Meesho, drop Druva"), turns them into actions using Gemini, Groq or OpenRouter with automatic fallback, and replies. Code checks every action: a company is added only if a real public board with jobs exists. It can never touch code. |
| **Digger** | Laptop / VPS, code + API LLM | Finds job boards the company list does not know, by reading a company's own careers page. The model only names companies from search text and picks a careers link; a board is added only if the live board answers. Companies with fully custom career sites are not covered. |
| **Judge** | Laptop / VPS, API LLM | A yes/no on each job title. Only an explicit "no" drops a job; if the model is down or unclear, the job stays in. |
| **Supervisor** | Laptop | Syncs with the Pi, merges my updates, decides when to wake Claude, checks Claude's output, updates the tracker, drafts emails, sends the digest. |
| **Reviewer (Claude)** | Laptop, headless | Reads a short candidate profile and the shortlist, picks at most 10 real fits, writes a one-line reason and an email hook, keeps its own notes. |
| **Me** | Phone | Reads the digest, sends drafts myself, replies `3 sent`, `7 skip`, `2 replied - call Friday` from the ntfy app (or in `my_updates.md`). |

## Design choices
- **Small reads per wake.** Claude reads a 3 KB candidate profile (not the full resume) and a shortlist of 20 jobs,
  up to 3,500 characters each (the start of the posting plus the part that
  states the requirements), so each wake reads roughly 75 KB.
- **Files are the memory.** Claude starts every session with no memory. `state.md` (its own notes, under 60 lines),
  `chat.md`, `schedule.md` and `log.jsonl` carry everything between runs, so each wake-up reads about a page.
  Every file has one writer, so two machines never corrupt the same file.
- **Claude only judges; data comes from the source.** Claude returns job *keys*, a reason and a hook. Links, titles,
  locations and dates in the digest are filled from the job-board record, so they cannot be made up.
  A job with no date shows "date not listed". A contact email is kept only if it is written in the posting.
- **APIs before scraping.** Greenhouse, Lever and Ashby publish job boards as JSON, with real timestamps and no
  layout breakage. Scrapers are for later, one company at a time, after checking its terms.
- **Cheap first, smart second.** A keyword ranker cuts hundreds of jobs to 30; Claude reviews only those.
  Claude is woken once a day (or early if the Pi flags a problem with `@claude`), capped per day.
- **Hard rules in code, judgment in models.** Eligibility lines like "CGPA 8 and above, 2027 graduates only" are
  caught by code anywhere in the posting, before Claude sees the job. The models decide; code checks.
  Jobs posted more than 30 days ago (`max_age_days`) are skipped; a job with no date is kept. So is every job from a
  company with a tracker row marked `applied`, or a status that can replace it (`followed`, `replied`, `interview`,
  `rejected`, `offer`). For a company applied to elsewhere, add a `tracker.csv` row with its name and `applied`.
- **One notification per pick.** The phone gets a short summary, then each pick on its own, because a notification
  shows only the start of a long message. Tapping a pick opens the job. `digest.md` keeps the full text.
- **The title model filters, it does not decide.** It sees job titles only; Claude still reviews the shortlisted full postings. An unclear model response keeps the job in the pipeline.
- **Follow-ups.** A job marked `sent` or `applied` with no update for 7 days (`followup_days`) shows up at the top
  of the day's message until I reply `<id> followed` or record an answer.
- **Phone replies are data, not commands.** They go to a second private ntfy topic and must match the same strict
  one-line format as the file; anything else is reported back. ntfy.sh keeps messages for about 12 hours, so a
  reply sent while the laptop is off longer than that is lost (no confirmation arrives).
- **Nothing is sent automatically.** When a picked posting lists a contact email, the outreach tool creates a Gmail
  draft; I review it and press Send. The tool only ever calls Gmail's draft-create endpoint, and tests fail if any
  send call is added. Its Google sign-in files live outside every repo, and sign-in links and tokens are redacted
  from the logs.

## Safety rails
- `workspace/STOP`: if this file exists, nothing runs.
- Claude runs with `Read`, `Write`, `Edit` only: no shell, no web, no subagents. It starts in the workspace folder,
  but these tools can reach files outside it, so credential and config paths are denied outright.
- Deny rules block reading or changing `~/.ssh`, `~/.aws`, `~/.gnupg`, `~/.config/gh`, `~/.git-credentials`,
  `~/.claude`, `~/.claude.json` and the workspace `.claude` folder. Live decoy tests confirmed they also stop
  `Glob` and `Grep`.
- `config.json` (with the private ntfy topics), `workspace/`, `pi/data/` and `.claude/settings.local.json` are
  gitignored.
- Hard timeout (10 min) and a daily wake cap (`max_wakes_per_day`, never more than 4). A run with 0 picks still sends a phone message with the reasons and retries on the next unreviewed jobs 3 hours later (`retry_gap_hours`, not after `retry_until`).
- Everything is logged to `workspace/log.jsonl`.
- Claude is told to use only facts marked *Verified* in my resume audit.

## Run it

Windows first-time setup:

1. Install Python 3.10+ and Git. No pip packages are required.
2. Copy `.env.example` to `.env` and add your free-tier LLM API key (Gemini is enabled by default).
3. Copy `config.example.json` to `config.json`. Set your profile and Windows paths. For single-laptop mode, keep `local_data_dir` as `./pi/data` and leave `pi_host` / `pi_data_dir` empty.
4. Run `scripts\run_yaja.cmd` once and inspect `logs/last_run.json`.
5. To schedule daily runs, open PowerShell in the repository and run `powershell -ExecutionPolicy Bypass -File .\scripts\install_tasks.ps1`.

Run manually:

```bat
scripts\run_yaja.cmd
py -3 -m supervisor.supervisor --demo
```

The daily launcher runs the existing pipeline in order: collector, company digger, collector refresh, title judge, constrained inbox agent, then the laptop supervisor/API reviewer. It uses one cross-process lock, writes `logs/yaja-YYYY-MM-DD.log` and `logs/last_run.json`, records provider-call usage, and removes dated logs older than 14 days. The Windows task runs only while you are logged in, catches up after sleep when possible, and retries failures three times at 15-minute intervals.

To uninstall the scheduled task:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\uninstall_tasks.ps1
```

### LLM API setup (no Raspberry Pi, local model, or Claude CLI)

The collector uses public job-board endpoints. The digger, title judge, constrained inbox agent and laptop reviewer use the standard-library-only client in `pi/llm.py`. The laptop reviewer sends the existing review context to your configured LLM API and parses a JSON response; deterministic code still validates picks against real job records. No email or application is sent automatically.

Default safety settings in `.env.example`:

- `LLM_PROVIDERS=gemini` and `LLM_FREE_PROVIDERS=gemini`: Gemini only; no silent paid-provider fallback.
- `LLM_MAX_CALLS_PER_DAY=50`: shared daily cap across every YAJA LLM call. Failed attempts count too.
- `YAJA_JUDGE_LIMIT=25`: maximum new title-judge requests in one daily run; unjudged jobs remain for later runs.

Groq and OpenRouter are supported by the existing client but disabled by default. Only add a provider to both `LLM_PROVIDERS` and `LLM_FREE_PROVIDERS` after confirming that your account and selected model are currently free. OpenRouter can route to paid models; do not enable it with an unverified model. The software allowlist prevents accidental fallback to providers you have not enabled, but cannot override the billing settings of an API account.

### Pause and stop

Create a file named `STOP` inside the configured workspace to pause the whole pipeline before any stages run. Remove it to resume. To stop/disable the Windows schedule, run the uninstall script above or use `schtasks /End /TN "YAJA Daily"` and `schtasks /Change /TN "YAJA Daily" /Disable`.

## Layout
```
pi/fetch_jobs.py          collector (stdlib only)
pi/pi_agent.py            API-backed agent: validated actions
pi/digger.py              finds new job boards
pi/judge.py               title-level yes/no filter
pi/companies.json         starting list of boards (the agent updates this local copy)
agent/eligibility.py      hard eligibility rules (batch year, CGPA)
agent/rank.py             keyword pre-ranking
agent/excerpt.py          selects compact posting excerpts for the reviewer
agent/picks.py            validates reviewer picks and builds the digest from real data
agent/tracker.py          one tracker: pipeline columns + my columns
agent/notify.py           ntfy push
supervisor/supervisor.py  the orchestrator
supervisor/reviewer.py    API-backed laptop reviewer
supervisor/claude_task.md provider-neutral reviewer instructions
pi/usage.py               cross-process daily API call budget
scripts/run_yaja.cmd      one-command Windows pipeline
scripts/install_tasks.ps1 Windows Task Scheduler setup
scripts/uninstall_tasks.ps1 remove the scheduled task
docs/RUNBOOK.md           first-run and operations guide
demo/                     sample data for --demo
```

## Next
- More boards, and per-company scrapers for companies without a public API.
- Reply-rate stats per company and hook style, once there is a month of data.


## Project docs

- [Agent guide](AGENTS.md) — instructions and standing rules for coding agents.
- [Project knowledge](docs/PROJECT_KNOWLEDGE.md) — source-audited architecture, file-by-file notes, data flows, configuration, tests, known issues, and open questions.
- [Changelog](docs/CHANGELOG.md) — documentation and project change history.


## Render API-triggered dashboard

A manual, authenticated web dashboard is available for cloud testing. It starts the existing six-stage runner through an API call; no cron is required. Setup and free-hosting storage limitations are documented in [docs/RENDER_DASHBOARD.md](docs/RENDER_DASHBOARD.md).
