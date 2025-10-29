from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Iterable, List

from lwe.engine.plugins.tools import tool_registry


def read_json(path: str) -> Dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {"data": data}


def write_json(path: str, data: Dict[str, Any]) -> Dict[str, Any]:
    Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")
    return {"path": str(Path(path).resolve())}


def write_lines(path: str, lines: Iterable[str]) -> Dict[str, Any]:
    Path(path).write_text("\n".join(lines), encoding="utf-8")
    return {"path": str(Path(path).resolve())}


tool_registry.register("read_json", read_json)
tool_registry.register("write_json", write_json)
tool_registry.register("write_lines", write_lines)
