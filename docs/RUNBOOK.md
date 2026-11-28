# YAJA Windows Runbook

This runbook applies to the API-reviewer and daily-runner build. It does not claim that a multi-day Windows trial has already happened.

## First-time setup

1. Install Python 3.10 or newer and Git. YAJA uses only the Python standard library.
2. Open PowerShell in the cloned repository and run:
   - git pull origin main
   - Copy-Item .env.example .env
   - Copy-Item config.example.json config.json
3. Edit .env. Add your API key. Defaults are Gemini only, 50 total LLM attempts per local calendar day, and at most 25 new title-judge requests per scheduled run.
4. Edit config.json. Set workspace, master_resume or profile_md, and your profile. In single-laptop mode, leave pi_host and pi_data_dir blank and keep local_data_dir as ./pi/data.
5. Run scripts\run_yaja.cmd once.
6. Inspect logs\last_run.json and logs\yaja-YYYY-MM-DD.log. Do not install the schedule until the first manual run has completed successfully.
7. Install the daily task from PowerShell:
   powershell -ExecutionPolicy Bypass -File .\scripts\install_tasks.ps1

No secret, resume, real config, workspace, or runtime data should be committed.

## Healthy last_run.json

A healthy run has status "success", all six stages marked "success", a non-null finish time, and a provider-call counter. Counts can legitimately be zero when job boards publish nothing new.

Illustrative example (not a real run result):

    {
      "started_at": "2026-11-28T09:00:00+05:30",
      "finished_at": "2026-11-28T09:03:00+05:30",
      "stages": {
        "collector": "success",
        "digger": "success",
        "collector_refresh": "success",
        "title_judge": "success",
        "inbox_agent": "success",
        "supervisor": "success"
      },
      "counts": {
        "jobs_before": 100,
        "jobs_after": 110,
        "new_jobs": 10,
        "verdicts_before": 20,
        "verdicts_after": 35,
        "tracker_rows": 4
      },
      "provider_calls": {
        "date": "2026-11-28",
        "total": 18,
        "providers": {"gemini": 18}
      },
      "errors": [],
      "status": "success"
    }

## Bad or missing API key

- Confirm .env is in the repository root and the variable name matches the selected provider, e.g. GEMINI_API_KEY.
- Do not paste the key into a command, issue, log, or chat.
- Run scripts\run_yaja.cmd manually and inspect the relevant stage output in today's log.
- A missing key or authentication error is a failed provider attempt and counts toward the daily call cap. Fix the key, then rerun.

## HTTP 429 / quota exceeded

- A 429 may mean per-minute throttling, daily free-tier quota exhaustion, or a billing/account limit.
- Wait for the provider's quota reset. YAJA does not bypass provider limits.
- Reduce YAJA_JUDGE_LIMIT (for example, 10) in .env to reserve more of the daily budget for the final reviewer.
- The shared LLM_MAX_CALLS_PER_DAY cap is a local safety ceiling, not a provider quota. Failed attempts count.
- Do not enable a paid fallback to work around a free-tier 429.

## No jobs found

- Check logs\last_run.json for collector/digger stage status and the daily log for board-level errors or rate limits.
- Confirm internet access and that pi\companies.json still contains valid public board identifiers.
- Check that pi\data\backlog.jsonl is growing. The collector may legitimately find zero new postings on a given day.
- YAJA sends one ntfy alert after three consecutive successful daily runs with no newly collected jobs, if ntfy_topic is configured. If ntfy is unavailable or not configured, the issue remains in local logs.

## Stuck run / lock

- The run lock is logs\yaja.lock. It is an operating-system file lock, not a permanent lock flag; Windows releases it when the owning process exits.
- Check Task Manager for a running python.exe / run_yaja.py process before doing anything.
- If a run is genuinely still active, let it finish or stop it through Task Scheduler. Do not delete the lock file while a process may own it.
- If no YAJA process is running, the OS lock should already be released. Rerun the launcher; do not force-delete or force-reset anything.

## Pause, stop, resume

- Pause the entire pipeline: create an empty file named STOP in the configured workspace. The launcher checks it before starting any pipeline stage.
- Resume: remove that STOP file.
- End the current scheduled task: schtasks /End /TN "YAJA Daily".
- Disable future scheduled runs: schtasks /Change /TN "YAJA Daily" /Disable.
- Re-enable: schtasks /Change /TN "YAJA Daily" /Enable.
- Remove the task completely: powershell -ExecutionPolicy Bypass -File .\scripts\uninstall_tasks.ps1.

## Rollback

1. Disable the scheduled task before changing code: schtasks /Change /TN "YAJA Daily" /Disable.
2. Preserve config.json, .env, workspace, pi/data, and logs; these are local state and credentials.
3. Revert the feature merge commit using a normal revert commit (not a force push): git revert -m 1 MERGE_COMMIT_SHA.
4. Pull the reverted main, inspect the source, then re-enable or reinstall the task only after the old version is confirmed usable.
5. Never roll back by deleting the user's runtime data or committing their local config/API key.

## Operational completion gate

Do not tag v1-running until the scheduled task has completed several consecutive days, logs show all stages and provider usage, a usable shortlist is produced, and no unresolved crash or silent failure remains. That multi-day evidence must come from the user's Windows laptop; it cannot be inferred from a successful GitHub commit.
