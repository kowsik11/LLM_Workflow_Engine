from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Optional

import pendulum
from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Enum as SAEnum,
    Float,
    ForeignKey,
    Integer,
    LargeBinary,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, TimestampMixin, UUIDMixin


class RoleEnum(str, Enum):
    OWNER = "owner"
    MAINTAINER = "maintainer"
    RUNNER = "runner"
    VIEWER = "viewer"


class RunStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELED = "canceled"


class StepStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    SKIPPED = "skipped"


class Project(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "projects"

    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    slug: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)

    users: Mapped[list["User"]] = relationship("User", back_populates="project")
    prompts: Mapped[list["Prompt"]] = relationship("Prompt", back_populates="project")
    presets: Mapped[list["ModelPreset"]] = relationship("ModelPreset", back_populates="project")
    workflows: Mapped[list["Workflow"]] = relationship("Workflow", back_populates="project")
    runs: Mapped[list["Run"]] = relationship("Run", back_populates="project")
    experiments: Mapped[list["Experiment"]] = relationship("Experiment", back_populates="project")
    audit_logs: Mapped[list["AuditLog"]] = relationship("AuditLog", back_populates="project")
    api_keys: Mapped[list["ApiKey"]] = relationship("ApiKey", back_populates="project")


class User(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "users"

    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False)
    email: Mapped[str] = mapped_column(String(320), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[RoleEnum] = mapped_column(SAEnum(RoleEnum), nullable=False)

    project: Mapped[Project] = relationship("Project", back_populates="users")
    api_keys: Mapped[list["ApiKey"]] = relationship("ApiKey", back_populates="user")
    audit_logs: Mapped[list["AuditLog"]] = relationship("AuditLog", back_populates="user")


class ApiKey(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "api_keys"

    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False)
    user_id: Mapped[Optional[str]] = mapped_column(ForeignKey("users.id"), nullable=True)
    key_hash: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    scopes: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    revoked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    project: Mapped[Project] = relationship("Project", back_populates="api_keys")
    user: Mapped[Optional[User]] = relationship("User", back_populates="api_keys")


class Prompt(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "prompts"
    __table_args__ = (UniqueConstraint("project_id", "name", name="uix_prompt_project_name"),)

    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    latest_version_id: Mapped[Optional[str]] = mapped_column(
        ForeignKey("prompt_versions.id"), nullable=True
    )

    project: Mapped[Project] = relationship("Project", back_populates="prompts")
    versions: Mapped[list["PromptVersion"]] = relationship(
        "PromptVersion", primaryjoin="Prompt.id == PromptVersion.prompt_id", foreign_keys="PromptVersion.prompt_id", back_populates="prompt", cascade="all, delete-orphan"
    )
    latest_version: Mapped[Optional["PromptVersion"]] = relationship(
        "PromptVersion", foreign_keys=[latest_version_id], post_update=True
    )


class PromptVersion(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "prompt_versions"
    __table_args__ = (UniqueConstraint("prompt_id", "version", name="uix_prompt_version"),)

    prompt_id: Mapped[str] = mapped_column(ForeignKey("prompts.id"), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    template_text: Mapped[str] = mapped_column(Text, nullable=False)
    variables_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    system_msg: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    created_by: Mapped[str] = mapped_column(String(255), nullable=False)

    prompt: Mapped[Prompt] = relationship("Prompt", primaryjoin="PromptVersion.prompt_id == Prompt.id", foreign_keys="PromptVersion.prompt_id", back_populates="versions")


class ModelPreset(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "model_presets"
    __table_args__ = (UniqueConstraint("project_id", "name", name="uix_preset_project_name"),)

    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    provider: Mapped[str] = mapped_column(String(255), nullable=False)
    model: Mapped[str] = mapped_column(String(255), nullable=False)
    params_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    tools_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False, default=list)
    auth_ref: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    project: Mapped[Project] = relationship("Project", back_populates="presets")


class Workflow(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "workflows"
    __table_args__ = (UniqueConstraint("project_id", "name", name="uix_workflow_project_name"),)

    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    latest_version_id: Mapped[Optional[str]] = mapped_column(
        ForeignKey("workflow_versions.id"), nullable=True
    )

    project: Mapped[Project] = relationship("Project", back_populates="workflows")
    versions: Mapped[list["WorkflowVersion"]] = relationship(
        "WorkflowVersion", primaryjoin="Workflow.id == WorkflowVersion.workflow_id", foreign_keys="WorkflowVersion.workflow_id", back_populates="workflow", cascade="all, delete-orphan"
    )
    latest_version: Mapped[Optional["WorkflowVersion"]] = relationship(
        "WorkflowVersion", foreign_keys=[latest_version_id], post_update=True
    )


class WorkflowVersion(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "workflow_versions"
    __table_args__ = (UniqueConstraint("workflow_id", "version", name="uix_workflow_version"),)

    workflow_id: Mapped[str] = mapped_column(ForeignKey("workflows.id"), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    yaml: Mapped[str] = mapped_column(Text, nullable=False)
    dag_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    created_by: Mapped[str] = mapped_column(String(255), nullable=False)

    workflow: Mapped[Workflow] = relationship("Workflow", primaryjoin="WorkflowVersion.workflow_id == Workflow.id", foreign_keys="WorkflowVersion.workflow_id", back_populates="versions")
    runs: Mapped[list["Run"]] = relationship("Run", back_populates="workflow_version")


class Run(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "runs"

    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False)
    workflow_version_id: Mapped[str] = mapped_column(ForeignKey("workflow_versions.id"), nullable=False)
    input_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    status: Mapped[RunStatus] = mapped_column(
        SAEnum(RunStatus), nullable=False, default=RunStatus.PENDING
    )
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    tags: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    trigger: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    triggered_by: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    parent_run_id: Mapped[Optional[str]] = mapped_column(ForeignKey("runs.id"), nullable=True)
    cost_usd: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    tokens_prompt: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    tokens_completion: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    project: Mapped[Project] = relationship("Project", back_populates="runs")
    workflow_version: Mapped[WorkflowVersion] = relationship(
        "WorkflowVersion", back_populates="runs"
    )
    steps: Mapped[list["Step"]] = relationship(
        "Step", back_populates="run", cascade="all, delete-orphan"
    )
    artifacts: Mapped[list["Artifact"]] = relationship(
        "Artifact", back_populates="run", cascade="all, delete-orphan"
    )
    parent_run: Mapped[Optional["Run"]] = relationship("Run", remote_side="Run.id")
    experiment_runs: Mapped[list["ExperimentRun"]] = relationship(
        "ExperimentRun", back_populates="run", cascade="all, delete-orphan"
    )


class Step(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "steps"
    __table_args__ = (UniqueConstraint("run_id", "name", "attempt", name="uix_step_attempt"),)

    run_id: Mapped[str] = mapped_column(ForeignKey("runs.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[StepStatus] = mapped_column(
        SAEnum(StepStatus), nullable=False, default=StepStatus.PENDING
    )
    attempt: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    input_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    output_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    error_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    cost_usd: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    tokens_prompt: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    tokens_completion: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    latency_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    run: Mapped[Run] = relationship("Run", back_populates="steps")
    artifacts: Mapped[list["Artifact"]] = relationship(
        "Artifact", back_populates="step", cascade="all, delete-orphan"
    )


class Artifact(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "artifacts"

    run_id: Mapped[str] = mapped_column(ForeignKey("runs.id"), nullable=False)
    step_id: Mapped[Optional[str]] = mapped_column(ForeignKey("steps.id"), nullable=True)
    kind: Mapped[str] = mapped_column(String(64), nullable=False)
    uri: Mapped[str] = mapped_column(String(1024), nullable=False)
    metadata_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)

    run: Mapped[Run] = relationship("Run", back_populates="artifacts")
    step: Mapped[Optional[Step]] = relationship("Step", back_populates="artifacts")


class Experiment(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "experiments"
    __table_args__ = (UniqueConstraint("project_id", "name", name="uix_experiment_project_name"),)

    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    hypothesis: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    project: Mapped[Project] = relationship("Project", back_populates="experiments")
    variants: Mapped[list["ExperimentVariant"]] = relationship(
        "ExperimentVariant", back_populates="experiment", cascade="all, delete-orphan"
    )
    runs: Mapped[list["ExperimentRun"]] = relationship(
        "ExperimentRun", back_populates="experiment", cascade="all, delete-orphan"
    )


class ExperimentVariant(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "experiment_variants"

    experiment_id: Mapped[str] = mapped_column(ForeignKey("experiments.id"), nullable=False)
    prompt_version_id: Mapped[str] = mapped_column(ForeignKey("prompt_versions.id"), nullable=False)
    model_preset_id: Mapped[str] = mapped_column(ForeignKey("model_presets.id"), nullable=False)
    weight: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)

    experiment: Mapped[Experiment] = relationship("Experiment", back_populates="variants")
    prompt_version: Mapped[PromptVersion] = relationship()
    model_preset: Mapped[ModelPreset] = relationship()
    experiment_runs: Mapped[list["ExperimentRun"]] = relationship(
        "ExperimentRun", back_populates="variant", cascade="all, delete-orphan"
    )


class ExperimentRun(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "experiment_runs"

    experiment_id: Mapped[str] = mapped_column(ForeignKey("experiments.id"), nullable=False)
    run_id: Mapped[str] = mapped_column(ForeignKey("runs.id"), nullable=False)
    variant_id: Mapped[str] = mapped_column(ForeignKey("experiment_variants.id"), nullable=False)
    metric_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)

    experiment: Mapped[Experiment] = relationship("Experiment", back_populates="runs")
    run: Mapped[Run] = relationship("Run", back_populates="experiment_runs")
    variant: Mapped[ExperimentVariant] = relationship("ExperimentVariant", back_populates="experiment_runs")


class AuditLog(UUIDMixin, TimestampMixin, Base):
    __tablename__ = "audit_logs"

    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id"), nullable=False)
    user_id: Mapped[Optional[str]] = mapped_column(ForeignKey("users.id"), nullable=True)
    action: Mapped[str] = mapped_column(String(255), nullable=False)
    target_type: Mapped[str] = mapped_column(String(64), nullable=False)
    target_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    diff_json: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)

    project: Mapped[Project] = relationship("Project", back_populates="audit_logs")
    user: Mapped[Optional[User]] = relationship("User", back_populates="audit_logs")


def utcnow() -> datetime:
    return pendulum.now("UTC")
