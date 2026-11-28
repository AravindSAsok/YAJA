"""API-backed replacement for the Claude CLI reviewer; all writes remain supervisor-owned."""
import json
import re
from pathlib import Path

from pi import llm


SYSTEM = """You are YAJA's job-fit reviewer. Return ONLY one JSON object, no Markdown fences.
The object schema is:
{
  "picks": [{"key":"exact candidate key","why":"evidence-based fit","hook":"one natural sentence starting lowercase","contact_name":"","contact_email":""}],
  "state": "short persistent notes, at most 60 lines",
  "schedule": "next_wake: YYYY-MM-DDTHH:MM",
  "pi_inbox": ["optional plain request lines for the constrained Pi agent"],
  "chat": ["2 to 5 concise run summary lines"]
}
Pick at most 10 genuinely suitable student/entry-level engineering, software, ML, AI or data roles.
Use only facts from profile.md. Never invent experience, skills, contact details, or job facts.
Only use exact keys present in candidates.md. Only include a contact email literally present in that posting.
Reject senior/managerial roles and postings without clear duties or requirements. Fewer picks are better than padding.
Do not create or suggest sending applications or emails. User remains in control.
Keep the output valid JSON. Do not include additional keys or commentary."""


def _read(path, limit=30000):
    p = Path(path)
    if not p.exists():
        return ""
    return p.read_text(encoding="utf-8")[:limit]


def _json_from_answer(answer):
    text = (answer or "").strip()
    if text.startswith("```"):
        text = re.sub(r"^\`\`\`(?:json)?\s*", "", text, flags=re.I)
        text = re.sub(r"\s*\`\`\`$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("Reviewer response did not contain a JSON object")
    value = json.loads(text[start:end + 1])
    if not isinstance(value, dict) or not isinstance(value.get("picks"), list):
        raise ValueError("Reviewer JSON must contain a picks array")
    return value


def run(prompt_path, workspace):
    """Read the supervisor-prepared context, call the LLM once, and persist bounded outputs."""
    ws = Path(workspace)
    task = _read(prompt_path, 12000)
    names = ("state.md", "context/profile.md", "candidates.md", "recent_updates.md", "pi_notes.md")
    sections = []
    for name in names:
        sections.append(f"\n===== {name} =====\n{_read(ws / name)}")
    request = task + "\n\nReview the following files and return the required JSON object.\n" + "".join(sections)
    answer = llm.chat(SYSTEM, request, max_tokens=8000, timeout=180)
    result = _json_from_answer(answer)

    (ws / "picks.json").write_text(json.dumps({"picks": result["picks"]}, ensure_ascii=False, indent=2) + "\n",
                                   encoding="utf-8")
    state = result.get("state", "")
    if isinstance(state, str) and state.strip():
        (ws / "state.md").write_text("\n".join(state.splitlines()[:60]) + "\n", encoding="utf-8")
    schedule = result.get("schedule", "")
    if isinstance(schedule, str) and re.fullmatch(r"next_wake:\s*\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", schedule.strip()):
        (ws / "schedule.md").write_text(schedule.strip() + "\n", encoding="utf-8")
    pi_lines = result.get("pi_inbox", [])
    if isinstance(pi_lines, list):
        safe_lines = [str(line).strip()[:300] for line in pi_lines[:5] if str(line).strip()]
        if safe_lines:
            with (ws / "pi_inbox.md").open("a", encoding="utf-8") as f:
                f.write("\n".join(f"- [claude API] {line}" for line in safe_lines) + "\n")
    chat_lines = result.get("chat", [])
    if isinstance(chat_lines, list):
        safe_lines = [str(line).strip()[:300] for line in chat_lines[:5] if str(line).strip()]
        if safe_lines:
            with (ws / "chat.md").open("a", encoding="utf-8") as f:
                f.write("\n".join(f"- [claude] {line}" for line in safe_lines) + "\n")
    return 0, "API reviewer completed", ""
