from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

import yaml

CONFIG_DIR = Path(".lwe")
CONFIG_FILE = CONFIG_DIR / "config.yaml"


@dataclass
class LWEConfig:
    database_url: str
    project_name: str


DEFAULT_CONFIG = LWEConfig(
    database_url=os.getenv("LWE_DATABASE_URL", "sqlite:///./lwe.db"),
    project_name="default",
)


def load_config() -> LWEConfig:
    if not CONFIG_FILE.exists():
        return DEFAULT_CONFIG
    data: Dict[str, Any] = yaml.safe_load(CONFIG_FILE.read_text(encoding="utf-8"))
    return LWEConfig(
        database_url=data.get("database_url", DEFAULT_CONFIG.database_url),
        project_name=data.get("project_name", DEFAULT_CONFIG.project_name),
    )


def save_config(config: LWEConfig) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "database_url": config.database_url,
        "project_name": config.project_name,
    }
    CONFIG_FILE.write_text(yaml.safe_dump(payload, sort_keys=False), encoding="utf-8")
