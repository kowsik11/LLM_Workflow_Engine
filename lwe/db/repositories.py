from __future__ import annotations

from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models


class PromptRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_version(self, project_id: str, name: str, version: int | None) -> models.PromptVersion:
        stmt = (
            select(models.PromptVersion)
            .join(models.Prompt)
            .where(models.Prompt.project_id == project_id, models.Prompt.name == name)
            .order_by(models.PromptVersion.version.desc())
        )
        query = self.session.execute(stmt).scalars()
        if version is not None:
            for candidate in query:
                if candidate.version == version:
                    return candidate
            raise LookupError(f"Prompt '{name}@v{version}' not found in project {project_id}.")
        prompt_version = query.first()
        if prompt_version is None:
            raise LookupError(f"Prompt '{name}' not found in project {project_id}.")
        return prompt_version


class ModelPresetRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, project_id: str, name: str, version: int | None = None) -> models.ModelPreset:
        stmt = select(models.ModelPreset).where(
            models.ModelPreset.project_id == project_id,
            models.ModelPreset.name == name,
        )
        preset = self.session.execute(stmt).scalar_one_or_none()
        if preset is None:
            raise LookupError(f"Model preset '{name}' not found in project {project_id}.")
        return preset


class WorkflowRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_latest_version(self, project_id: str, name: str) -> models.WorkflowVersion:
        stmt = (
            select(models.WorkflowVersion)
            .join(models.Workflow)
            .where(models.Workflow.project_id == project_id, models.Workflow.name == name)
            .order_by(models.WorkflowVersion.version.desc())
        )
        version = self.session.execute(stmt).scalars().first()
        if version is None:
            raise LookupError(f"Workflow '{name}' not found in project {project_id}.")
        return version


class RunRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def add(self, run: models.Run) -> models.Run:
        self.session.add(run)
        self.session.flush()
        return run

    def add_step(self, step: models.Step) -> models.Step:
        self.session.add(step)
        self.session.flush()
        return step
