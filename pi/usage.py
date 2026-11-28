"""Cross-process, standard-library LLM call budget shared by all YAJA agents."""
import json
import os
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("YAJA_DATA_DIR", str(ROOT / "pi" / "data")))
STATE_FILE = DATA_DIR / "llm_usage.json"
LOCK_FILE = DATA_DIR / "llm_usage.lock"


class CallLimitError(RuntimeError):
    pass


class _FileLock:
    def __enter__(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.file = LOCK_FILE.open("a+b")
        self.file.seek(0)
        if os.name == "nt":
            import msvcrt
            if self.file.read(1) == b"":
                self.file.seek(0)
                self.file.write(b"0")
                self.file.flush()
            self.file.seek(0)
            msvcrt.locking(self.file.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(self.file.fileno(), fcntl.LOCK_EX)
        return self

    def __exit__(self, *_):
        if os.name == "nt":
            import msvcrt
            self.file.seek(0)
            msvcrt.locking(self.file.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(self.file.fileno(), fcntl.LOCK_UN)
        self.file.close()


def reserve_call(provider):
    """Reserve one attempt before network I/O; failed requests count toward the daily safety cap."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    limit = int(os.getenv("LLM_MAX_CALLS_PER_DAY", "50"))
    if limit < 1:
        raise CallLimitError("LLM_MAX_CALLS_PER_DAY must be at least 1")
    today = date.today().isoformat()
    with _FileLock():
        try:
            state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            state = {}
        if state.get("date") != today:
            state = {"date": today, "total": 0, "providers": {}}
        if state.get("total", 0) >= limit:
            raise CallLimitError(f"Daily LLM call limit reached ({limit}); try again tomorrow")
        state["total"] = state.get("total", 0) + 1
        counts = state.setdefault("providers", {})
        counts[provider] = counts.get(provider, 0) + 1
        temp = STATE_FILE.with_suffix(".tmp")
        temp.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        os.replace(temp, STATE_FILE)
        return state["total"], limit


def usage_today():
    today = date.today().isoformat()
    try:
        state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"date": today, "total": 0, "providers": {}}
    if state.get("date") != today:
        return {"date": today, "total": 0, "providers": {}}
    return state
