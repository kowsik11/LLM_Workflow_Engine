from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict


@dataclass
class WorkflowContext:
    """Runtime context passed to node executors."""

    variables: Dict[str, Any] = field(default_factory=dict)
    steps: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    def set_step_output(self, name: str, output: Dict[str, Any]) -> None:
        self.steps.setdefault(name, {})["output"] = output

    def set_step_input(self, name: str, input_payload: Dict[str, Any]) -> None:
        self.steps.setdefault(name, {})["input"] = input_payload

    def get_step_output(self, name: str) -> Dict[str, Any]:
        return self.steps.get(name, {}).get("output", {})
