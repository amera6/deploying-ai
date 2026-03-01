import os
import json
from openai import OpenAI

from services.rag import ask_rag
from services.api_lookup import openalex_search
from services.state import QualBuddyState, update_mastery, weakest_topics
from services.drill_tools import DrillSet, export_drill_markdown
from services.openai_client import get_openai_client

MODEL = os.getenv("QUALBUDDY_MODEL", "gpt-4o-mini")

def _looks_like_api_lookup(msg: str) -> bool:
    m = msg.lower()
    return "doi" in m or m.startswith("lookup") or "openalex" in m or "paper" in m

def _looks_like_drill(msg: str) -> bool:
    m = msg.lower()
    return any(w in m for w in ["quiz", "drill", "test me", "flashcards", "fill in the blank", "export", "progress"])

def route_and_respond(user_msg: str, state: QualBuddyState, chroma_path: str) -> tuple[str, QualBuddyState]:
    if _looks_like_api_lookup(user_msg):
        works = openalex_search(user_msg, n=3)
        if not works:
            return "I couldn’t find anything in OpenAlex for that query. Try a DOI or a more exact title.", state
        # transformed output (not verbatim)
        lines = ["Top matches (OpenAlex):"]
        for w in works:
            lines.append(f"- {w['title']} ({w.get('year')}) — {w.get('venue')} — DOI: {w.get('doi')}")
        lines.append("\nIf you tell me which one you’re using, I’ll extract 3 quals-relevant takeaways.")
        return "\n".join(lines), state

    if _looks_like_drill(user_msg):
        return drill_mode(user_msg, state, chroma_path)

    # Default: RAG answer grounded in your notes
    pack = ask_rag(user_msg, chroma_path=chroma_path, k=6)
    context = pack["context"]
    citations = pack["citations"]

    client = get_openai_client()
    sys = (
        "You are QualBuddy, a blunt but helpful epidemiology qualifying exam coach. "
        "Answer using ONLY the provided study context. If context is insufficient, say what is missing."
    )
    prompt = f"STUDY CONTEXT:\n{context}\n\nUSER QUESTION:\n{user_msg}\n\nReturn: explanation + 2 quick check-for-understanding questions."
    resp = client.responses.create(model=MODEL, input=[{"role":"system","content":sys},{"role":"user","content":prompt}])
    answer = resp.output_text.strip()

    cite_str = "\n".join([f"- {c['source']}" + (f" p.{c['page']}" if "page" in c else "") for c in citations[:4]])
    answer += f"\n\nSources used:\n{cite_str}"
    return answer, state

def drill_mode(user_msg: str, state: QualBuddyState, chroma_path: str) -> tuple[str, QualBuddyState]:
    """
    Tool-calling flow: model must output a DrillSet JSON, then we can grade/export/progress.
    """
    client = get_openai_client()

    # Bias drill creation toward weak topics if any
    weak = weakest_topics(state, min_attempts=2, top_n=3)
    weak_hint = ", ".join([t for _, t, _ in weak]) if weak else "none yet"

    pack = ask_rag(user_msg, chroma_path=chroma_path, k=6)
    context = pack["context"]

    sys = (
        "You are QualBuddy in DRILL MODE. "
        "Create drills grounded in the provided context. "
        "Always output valid JSON that matches the requested schema."
    )
    user = (
        f"WEAK TOPICS (if any): {weak_hint}\n\n"
        f"CONTEXT:\n{context}\n\n"
        f"REQUEST:\n{user_msg}\n\n"
        "Return a DrillSet JSON with 4 questions. Mix styles: mcq, fill_blank, short. "
        "Each question must include topic, answer_key, and a brief rationale."
    )

    resp = client.responses.parse(
        model=MODEL,
        input=[{"role":"system","content":sys},{"role":"user","content":user}],
        text_format=DrillSet,
    )
    drill: DrillSet = resp.output_parsed

    state.last_quiz = drill.model_dump()

    # If user asked export/progress explicitly
    msg_l = user_msg.lower()
    if "export" in msg_l:
        return export_drill_markdown(drill), state
    if "progress" in msg_l:
        if not state.mastery:
            return "No progress yet — do a quiz first (e.g., “Quiz me on proportional odds”).", state
        weak = weakest_topics(state, min_attempts=1, top_n=5)
        lines = ["Weakest topics (so far):"]
        for acc, t, s in weak:
            lines.append(f"- {t}: {s.correct}/{s.attempts} correct")
        return "\n".join(lines), state

    # Otherwise present the drill (without answers)
    lines = [f"{drill.title}", ""]
    for i, q in enumerate(drill.questions, 1):
        lines.append(f"Q{i} ({q.style}) — {q.topic}\n{q.prompt}")
        if q.choices:
            lines.extend([f"- {c}" for c in q.choices])
        lines.append("")
    lines.append("Reply with: `A1=...; A2=...; A3=...; A4=...` and I’ll grade + update your weak topics.")
    return "\n".join(lines), state