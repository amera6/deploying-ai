from pydantic import BaseModel, Field
from typing import Literal, List

class DrillQuestion(BaseModel):
    id: str
    topic: str = Field(description="Short topic label, e.g., 'proportional odds', 'Hosmer-Lemeshow'")
    style: Literal["mcq", "fill_blank", "short"]
    prompt: str
    choices: List[str] | None = None
    answer_key: str
    rationale: str

class DrillSet(BaseModel):
    title: str
    questions: List[DrillQuestion]

def export_drill_markdown(drill: DrillSet) -> str:
    lines = [f"# {drill.title}", ""]
    for i, q in enumerate(drill.questions, 1):
        lines.append(f"## Q{i} ({q.style}) — {q.topic}")
        lines.append(q.prompt)
        if q.choices:
            for c in q.choices:
                lines.append(f"- {c}")
        lines.append("")
    lines.append("---")
    lines.append("## Answer Key")
    for i, q in enumerate(drill.questions, 1):
        lines.append(f"- Q{i}: **{q.answer_key}** — {q.rationale}")
    return "\n".join(lines)