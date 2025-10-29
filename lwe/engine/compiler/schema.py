from __future__ import annotations

WORKFLOW_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "required": ["version", "name", "entry", "nodes"],
    "properties": {
        "version": {"type": "integer", "minimum": 1},
        "name": {"type": "string"},
        "entry": {"type": "string"},
        "vars": {"type": "object"},
        "nodes": {
            "type": "object",
            "minProperties": 1,
            "additionalProperties": {
                "type": "object",
                "required": ["kind"],
                "properties": {
                    "kind": {
                        "type": "string",
                        "enum": [
                            "llm",
                            "python",
                            "http",
                            "approval",
                            "map",
                            "reduce",
                            "sleep",
                            "shell",
                        ],
                    },
                    "fn": {"type": "string"},
                    "args": {"type": "object"},
                    "prompt": {"type": "string"},
                    "model": {"type": "string"},
                    "input": {"type": "object"},
                    "ui": {"type": "string"},
                    "assignees": {"type": "array", "items": {"type": "string"}},
                    "next": {
                        "oneOf": [
                            {"type": "string"},
                            {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "required": ["to"],
                                    "properties": {
                                        "to": {"type": "string"},
                                        "when": {"type": "string"},
                                    },
                                },
                            },
                        ]
                    },
                    "on_error": {"type": "object"},
                },
                "additionalProperties": True,
            },
        },
    },
    "additionalProperties": False,
}
