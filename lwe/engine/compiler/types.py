from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class NodeKind(str, Enum):
    LLM = "llm"
    PYTHON = "python"
    HTTP = "http"
    APPROVAL = "approval"
    MAP = "map"
    REDUCE = "reduce"
    SLEEP = "sleep"
    SHELL = "shell"


@dataclass
class NodeTransition:
    to: str
    when: Optional[str] = None


@dataclass
class NodeSpec:
    name: str
    kind: NodeKind
    config: Dict[str, Any] = field(default_factory=dict)
    transitions: List[NodeTransition] = field(default_factory=list)
    on_error: Dict[str, Any] = field(default_factory=dict)


@dataclass
class WorkflowSpec:
    version: int
    name: str
    entry: str
    variables: Dict[str, Any] = field(default_factory=dict)
    nodes: Dict[str, NodeSpec] = field(default_factory=dict)
