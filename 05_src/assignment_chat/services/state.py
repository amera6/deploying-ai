from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Optional, List, Tuple

@dataclass
class TopicStats:
    attempts: int = 0
    correct: int = 0
    last_practiced: Optional[str] = None

@dataclass
class QualBuddyState:
    mastery: Dict[str, TopicStats] = field(default_factory=dict)
    last_topic: Optional[str] = None
    last_quiz: Optional[dict] = None
    last_api_results: List[dict] = field(default_factory=list)
    mode: str = "ask"  # ask | drill

def new_state() -> QualBuddyState:
    return QualBuddyState()

def update_mastery(state: QualBuddyState, topic: str, is_correct: bool) -> None:
    stats = state.mastery.get(topic, TopicStats())
    stats.attempts += 1
    if is_correct:
        stats.correct += 1
    stats.last_practiced = datetime.utcnow().isoformat()
    state.mastery[topic] = stats
    state.last_topic = topic

def weakest_topics(state: QualBuddyState, min_attempts: int = 2, top_n: int = 3) -> List[Tuple[float, str, TopicStats]]:
    scored = []
    for topic, stats in state.mastery.items():
        if stats.attempts >= min_attempts:
            acc = stats.correct / stats.attempts
            scored.append((acc, topic, stats))
    scored.sort(key=lambda x: x[0])
    return scored[:top_n]