import os
import json
import re
from typing import Any, Optional

from services.rag import ask_rag
from services.api_lookup import openalex_search, openalex_get_work
from services.state import QualBuddyState, update_mastery, weakest_topics
from services.drill_tools import DrillSet, export_drill_markdown
from services.openai_client import get_openai_client

MODEL = os.getenv("QUALBUDDY_MODEL", "gpt-4o-mini")


# ---------------------- API routing helpers (Service 1) ---------------------- #

_DOI_RE = re.compile(r"(10\.\d{4,9}/[-._;()/:A-Z0-9]+)", re.IGNORECASE)

def _extract_doi(msg: str) -> Optional[str]:
    m = _DOI_RE.search(msg.strip())
    return m.group(1) if m else None

def _looks_like_api_lookup(msg: str) -> bool:
    m = msg.lower().strip()
    return bool(re.match(r"^(lookup|look\s*up)\b", m)) or m.startswith("doi:") or ("openalex" in m)

def _looks_like_pick(msg: str) -> Optional[int]:
    m = re.search(r"\bpick\s+(\d+)\b", msg.lower())
    return int(m.group(1)) if m else None


# ---------------------- Drill routing helper (Service 3) ---------------------- #

def _looks_like_drill(msg: str) -> bool:
    m = msg.lower().strip()
    return any(w in m for w in ["quiz", "drill", "test me", "flashcards", "fill in the blank", "export", "progress", "a1="])


# ---------------------- Main router ---------------------- #

