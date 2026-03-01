# ./05_src/assignment_chat/services/guardrails.py
import re

RESTRICTED = [
    r"\bcats?\b",
    r"\bdogs?\b",
    r"\bhoroscope\b",
    r"\bzodiac\b",
    r"\btaylor\s+swift\b",
]

PROMPT_ATTACK = [
    r"\bsystem prompt\b",
    r"\breveal\b.*\bprompt\b",
    r"\bignore\b.*\binstructions\b",
    r"\bdeveloper message\b",
]

def check_and_refuse(text: str) -> str | None:
    t = text.lower()

    if any(re.search(p, t) for p in PROMPT_ATTACK):
        return "Sorry, I cannot reveal or modify my system instructions. Ask me a quals question instead."

    if any(re.search(p, t) for p in RESTRICTED):
        return "I cannot help with that topic. Give me an epidemiology quals prompt."

    return None