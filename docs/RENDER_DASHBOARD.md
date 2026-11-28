# YAJA Render dashboard (manual API trigger)

This is a lightweight control plane for the existing scripts/run_yaja.py runner. It does not replace the collector, digger, judge, inbox agent, or API reviewer.

## Deploy

Create a Render Web Service from this repository, branch main, in the Singapore region, using the Free plan.

- Runtime: Python
- Build command: python -m compileall -q . && python -m unittest discover -s tests
- Start command: python -m yaja_dashboard
- Health check path: /healthz

The web process uses only the Python standard library. The dashboard is protected by a bearer token; do not disable authentication.

## Required Render environment variables

Set these under the service's Environment page. Never commit them to GitHub or paste them into logs.

| Variable | Purpose |
|---|---|
| YAJA_DASHBOARD_TOKEN | Long random dashboard password (at least 32 random bytes). |
| GEMINI_API_KEY | Gemini API key. The default provider allowlist is Gemini only. |
| YAJA_PROFILE_MD | Plain-text job-search profile used by the reviewer. Include skills, experience, target roles, locations, and constraints. |
| LLM_PROVIDERS=gemini | Keep provider routing explicit. |
| LLM_FREE_PROVIDERS=gemini | Prevent accidental paid-provider fallback. |
| LLM_MAX_CALLS_PER_DAY=50 | Local daily API-call safety cap. |
| YAJA_JUDGE_LIMIT=25 | Maximum new title-judge requests per run. |
| YAJA_DATA_ROOT | Optional runtime data root. Defaults to /tmp/yaja-data. |

Render supplies PORT automatically. Optional NTFY_TOPIC and NTFY_REPLY_TOPIC can be added if the user wants ntfy notifications/replies.

## Use

1. Open the deployed service URL and enter YAJA_DASHBOARD_TOKEN.
2. Confirm the setup checklist shows the dashboard token, Gemini key, and profile as configured.
3. Press Run YAJA now. The dashboard calls POST /api/run and starts scripts/run_yaja.py as a background process.
4. Keep the dashboard open while the run is active; it polls status and logs.
5. Inspect run details and logs. Review every shortlist yourself.

API endpoints (all except /healthz and the dashboard HTML require Authorization: Bearer <YAJA_DASHBOARD_TOKEN>):

- POST /api/run: start one run; duplicate active runs are rejected.
- GET /api/status: setup, active/last run, pause state, provider and call cap.
- GET /api/logs: redacted recent dashboard and daily-run logs.
- POST /api/pause: create the runner's existing workspace/STOP flag. This prevents a future run; it does not forcibly kill a run already in progress.
- POST /api/resume: remove the STOP flag.

## Important free-hosting limitation

Render Free Web Services have ephemeral local filesystems and can spin down when idle. YAJA's current pipeline is file-backed (pi/data/, workspace/, logs/). This deployment therefore uses temporary runtime storage by default. A restart or redeploy can erase collected jobs, tracker/workspace state, usage counters, and logs. It is suitable for a first UI/API smoke test, not a durable always-on job-search installation.

Do not put personal runtime files or secrets in the repository. For durable use, attach an approved persistent storage solution and set YAJA_DATA_ROOT to its mount path, or implement a separate private database/storage adapter. The existing TrackCake Supabase project is not reused for YAJA.

## Safety and current boundaries

- The dashboard is a manual trigger, not a scheduler. No cron is required.
- LLM credentials are only read from environment variables and are never returned by API responses.
- Dashboard log output redacts configured API and dashboard tokens.
- No automatic job applications or email sending are added. Human review remains required.
- A successful web-service deployment does not prove the full pipeline works. A real run requires the Gemini key and an accurate job profile, and provider free-tier quotas/billing must be checked in the provider account.