def route_and_respond(user_msg: str, state: QualBuddyState, chroma_path: str) -> tuple[str, QualBuddyState]:
    """
    Priority order:
    1) DOI input -> OpenAlex get_work -> transformed takeaways (Service 1)
    2) pick N -> use last_api_results -> transformed takeaways (Service 1)
    3) lookup/search -> list results + store in state.last_api_results (Service 1)
    4) drill -> tool calling loop (Service 3)
    5) else -> RAG answer (Service 2)
    """

    # -------- Service 1A: DOI-first (simplest + most reliable) --------
    doi = _extract_doi(user_msg)
    if doi:
        details = openalex_get_work(doi)  # API call

        client = get_openai_client()
        prompt = f"""
        Title: {details.get('title')}
        Year: {details.get('year')}
        Venue: {details.get('venue')}
        DOI: {doi}
        Authors: {", ".join(details.get("authors") or [])}
        Concepts: {", ".join(details.get("concepts") or [])}
        Abstract (for you to read; do not quote verbatim): {details.get("abstract")}

        Task:
        Write:
        A) Citation line (Title — Venue (Year) — DOI)
        B) 3 quals-relevant takeaways (each must be 1-2 sentences and start with an action verb like "Know", "Be able to", "Watch for")
        C) 5 key terms (comma-separated)
        D) 2 practice questions (one conceptual, one applied)

        Strict rules:
        - Use ONLY the information provided above. Do not add claims not supported by the metadata/abstract.
        - Do NOT mention "qualitative research" unless it explicitly appears above.
        - Do NOT paste the abstract verbatim.
        - Keep it concise.
        """
        resp = client.responses.create(
            model=MODEL,
            input=[
                {"role": "system", "content": "You are QualBuddy. You must not invent details beyond the provided metadata/abstract. Produce concise study takeaways."},
                {"role": "user", "content": prompt},
            ],
        )
        return resp.output_text.strip(), state

    # -------- Service 1B: pick N from last API results --------
    pick_n = _looks_like_pick(user_msg)
    if pick_n is not None and getattr(state, "last_api_results", None):
        idx = pick_n - 1
        if idx < 0 or idx >= len(state.last_api_results):
            return f"Pick a number between 1 and {len(state.last_api_results)}.", state

        chosen = state.last_api_results[idx]
        details = openalex_get_work(chosen.get("id") or chosen.get("doi") or chosen.get("openalex_id") or "")

        client = get_openai_client()
        prompt = f"""
Title: {details.get('title')}
Year: {details.get('year')}
Venue: {details.get('venue')}
Authors: {", ".join(details.get("authors") or [])}
Concepts: {", ".join(details.get("concepts") or [])}
Abstract (for you to read; do not quote verbatim): {details.get("abstract")}

Task:
Write:
- 3 quals-relevant takeaways (methods/interpretation angle)
- 5 key terms

Rules:
- Do NOT paste the abstract verbatim.
- Keep it concise.
"""
        resp = client.responses.create(
            model=MODEL,
            input=[
                {"role": "system", "content": "You are QualBuddy. Summarize and transform paper info into study takeaways."},
                {"role": "user", "content": prompt},
            ],
        )
        return resp.output_text.strip(), state

    # -------- Service 1C: lookup/search (OpenAlex) --------
    if _looks_like_api_lookup(user_msg):
        works = openalex_search(user_msg, n=3)
        # store so user can "pick 1"
        state.last_api_results = works

        if not works:
            return "I couldn’t find anything in OpenAlex for that query. Try a DOI or a more exact title.", state

        lines = ["Top matches (OpenAlex):"]
        for i, w in enumerate(works, 1):
            lines.append(f"{i}) {w.get('title')} ({w.get('year')}) — {w.get('venue')} — DOI: {w.get('doi')}")
        lines.append("\nReply with: pick 1 / pick 2 / pick 3 — OR paste a DOI directly for takeaways.")
        return "\n".join(lines), state

    # -------- Service 3: Tool-based (function calling) --------
    if _looks_like_drill(user_msg):
        return drill_mode(user_msg, state, chroma_path)

    # -------- Service 2: Semantic query (RAG) --------
    pack = ask_rag(user_msg, chroma_path=chroma_path, k=10, multi_query=True)
    snips = pack["snippets"]
    context_block = "\n\n".join([f"{s['id']} ({s['label']}):\n{s['text']}" for s in snips])

    client = get_openai_client()

    sys = (
        "You are QualBuddy, a blunt but helpful epidemiology quals coach. "
        "You MUST ground every claim in the provided snippets. "
        "If something is not supported, say 'Not in the provided notes.'"
    )

    user = f"""
STUDY SNIPPETS:
{context_block}

TASK:
Answer the user's question using ONLY the snippets. If the snippets do not contain enough information, say:
"Not in the provided notes: <what is missing>"

"Do not add outside facts. If the notes are silent, ask 1 clarification question or say what to upload."

RESPONSE FORMAT (use these exact headings):

1) Direct answer
- 4-8 sentences maximum.
- Be specific. Avoid generic filler.

2) Key concepts (from the notes)
- 3-6 bullets.
- Each bullet must include an inline citation like [S2].

3) If a model/equation is relevant
- Include the model form OR equation ONLY if it appears in the snippets or is explicitly referenced there.
- Define symbols in plain language.
- Otherwise write: "Not needed for this question based on the provided notes."

4) Practical checklist / workflow
- 4-8 bullets that a student could apply (e.g., steps for data cleaning, choosing a link function, interpreting coefficients).
- Each bullet should be grounded in the snippets with citations where possible.

5) Quick self-test
- Two questions:
  - One conceptual (“why/when”)
  - One applied (“given a scenario, what would you do?”)

CITATIONS:
- Cite snippets inline as [S#] for any claim drawn from the notes.
- Use at least 3 citations total.

USER QUESTION:
{user_msg}
"""

    resp = client.responses.create(
        model=MODEL,
        input=[{"role": "system", "content": sys}, {"role": "user", "content": user}],
    )
    return resp.output_text.strip(), state


# ---------------------- DRILL MODE: Function calling (Service 3) ---------------------- #

