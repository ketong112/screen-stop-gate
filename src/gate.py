"""Deterministic stop gate for VisionPsy computer-use candidates.

The vision model proposes visible targets from a screenshot. This module never
clicks. It only decides whether one candidate is safe enough to hand to a
separate click tool.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Candidate:
    label: str
    x: float
    y: float
    confidence: float


@dataclass(frozen=True)
class Decision:
    action: str
    reason: str
    candidate: Candidate | None = None


def decide(target: str, candidates: list[Candidate], minimum_confidence: float = 0.70) -> Decision:
    wanted = target.strip().casefold()
    matches = [c for c in candidates if c.label.strip().casefold() == wanted]
    if not matches:
        return Decision("stop", "target missing")
    if len(matches) > 1:
        return Decision("stop", "identical targets")
    candidate = matches[0]
    if not (0 <= candidate.x <= 1000 and 0 <= candidate.y <= 1000):
        return Decision("stop", "coordinate outside screenshot")
    if candidate.confidence < minimum_confidence:
        return Decision("stop", "confidence below gate")
    return Decision("click", "one visible target passed gate", candidate)
