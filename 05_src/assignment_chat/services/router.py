import os
import json
import re
from typing import Any

from services.rag import ask_rag
from services.api_lookup import openalex_search
from services.state import QualBuddyState, update_mastery, weakest_topics
from services.drill_tools import DrillSet, export_drill_markdown
from services.openai_client import get_openai_client
from services.api_lookup import openalex_search, openalex_get_work

MODEL = os.getenv("QUALBUDDY_MODEL", "gpt-4o-mini")


def _looks_like_api_lookup(msg: str) -> bool:
    m = msg.lower()
    return "doi" in m or m.startswith("lookup") or "openalex" in m or "paper" in m


def _looks_like_drill(msg: str) -> bool:
    m = msg.lower()
    return any(
        w in m
        for w in [
            "quiz",
            "drill",
            "test me",
            "flashcards",
            "fill in the blank",
            "export",
            "progress",
            "a1=",
        ]
    )


def route_and_respond(user_msg: str, state: QualBuddyState, chroma_path: str) -> tuple[str, QualBuddyState]:
    # -------- Service 1: API backend (OpenAlex) --------
    def _looks_like_pick(msg: str) -> int | None:
        m = re.search(r"\bpick\s+(\d+)\b", msg.lower())
        return int(m.group(1)) if m else None

    def route_and_respond(user_msg: str, state: QualBuddyState, chroma_path: str):
        pick_n = _looks_like_pick(user_msg)
        if pick_n is not None and state.last_api_results:
            idx = pick_n - 1
            if idx < 0 or idx >= len(state.last_api_results):
                return f"Pick a number between 1 and {len(state.last_api_results)}.", state

            chosen = state.last_api_results[idx]
            # fetch fuller details (API call)
            details = openalex_get_work(chosen["id"] or chosen["doi"] or chosen["openalex_id"])

            # transform output (LLM-generated takeaways; do not print abstract verbatim)
            client = get_openai_client()
            prompt = f"""
    Title: {details.get('title')}
    Year: {details.get('year')}
    Venue: {details.get('venue')}
    Authors: {", ".join(details.get("authors") or [])}
    Concepts: {", ".join(details.get("concepts") or [])}
    Abstract (for you to read, do not quote verbatim): {details.get("abstract")}

    Task:
    Write 3 quals-relevant takeaways (methods/interpretation angle), plus 5 key terms.
    Keep it concise. No verbatim copying from the abstract.
    """
            resp = client.responses.create(
                model=MODEL,
                input=[
                    {"role": "system", "content": "You are QualBuddy. Summarize and transform paper info into study takeaways."},
                    {"role": "user", "content": prompt},
                ],
            )
            return resp.output_text.strip(), state

        if _looks_like_api_lookup(user_msg):
            works = openalex_search(user_msg, n=3)
            state.last_api_results = works

            if not works:
                return "I couldn’t find anything in OpenAlex for that query. Try a DOI or a more exact title.", state

            lines = ["Top matches (OpenAlex):"]
            for i, w in enumerate(works, 1):
                lines.append(f"{i}) {w['title']} ({w.get('year')}) — {w.get('venue')} — DOI: {w.get('doi')}")
            lines.append("\nReply with: pick 1 / pick 2 / pick 3 — and I’ll generate 3 quals-relevant takeaways.")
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
Answer the user's question using ONLY the snippets.

RESPONSE FORMAT (use these exact headings):
1) Model setup (include the cumulative-logit equation and define each term)
2) Interpretation (what β means; what the odds ratio means; note what happens when J=2)
3) Proportional odds assumption (state it precisely + why it matters)
4) How to check + what to do if violated (name at least 2 checks + 2 remedies)

CITATIONS:
- Whenever you use a snippet, cite it like [S3] inline.
- Use at least 3 citations.

END WITH:
- 2 check-for-understanding questions (not yes/no)

USER QUESTION:
{user_msg}
"""

    resp = client.responses.create(
        model=MODEL,
        input=[{"role": "system", "content": sys}, {"role": "user", "content": user}],
    )
    answer = resp.output_text.strip()
    return answer, state


# ---------------------- DRILL MODE: Function calling ---------------------- #

TOOLS = [
    {
        "type": "function",
        "name": "generate_drill",
        "description": "Generate a 4-question drill set grounded in the provided study snippets.",
        "parameters": {
            "type": "object",
            "properties": {
                "request": {"type": "string", "description": "The user's drill request."}
            },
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
            "properties": {
                "answers": {"type": "string", "description": "User's answers, e.g. 'A1=B; A2=...; A3=...; A4=...'"}
            },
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
            "properties": {
                "format": {"type": "string", "enum": ["markdown"], "description": "Export format."}
            },
            "required": ["format"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "show_progress",
        "description": "Show the user's weakest topics based on tracked performance.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False,
        },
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

def _mcq_letter(ans: str) -> str | None:
    m = re.match(r"\s*([a-d])\b", ans.strip().lower())
    return m.group(1) if m else None

def _contains_keyphrase(user_a: str, key: str) -> bool:
    return _normalize(key) in _normalize(user_a)

def _parse_answers(raw: str) -> list[str]:
    # Accept formats like: "A1=B; A2=foo; A3=bar; A4=baz"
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
            key_letter = (q.answer_key or "").strip().lower()[:1]   # expecting "a"/"b"/"c"/"d"
            user_letter = _mcq_letter(user_a)
            ok = (user_letter == key_letter)

        elif q.style == "fill_blank":
            # try inequality equivalence first
            u = _extract_ineq(user_a)
            k = _extract_ineq(q.answer_key)
            if u and k:
                ok = (u[0] == k[0]) and (abs(u[1] - k[1]) < 1e-9)
            else:
                ok = _contains_keyphrase(user_a, q.answer_key)

        else:  # short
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

    return {
        "score": f"{correct_n}/{len(drill.questions)}",
        "per_question": per_q,
        "weakest_topics": weak_list,
    }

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

    # Force tool usage (this is the assignment requirement)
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

    # 1) Ask model (expect function_call)
    response = client.responses.create(
        model=MODEL,
        tools=TOOLS,
        instructions=instructions,
        input=input_list,
    )

    # 2) Add model output items to context
    input_list += response.output

    # 3) Execute tool calls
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
                tool_out = {"error": "No drill to export yet. Ask for a quiz first."}
            else:
                drill = DrillSet.model_validate(state.last_quiz)
                tool_out = {"markdown": export_drill_markdown(drill)}
                return tool_out["markdown"], state

        elif item.name == "show_progress":
            weak_now = weakest_topics(state, min_attempts=1, top_n=5)
            tool_out = {
                "weakest_topics": [
                    {"topic": t, "correct": s.correct, "attempts": s.attempts} for _, t, s in weak_now
                ]
            }

        else:
            tool_out = {"error": f"Unknown tool: {item.name}"}

        # 4) Append tool output referencing call_id
        input_list.append(
            {
                "type": "function_call_output",
                "call_id": item.call_id,
                "output": json.dumps(tool_out),
            }
        )

    # 5) Ask model to respond to user based on tool output
    final = client.responses.create(
        model=MODEL,
        tools=TOOLS,
        instructions=(
            "You are QualBuddy. Present the result to the user clearly and concisely.\n"
            "If you generated a drill: show Q1–Q4 without answer keys.\n"
            "If you graded: show score + brief per-question feedback + weakest topics.\n"
            "If you exported: output ONLY the markdown.\n"
            "If progress: show weakest topics + what to drill next."
        ),
        input=input_list,
    )

    return final.output_text.strip(), state