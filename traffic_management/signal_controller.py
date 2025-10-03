"""Logic for orchestrating traffic signals, including emergency preemption."""

from __future__ import annotations

from typing import Dict, List, Optional

from .models import TrafficSignal
from .preemption import PreemptionPlan, build_preemption_plan


class SignalController:
    """Manages the state of traffic signals, including emergency preemption."""

    def __init__(self, controller_id: str):
        self.controller_id = controller_id
        self.signals: Dict[str, TrafficSignal] = {}
        self.active_emergency_mode = False
        self.preemption_log: List[PreemptionPlan] = []

    def register_signal(self, signal_object: TrafficSignal):
        if not isinstance(signal_object, TrafficSignal):
            raise ValueError("Invalid object type. Expected TrafficSignal.")

        if signal_object.id in self.signals:
            print(f"Warning: Signal with ID '{signal_object.id}' is already registered. Overwriting.")

        self.signals[signal_object.id] = signal_object
        print(f"SignalController '{self.controller_id}': Registered signal '{signal_object.id}'.")

    def set_signal_state(self, signal_id: str, new_state_dict: dict):
        if signal_id not in self.signals:
            print(f"SignalController '{self.controller_id}': Error - Signal '{signal_id}' not found.")
            return

        signal = self.signals[signal_id]
        try:
            signal.change_state(new_state_dict)
            print(
                f"SignalController '{self.controller_id}': Signal '{signal_id}' state changed to {new_state_dict}. "
                f"Current full state: {signal.current_state}"
            )
        except ValueError as err:
            print(
                f"SignalController '{self.controller_id}': Error changing state for signal '{signal_id}': {err}"
            )

    def handle_emergency_vehicle_approach(
        self,
        vehicle_id: str,
        vehicle_location: tuple,
        vehicle_route: list,
    ) -> Optional[PreemptionPlan]:
        print(
            f"SignalController '{self.controller_id}': Received emergency vehicle approach: "
            f"ID='{vehicle_id}', Location={vehicle_location}, Route={vehicle_route}"
        )
        self.active_emergency_mode = True

        if not vehicle_route:
            print(
                f"SignalController '{self.controller_id}': No route information for vehicle '{vehicle_id}'. "
                "Cannot determine target signal."
            )
            return None

        next_leg = vehicle_route[0]
        if isinstance(next_leg, dict):
            target_signal_id = next_leg.get("signal_id")
            preferred_approach = next_leg.get("approach")
            clearance = next_leg.get("clearance_seconds", 30)
        else:
            target_signal_id = next_leg
            preferred_approach = None
            clearance = 30

        if not target_signal_id:
            print(
                f"SignalController '{self.controller_id}': Route entry did not include a signal id for "
                f"vehicle '{vehicle_id}'."
            )
            return None

        if target_signal_id not in self.signals:
            print(
                f"SignalController '{self.controller_id}': Target signal '{target_signal_id}' for vehicle '{vehicle_id}' "
                "not registered with this controller."
            )
            return None

        relevant_signal = self.signals[target_signal_id]
        print(
            f"SignalController '{self.controller_id}': Controlling signal '{relevant_signal.id}' for vehicle '{vehicle_id}'."
        )

        preferred_aspects = [preferred_approach] if preferred_approach else None
        plan = build_preemption_plan(
            relevant_signal,
            preferred_aspects=preferred_aspects,
            clearance_seconds=clearance,
        )
        print(
            f"SignalController '{self.controller_id}': Applying preemption plan for signal '{plan.signal_id}' "
            f"with green aspects {plan.green_aspects} for {plan.clearance_seconds}s."
        )

        self.preemption_log.append(plan)
        self.set_signal_state(relevant_signal.id, plan.state_changes())
        return plan

    def end_emergency_preemption(self, signal_id_to_reset: Optional[str] = None):
        self.active_emergency_mode = False
        print(f"SignalController '{self.controller_id}': Emergency preemption mode ended.")

        if signal_id_to_reset and signal_id_to_reset in self.signals:
            signal = self.signals[signal_id_to_reset]
            default_red_state = {aspect: "red" for aspect in signal.current_state.keys()}
            if default_red_state:
                print(
                    f"SignalController '{self.controller_id}': Reverting signal '{signal_id_to_reset}' to default red state:" \
                    f"{default_red_state}."
                )
                self.set_signal_state(signal_id_to_reset, default_red_state)
        else:
            print(
                f"SignalController '{self.controller_id}': No specific signal ID to reset or signal not found. "
                "Consider logic to reset all managed signals or resume normal cycles."
            )

    def get_signal_current_states(self, signal_id: str = None):
        if signal_id:
            signal = self.signals.get(signal_id)
            return signal.current_state if signal else None
        return {sid: signal.current_state for sid, signal in self.signals.items()}
