from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict


class ToolExecutionError(RuntimeError):
    """Raised when tool execution fails."""


@dataclass
class ToolSpec:
    name: str
    run_callable: Callable[..., Dict[str, Any]]
    input_schema: Dict[str, Any] | None = None
    output_schema: Dict[str, Any] | None = None


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: Dict[str, ToolSpec] = {}

    def register(
        self,
        name: str,
        fn: Callable[..., Dict[str, Any]],
        input_schema: Dict[str, Any] | None = None,
        output_schema: Dict[str, Any] | None = None,
    ) -> None:
        self._tools[name] = ToolSpec(name=name, run_callable=fn, input_schema=input_schema, output_schema=output_schema)

    def get(self, name: str) -> ToolSpec:
        if name not in self._tools:
            raise KeyError(f"Tool '{name}' is not registered.")
        return self._tools[name]

    def run(self, name: str, **kwargs: Any) -> Dict[str, Any]:
        tool = self.get(name)
        try:
            return tool.run_callable(**kwargs)
        except Exception as exc:
            raise ToolExecutionError(f"Tool '{name}' execution failed: {exc}") from exc


tool_registry = ToolRegistry()