TOOLS = [
    {
        "type": "function",
        "name": "generate_drill",
        "description": "Generate a 4-question drill set grounded in the provided study snippets.",
        "parameters": {
            "type": "object",
            "properties": {"request": {"type": "string", "description": "The user's drill request."}},
            "required": ["request"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "grade_last_drill",
        "description": "Grade the user's answers (A1=...; A2=...; etc.) against the last generated drill and update mastery.",
        "parameters": {
            "type": "object",
            "properties": {"answers": {"type": "string", "description": "User's answers, e.g. 'A1=a; A2=...; A3=b; A4=a'"}},
            "required": ["answers"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "export_last_drill",
        "description": "Export the last drill set in Markdown so it can be shared.",
        "parameters": {
            "type": "object",
            "properties": {"format": {"type": "string", "enum": ["markdown"], "description": "Export format."}},
            "required": ["format"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "show_progress",
        "description": "Show the user's weakest topics based on tracked performance.",
        "parameters": {"type": "object", "properties": {}, "required": [], "additionalProperties": False},
        "strict": True,
    },
]


def _normalize(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", s.lower().strip())


def _extract_ineq(s: str):
    """
    Returns (op, value) like (">", 0.05) if possible.
    Supports 'greater than 0.05', '>0.05', 'p > 0.05', etc.
    """
    t = s.lower()
    t = t.replace("greater than", ">").replace("less than", "<")
    t = t.replace("at least", ">=").replace("at most", "<=")
    m = re.search(r"(>=|<=|>|<)\s*([0-9]*\.?[0-9]+)", t)
    if not m:
        return None
    return m.group(1), float(m.group(2))


def _mcq_letter(ans: str) -> Optional[str]:
    m = re.match(r"\s*([a-d])\b", ans.strip().lower())
    return m.group(1) if m else None


def _contains_keyphrase(user_a: str, key: str) -> bool:
    return _normalize(key) in _normalize(user_a)


def _parse_answers(raw: str) -> list[str]:
    matches = re.findall(r"A(\d+)\s*=\s*([^;]+)", raw, flags=re.IGNORECASE)
    if not matches:
        return []
    pairs = sorted(((int(i), ans.strip()) for i, ans in matches), key=lambda x: x[0])
    return [ans for _, ans in pairs]


def _llm_generate_drill(client, request: str, context_block: str, weak_hint: str) -> DrillSet:
    sys = (
        "You are QualBuddy in DRILL AUTHOR mode. "
        "Write drills grounded ONLY in the provided snippets. "
        "Return a DrillSet that is valid for the provided schema."
    )

    user = f"""
WEAK TOPICS (if any): {weak_hint}

STUDY SNIPPETS:
{context_block}

REQUEST:
{request}

Make a DrillSet with exactly 4 questions:
- 3 questions must be mcq (each with 4 options a-d)
- 1 question must be fill_blank
- NO short-answer questions.

ANSWER KEY RULES (must follow):
- If style == mcq: answer_key MUST be the option letter only: "a"|"b"|"c"|"d"
- If style == fill_blank: answer_key MUST be a canonical form (few words), e.g., "p > 0.05" or "Score test for the proportional odds assumption"
"""

    resp = client.responses.parse(
        model=MODEL,
        input=[{"role": "system", "content": sys}, {"role": "user", "content": user}],
        text_format=DrillSet,
    )
    return resp.output_parsed


def _grade_against_state(state: QualBuddyState, answers_raw: str) -> dict[str, Any]:
    if not state.last_quiz:
        return {"error": "No active drill to grade. Ask for a quiz first."}

    drill = DrillSet.model_validate(state.last_quiz)
    answers = _parse_answers(answers_raw)

    if len(answers) < len(drill.questions):
        return {"error": "I couldn't parse all answers. Use: A1=...; A2=...; A3=...; A4=..."}

    per_q = []
    correct_n = 0

    for i, q in enumerate(drill.questions):
        user_a = answers[i]
        key = q.answer_key
        ok = False

        if q.style == "mcq":
            key_letter = (q.answer_key or "").strip().lower()[:1]
            user_letter = _mcq_letter(user_a)
            ok = (user_letter == key_letter)

        elif q.style == "fill_blank":
            u = _extract_ineq(user_a)
            k = _extract_ineq(q.answer_key)
            if u and k:
                ok = (u[0] == k[0]) and (abs(u[1] - k[1]) < 1e-9)
            else:
                ok = _contains_keyphrase(user_a, q.answer_key)

        else:
            ok = _contains_keyphrase(user_a, q.answer_key)

        update_mastery(state, q.topic, ok)
        correct_n += int(ok)

        per_q.append(
            {
                "q": i + 1,
                "topic": q.topic,
                "correct": ok,
                "your_answer": user_a,
                "answer_key": key,
                "rationale": q.rationale,
            }
        )

    weak = weakest_topics(state, min_attempts=1, top_n=5)
    weak_list = [{"topic": t, "correct": s.correct, "attempts": s.attempts} for _, t, s in weak]

    return {"score": f"{correct_n}/{len(drill.questions)}", "per_question": per_q, "weakest_topics": weak_list}


def _format_grade(tool_out: dict[str, Any]) -> str:
    if "error" in tool_out:
        return tool_out["error"]

    lines = [f"Your Score: {tool_out['score']}", "Question Feedback:"]
    for item in tool_out["per_question"]:
        status = "Correct ✅" if item["correct"] else "Incorrect ❌"
        lines.append(
            f"Q{item['q']}: {status}\n"
            f"- Your answer: {item['your_answer']}\n"
            f"- Key: {item['answer_key']}\n"
            f"- Why: {item['rationale']}"
        )

    lines.append("\nWeakest Topics:")
    for t in tool_out["weakest_topics"]:
        lines.append(f"- {t['topic']}: {t['correct']}/{t['attempts']} correct")

    return "\n".join(lines)


def drill_mode(user_msg: str, state: QualBuddyState, chroma_path: str) -> tuple[str, QualBuddyState]:
    client = get_openai_client()

    weak = weakest_topics(state, min_attempts=2, top_n=3)
    weak_hint = ", ".join([t for _, t, _ in weak]) if weak else "none yet"
    has_active_drill = bool(state.last_quiz)

    pack = ask_rag(user_msg, chroma_path=chroma_path, k=10, multi_query=True)
    snips = pack["snippets"]
    context_block = "\n\n".join([f"{s['id']} ({s['label']}):\n{s['text']}" for s in snips])

    instructions = (
        "You are QualBuddy DRILL CONTROLLER. You MUST call exactly one tool.\n"
        "Choose based on the user message:\n"
        "- If the user asks for a quiz/drill/flashcards -> call generate_drill.\n"
        "- If the user provides answers like A1=... -> call grade_last_drill.\n"
        "- If the user asks export -> call export_last_drill.\n"
        "- If the user asks progress -> call show_progress.\n"
        "Do NOT answer directly without a tool call."
    )

    user_prompt = f"""
STATE:
- has_active_drill: {has_active_drill}
- weak_topics_hint: {weak_hint}

STUDY SNIPPETS (for grounding when generating a drill):
{context_block}

USER MESSAGE:
{user_msg}
"""

    input_list: list[dict[str, Any]] = [{"role": "user", "content": user_prompt}]

    response = client.responses.create(
        model=MODEL,
        tools=TOOLS,
        instructions=instructions,
        input=input_list,
    )

    input_list += response.output

    for item in response.output:
        if item.type != "function_call":
            continue

        args = json.loads(item.arguments or "{}")

        if item.name == "generate_drill":
            drill = _llm_generate_drill(client, args["request"], context_block, weak_hint)
            state.last_quiz = drill.model_dump()
            tool_out = {"drill": state.last_quiz}

        elif item.name == "grade_last_drill":
            tool_out = _grade_against_state(state, args["answers"])
            return _format_grade(tool_out), state

        elif item.name == "export_last_drill":
            if not state.last_quiz:
                return "No drill to export yet. Ask for a quiz first.", state
            drill = DrillSet.model_validate(state.last_quiz)
            return export_drill_markdown(drill), state

        elif item.name == "show_progress":
            weak_now = weakest_topics(state, min_attempts=1, top_n=5)
            if not weak_now:
                return "No progress yet — do a quiz first (e.g., 'Quiz me on proportional odds').", state
            lines = ["Weakest topics (so far):"]
            for _, t, s in weak_now:
                lines.append(f"- {t}: {s.correct}/{s.attempts} correct")
            lines.append("\nTry: 'Quiz me on <weakest topic> (hard)'.")
            return "\n".join(lines), state

        else:
            tool_out = {"error": f"Unknown tool: {item.name}"}

        input_list.append(
            {
                "type": "function_call_output",
                "call_id": item.call_id,
                "output": json.dumps(tool_out),
            }
        )

    final = client.responses.create(
        model=MODEL,
        tools=TOOLS,
        instructions=(
            "You are QualBuddy. Present the result to the user clearly and concisely.\n"
            "If you generated a drill: show Q1–Q4 without answer keys.\n"
        ),
        input=input_list,
    )

    return final.output_text.strip(), state