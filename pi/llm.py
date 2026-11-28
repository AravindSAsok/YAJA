"""Small stdlib-only multi-provider LLM client with automatic fallback.

Configure keys in the environment or in a .env file at the repository root.
Default provider: Gemini only; additional providers require explicit free-tier allowlisting
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

try:
    from pi import usage  # package import from the laptop supervisor
except ImportError:
    import usage  # direct script import from the pi directory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def _load_dotenv():
    path = ROOT / ".env"
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def _request(url, payload, headers=None, timeout=90):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        detail = exc.read(2000).decode("utf-8", "replace")
        raise RuntimeError(f"HTTP {exc.code}: {detail}") from exc


def _openai_compatible(provider, system, user, max_tokens, timeout):
    settings = {
        "groq": ("GROQ_API_KEY", "GROQ_MODEL", "llama-3.3-70b-versatile",
                 "https://api.groq.com/openai/v1/chat/completions"),
        "openrouter": ("OPENROUTER_API_KEY", "OPENROUTER_MODEL", "meta-llama/llama-3.3-70b-instruct",
                       "https://openrouter.ai/api/v1/chat/completions"),
    }
    key_name, model_name, default_model, endpoint = settings[provider]
    key = os.getenv(key_name, "").strip()
    if not key:
        raise RuntimeError(f"{key_name} is not set")
    payload = {"model": os.getenv(model_name, default_model),
               "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
               "temperature": 0, "max_tokens": max_tokens}
    headers = {"Authorization": "Bearer " + key}
    if provider == "openrouter":
        headers["HTTP-Referer"] = os.getenv("OPENROUTER_SITE", "https://github.com/AravindSAsok/YAJA")
        headers["X-Title"] = os.getenv("OPENROUTER_APP_NAME", "YAJA Job Agent")
    result = _request(endpoint, payload, headers, timeout)
    return result["choices"][0]["message"]["content"]


def _gemini(system, user, max_tokens, timeout):
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not set")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    endpoint = "https://generativelanguage.googleapis.com/v1beta/models/" + urllib.parse.quote(model, safe="-._") + ":generateContent?key=" + urllib.parse.quote(key)
    payload = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user}]}],
        "generationConfig": {"temperature": 0, "maxOutputTokens": max_tokens}
    }
    result = _request(endpoint, payload, timeout=timeout)
    return "".join(part.get("text", "") for part in result["candidates"][0]["content"]["parts"])


def chat(system, user, max_tokens=300, timeout=90):
    """Call explicitly allowlisted free-tier providers; reserve each attempt against the shared daily cap."""
    _load_dotenv()
    order = [p.strip().lower() for p in os.getenv("LLM_PROVIDERS", "gemini").split(",") if p.strip()]
    allowed = {p.strip().lower() for p in os.getenv("LLM_FREE_PROVIDERS", "gemini").split(",") if p.strip()}
    errors = []
    for provider in order:
        if provider not in allowed:
            errors.append(f"{provider}: blocked; not in LLM_FREE_PROVIDERS")
            continue
        try:
            usage.reserve_call(provider)
            if provider == "gemini":
                answer = _gemini(system, user, max_tokens, timeout)
            elif provider in ("groq", "openrouter"):
                answer = _openai_compatible(provider, system, user, max_tokens, timeout)
            else:
                errors.append(f"{provider}: unsupported provider")
                continue
            if answer and answer.strip():
                print(f"[llm] response from {provider}")
                return answer
            errors.append(f"{provider}: empty response")
        except usage.CallLimitError:
            raise
        except Exception as exc:
            errors.append(f"{provider}: {type(exc).__name__}: {exc}")
            print(f"[llm] {provider} failed; trying next allowlisted free provider")
    raise RuntimeError("All configured LLM providers failed. " + " | ".join(errors))
