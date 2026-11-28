"""Authenticated HTTP control plane for the existing YAJA runner."""
import hmac
import json
import os
import subprocess
import sys
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
DATA_ROOT = Path(os.environ.get("YAJA_DATA_ROOT", "/tmp/yaja-data")).expanduser()
WORKSPACE = DATA_ROOT / "workspace"
DATA_DIR = DATA_ROOT / "pi" / "data"
PROFILE_PATH = DATA_ROOT / "profile.md"
CONFIG_PATH = DATA_ROOT / "config.json"
LOG_DIR = ROOT / "logs"
DASHBOARD_LOG = LOG_DIR / "dashboard-run.log"
RUN_META = DATA_ROOT / "dashboard-run.json"
_LOCK = threading.Lock()
_PROCESS = None


def read_json(path, fallback=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return fallback if fallback is not None else {}


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def configured():
    return {
        "dashboard_token": bool(os.environ.get("YAJA_DASHBOARD_TOKEN", "").strip()),
        "gemini_api_key": bool(os.environ.get("GEMINI_API_KEY", "").strip()),
        "profile": bool(os.environ.get("YAJA_PROFILE_MD", "").strip()),
    }


def ready():
    values = configured()
    return all(values.values()), values


def ensure_config():
    """Create private runtime files from environment variables, never from Git."""
    profile = os.environ.get("YAJA_PROFILE_MD", "").strip()
    if not profile:
        return False
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    WORKSPACE.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PROFILE_PATH.write_text(profile + "\n", encoding="utf-8")
    config = {
        "workspace": str(WORKSPACE),
        "local_data_dir": str(DATA_DIR),
        "profile_md": str(PROFILE_PATH),
        "ntfy_topic": os.environ.get("NTFY_TOPIC", "").strip(),
        "ntfy_reply_topic": os.environ.get("NTFY_REPLY_TOPIC", "").strip(),
        "followup_days": 7,
        "max_age_days": 30,
        "use_pi_verdicts": True,
        "daily_time": "09:00",
        "max_wakes_per_day": 4,
        "retry_gap_hours": 3,
        "retry_until": "21:00",
        "shortlist_size": 20,
        "profile": {},
        "chars_per_job": 3500,
    }
    write_json(CONFIG_PATH, config)
    return True


def pid_alive(pid):
    if not isinstance(pid, int) or pid <= 0:
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def refresh_run():
    global _PROCESS
    meta = read_json(RUN_META, {})
    with _LOCK:
        if _PROCESS is not None:
            code = _PROCESS.poll()
            if code is not None:
                meta.update({"state": "success" if code == 0 else "failed",
                             "exit_code": code,
                             "finished_at": datetime.now(timezone.utc).isoformat()})
                write_json(RUN_META, meta)
                _PROCESS = None
        elif meta.get("state") == "running" and not pid_alive(meta.get("pid")):
            meta.update({"state": "interrupted",
                         "finished_at": datetime.now(timezone.utc).isoformat(),
                         "message": "Dashboard restarted before the run could be confirmed complete."})
            write_json(RUN_META, meta)
    return meta


def redact(value):
    for name in ("GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY", "YAJA_DASHBOARD_TOKEN"):
        secret = os.environ.get(name, "")
        if secret:
            value = value.replace(secret, "[redacted]")
    return value


def tail(path, limit=24000):
    try:
        with path.open("rb") as stream:
            stream.seek(0, os.SEEK_END)
            size = stream.tell()
            stream.seek(max(0, size - limit))
            return redact(stream.read().decode("utf-8", "replace"))
    except OSError:
        return ""


def status_payload():
    is_ready, values = ready()
    meta = refresh_run()
    last_run = read_json(LOG_DIR / "last_run.json", {})
    return {
        "ready": is_ready,
        "configured": values,
        "run": meta,
        "last_run": last_run,
        "paused": (WORKSPACE / "STOP").exists(),
        "storage": "ephemeral",
        "storage_warning": "Render free web services have no persistent disk. Runtime files can be lost after a restart or redeploy.",
        "llm": {"provider": os.environ.get("LLM_PROVIDERS", "gemini"),
                "daily_call_limit": int(os.environ.get("LLM_MAX_CALLS_PER_DAY", "50"))},
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "YAJA-Dashboard/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("[yaja-dashboard] " + (fmt % args) + "\n")

    def send_headers(self, status=200, content_type="application/json; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers()

    def json_response(self, code, value):
        self.send_headers(code)
        self.wfile.write(json.dumps(value).encode("utf-8"))

    def authorized(self):
        expected = os.environ.get("YAJA_DASHBOARD_TOKEN", "").strip()
        supplied = self.headers.get("Authorization", "")
        return bool(expected and supplied.startswith("Bearer ") and
                    hmac.compare_digest(supplied[7:].strip(), expected))

    def require_auth(self):
        if not self.authorized():
            self.json_response(401, {"error": "Authentication required"})
            return False
        return True

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/healthz":
            self.json_response(200, {"ok": True})
        elif path == "/":
            self.send_headers(200, "text/html; charset=utf-8")
            self.wfile.write((ROOT / "yaja_dashboard" / "index.html").read_bytes())
        elif path == "/api/status" and self.require_auth():
            self.json_response(200, status_payload())
        elif path == "/api/logs" and self.require_auth():
            today = datetime.now().date().isoformat()
            text = tail(DASHBOARD_LOG) + "\n" + tail(LOG_DIR / ("yaja-" + today + ".log"))
            self.json_response(200, {"text": text})
        elif path not in ("/api/status", "/api/logs"):
            self.json_response(404, {"error": "Not found"})

    def do_POST(self):
        if not self.require_auth():
            return
        path = urlparse(self.path).path
        if path == "/api/run":
            is_ready, values = ready()
            if not is_ready:
                self.json_response(409, {"error": "Setup incomplete", "configured": values})
                return
            ensure_config()
            if (WORKSPACE / "STOP").exists():
                self.json_response(409, {"error": "YAJA is paused. Resume before running."})
                return
            global _PROCESS
            with _LOCK:
                current = read_json(RUN_META, {})
                if current.get("state") == "running" and pid_alive(current.get("pid")):
                    self.json_response(409, {"error": "A YAJA run is already active", "run": current})
                    return
                LOG_DIR.mkdir(parents=True, exist_ok=True)
                env = os.environ.copy()
                env["JOB_AGENT_CONFIG"] = str(CONFIG_PATH)
                env["YAJA_DATA_DIR"] = str(DATA_DIR)
                with DASHBOARD_LOG.open("a", encoding="utf-8") as output:
                    output.write("\n=== API-triggered run " + datetime.now(timezone.utc).isoformat() + " ===\n")
                    output.flush()
                    try:
                        _PROCESS = subprocess.Popen(
                            [sys.executable, "scripts/run_yaja.py"], cwd=ROOT, env=env,
                            stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
                    except OSError as exc:
                        self.json_response(500, {"error": "Could not start YAJA runner", "detail": str(exc)})
                        return
                meta = {"state": "running", "pid": _PROCESS.pid,
                        "started_at": datetime.now(timezone.utc).isoformat(), "trigger": "api"}
                write_json(RUN_META, meta)
            self.json_response(202, {"accepted": True, "run": meta})
        elif path == "/api/pause":
            WORKSPACE.mkdir(parents=True, exist_ok=True)
            (WORKSPACE / "STOP").touch()
            self.json_response(200, {"paused": True})
        elif path == "/api/resume":
            try:
                (WORKSPACE / "STOP").unlink()
            except FileNotFoundError:
                pass
            self.json_response(200, {"paused": False})
        else:
            self.json_response(404, {"error": "Not found"})


def main():
    port = int(os.environ.get("PORT", "10000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print("YAJA dashboard listening on " + str(port), flush=True)
    server.serve_forever()
