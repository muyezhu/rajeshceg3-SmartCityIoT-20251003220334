"""Utilities for building emergency preemption plans for traffic signals."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List

from .models import TrafficSignal


@dataclass(frozen=True)
class PreemptionPlan:
    """Represents how a traffic signal should respond to an emergency vehicle."""

    signal_id: str
    green_aspects: List[str]
    red_aspects: List[str]
    clearance_seconds: int

    def state_changes(self) -> Dict[str, str]:
        """Return the consolidated state updates for the targeted signal."""

        updates: Dict[str, str] = {}
        for aspect in self.red_aspects:
            updates[aspect] = "red"
        for aspect in self.green_aspects:
            updates[aspect] = "green"
        return updates


def build_preemption_plan(
    signal: TrafficSignal,
    *,
    preferred_aspects: Iterable[str] | None = None,
    clearance_seconds: int = 30
) -> PreemptionPlan:
    """Create a simple green-wave plan for the provided signal."""

    current_aspects = list(signal.current_state.keys())
    if not current_aspects:
        raise ValueError(
            f"Signal '{signal.id}' does not have any defined aspects to control."
        )

    preferred = [aspect for aspect in preferred_aspects or [] if aspect in current_aspects]
    if not preferred:
        preferred = [current_aspects[0]]

    red_aspects = [aspect for aspect in current_aspects if aspect not in preferred]
    return PreemptionPlan(
        signal_id=signal.id,
        green_aspects=preferred,
        red_aspects=red_aspects,
        clearance_seconds=max(clearance_seconds, 5),
    )
