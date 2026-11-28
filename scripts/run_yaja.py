"""One locked, observable run of the existing YAJA pipeline."""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


class RunLock:
    def __init__(self, path):
        self.path = path
        self.file = None

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.file = self.path.open("a+b")
        self.file.seek(0)
        if os.name == "nt":
            import msvcrt
            if self.file.read(1) == b"":
                self.file.seek(0)
                self.file.write(b"0")
                self.file.flush()
            self.file.seek(0)
            try:
                msvcrt.locking(self.file.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                self.file.close()
                raise RuntimeError("Another YAJA run is already active")
        else:
            import fcntl
            try:
                fcntl.flock(self.file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                self.file.close()
                raise RuntimeError("Another YAJA run is already active")
        return self

    def __exit__(self, *_):
        if self.file and not self.file.closed:
            if os.name == "nt":
                import msvcrt
                self.file.seek(0)
                msvcrt.locking(self.file.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.file.fileno(), fcntl.LOCK_UN)
            self.file.close()


def read_json(path, fallback=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return fallback if fallback is not None else {}


def count_lines(path):
    try:
        with path.open(encoding="utf-8") as stream:
            return sum(1 for line in stream if line.strip())
    except OSError:
        return 0


def load_env():
    path = ROOT / ".env"
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def cleanup_logs(log_dir, today):
    cutoff = today - timedelta(days=14)
    for path in log_dir.glob("yaja-*.log"):
        try:
            stamp = path.stem[len("yaja-"):]
            if datetime.strptime(stamp, "%Y-%m-%d").date() < cutoff:
                path.unlink()
        except (ValueError, OSError):
            continue


def alert(config, state_path, today, failed, no_new_jobs, log_path):
    state = read_json(state_path, {})
    topic = config.get("ntfy_topic", "").strip()
    message = ""
    if failed and state.get("failure_alert_date") != today:
        message = "YAJA run failed. Check logs/last_run.json and today's yaja log."
        state["failure_alert_date"] = today
        state["no_jobs_streak"] = 0
        state["no_jobs_alerted"] = False
    elif no_new_jobs:
        if state.get("last_no_jobs_date") != today:
            state["no_jobs_streak"] = int(state.get("no_jobs_streak", 0)) + 1
            state["last_no_jobs_date"] = today
        if state["no_jobs_streak"] >= 3 and not state.get("no_jobs_alerted"):
            message = "YAJA has found no new jobs for 3 consecutive daily runs."
            state["no_jobs_alerted"] = True
    else:
        state["no_jobs_streak"] = 0
        state["no_jobs_alerted"] = False
    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    if message:
        if not topic:
            with log_path.open("a", encoding="utf-8") as log:
                log.write(f"ALERT (ntfy not configured): {message}\n")
        else:
            try:
                from agent.notify import send
                send(topic, "YAJA alert", message)
            except Exception as exc:
                with log_path.open("a", encoding="utf-8") as log:
                    log.write(f"ALERT delivery failed: {type(exc).__name__}: {exc}\\n")


def main():
    load_env()
    config_path = Path(os.environ.get("JOB_AGENT_CONFIG", ROOT / "config.json"))
    if not config_path.exists():
        print("Missing config.json. Copy config.example.json and configure your profile/paths.", file=sys.stderr)
        return 2
    config = read_json(config_path)
    workspace = Path(config.get("workspace", ROOT / "workspace")).expanduser()
    data_dir = Path(config.get("local_data_dir", ROOT / "pi" / "data")).expanduser()
    if not data_dir.is_absolute():
        data_dir = (ROOT / data_dir).resolve()
    os.environ["YAJA_DATA_DIR"] = str(data_dir)
    logs = ROOT / "logs"
    logs.mkdir(exist_ok=True)
    today = datetime.now().date()
    stamp = today.isoformat()
    log_path = logs / f"yaja-{stamp}.log"
    last_path = logs / "last_run.json"
    alert_path = logs / "alert_state.json"
    cleanup_logs(logs, today)

    with RunLock(logs / "yaja.lock"):
        if (workspace / "STOP").exists():
            print(f"YAJA paused: remove {workspace / 'STOP'} to resume.")
            return 0
        before_jobs = count_lines(data_dir / "backlog.jsonl")
        before_verdicts = count_lines(data_dir / "verdicts.jsonl")
        started = datetime.now().astimezone().isoformat(timespec="seconds")
        record = {"started_at": started, "finished_at": None, "stages": {}, "counts": {},
                  "provider_calls": {}, "errors": [], "status": "running"}
        commands = [
            ("collector", [sys.executable, "pi/fetch_jobs.py", str(data_dir)]),
            ("digger", [sys.executable, "pi/digger.py", str(data_dir), "--discover", "--max", "12"]),
            ("collector_refresh", [sys.executable, "pi/fetch_jobs.py", str(data_dir)]),
            ("title_judge", [sys.executable, "pi/judge.py", str(data_dir), "--limit", os.environ.get("YAJA_JUDGE_LIMIT", "25")]),
            ("inbox_agent", [sys.executable, "pi/pi_agent.py", str(data_dir)]),
            ("supervisor", [sys.executable, "-m", "supervisor.supervisor", "--config", str(config_path)]),
        ]
        failed = False
        with log_path.open("a", encoding="utf-8") as log:
            log.write(f"\n===== YAJA run {started} =====\n")
            for name, command in commands:
                log.write(f"\n--- {name}: {' '.join(command)} ---\n")
                log.flush()
                try:
                    result = subprocess.run(command, cwd=ROOT, text=True, encoding="utf-8",
                                             errors="replace", stdout=log,
                                             stderr=subprocess.STDOUT, timeout=4 * 60 * 60)
                    record["stages"][name] = "success" if result.returncode == 0 else f"failed ({result.returncode})"
                    if result.returncode:
                        failed = True
                        record["errors"].append(f"{name} exited with code {result.returncode}")
                except Exception as exc:
                    failed = True
                    record["stages"][name] = "failed"
                    record["errors"].append(f"{name}: {type(exc).__name__}: {exc}")
                    log.write(f"ERROR: {type(exc).__name__}: {exc}\n")
            after_jobs = count_lines(data_dir / "backlog.jsonl")
            after_verdicts = count_lines(data_dir / "verdicts.jsonl")
            try:
                from pi.usage import usage_today
                record["provider_calls"] = usage_today()
            except Exception as exc:
                record["errors"].append(f"usage read: {type(exc).__name__}: {exc}")
            record["counts"] = {"jobs_before": before_jobs, "jobs_after": after_jobs,
                                "new_jobs": max(0, after_jobs - before_jobs),
                                "verdicts_before": before_verdicts, "verdicts_after": after_verdicts,
                                "tracker_rows": max(0, count_lines(workspace / "tracker.csv") - 1)}
            record["finished_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
            record["status"] = "failed" if failed else "success"
            log.write(f"\n===== STATUS: {record['status']} =====\n")
        last_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        alert(config, alert_path, stamp, failed, record["counts"]["new_jobs"] == 0 and not failed, log_path)
        print(f"YAJA {record['status']}. Log: {log_path}")
        print(f"Jobs added: {record['counts']['new_jobs']}; provider calls today: {record['provider_calls'].get('total', 0)}")
        return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
