from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Iterable

import yaml
from jsonschema import Draft202012Validator

from .schema import WORKFLOW_SCHEMA
from .types import NodeKind, NodeSpec, NodeTransition, WorkflowSpec


class WorkflowCompilerError(Exception):
    """Raised when workflow compilation fails."""


class WorkflowCompiler:
    """Compile workflow YAML definitions into validated specs."""

    def __init__(self, schema: Dict[str, Any] | None = None) -> None:
        self._schema = schema or WORKFLOW_SCHEMA
        self._validator = Draft202012Validator(self._schema)

    def from_file(self, path: str | Path) -> WorkflowSpec:
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        return self.compile(data)

    def compile(self, raw: Dict[str, Any]) -> WorkflowSpec:
        errors = sorted(self._validator.iter_errors(raw), key=lambda e: e.path)
        if errors:
            messages = [f"{'/'.join(map(str, err.path))}: {err.message}" for err in errors]
            raise WorkflowCompilerError("Workflow schema validation failed:\n" + "\n".join(messages))

        nodes = self._build_nodes(raw["nodes"])
        entry = raw["entry"]
        if entry not in nodes:
            raise WorkflowCompilerError(f"Entry node '{entry}' not found in workflow nodes.")

        self._validate_transitions(nodes)

        return WorkflowSpec(
            version=raw["version"],
            name=raw["name"],
            entry=entry,
            variables=raw.get("vars", {}),
            nodes=nodes,
        )

    def _build_nodes(self, nodes_dict: Dict[str, Dict[str, Any]]) -> Dict[str, NodeSpec]:
        nodes: Dict[str, NodeSpec] = {}
        for name, payload in nodes_dict.items():
            kind = NodeKind(payload["kind"])
            config = {k: v for k, v in payload.items() if k not in {"kind", "next", "on_error"}}
            transitions = self._parse_transitions(payload.get("next"))
            on_error = payload.get("on_error", {})
            nodes[name] = NodeSpec(
                name=name,
                kind=kind,
                config=config,
                transitions=transitions,
                on_error=on_error,
            )
        return nodes

    def _parse_transitions(self, next_field: Any) -> list[NodeTransition]:
        if next_field is None:
            return []
        if isinstance(next_field, str):
            return [NodeTransition(to=next_field)]
        if isinstance(next_field, Iterable):
            transitions: list[NodeTransition] = []
            for entry in next_field:
                if not isinstance(entry, dict) or "to" not in entry:
                    raise WorkflowCompilerError("Transition entries must be objects with a 'to' field.")
                transitions.append(NodeTransition(to=entry["to"], when=entry.get("when")))
            return transitions
        raise WorkflowCompilerError("Unsupported 'next' field type; must be string or array.")

    def _validate_transitions(self, nodes: Dict[str, NodeSpec]) -> None:
        for node in nodes.values():
            for transition in node.transitions:
                if transition.to not in nodes:
                    raise WorkflowCompilerError(
                        f"Node '{node.name}' references unknown next node '{transition.to}'."
                    )

    def to_json(self, spec: WorkflowSpec) -> str:
        return json.dumps(
            {
                "version": spec.version,
                "name": spec.name,
                "entry": spec.entry,
                "vars": spec.variables,
                "nodes": {
                    name: {
                        "kind": node.kind.value,
                        "config": node.config,
                        "transitions": [
                            {"to": t.to, **({"when": t.when} if t.when else {})} for t in node.transitions
                        ],
                        "on_error": node.on_error,
                    }
                    for name, node in spec.nodes.items()
                },
            },
        )
