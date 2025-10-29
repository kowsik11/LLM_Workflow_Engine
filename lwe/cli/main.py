from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import typer
import yaml
from rich.console import Console
from sqlalchemy import select

from lwe import __version__
from lwe.config import LWEConfig, load_config, save_config
from lwe.db import models
from lwe.db.management import init_db
from lwe.db.session import DatabaseSessionManager
from lwe.engine.compiler.compiler import WorkflowCompiler, WorkflowCompilerError
from lwe.engine.runner.core import WorkflowRunner
from lwe import providers  # noqa: F401 ensure providers registered
from lwe.tools import stdlib  # noqa: F401 ensure stdlib tools registered
from lwe.utils.slugify import slugify

console = Console()
app = typer.Typer(help="LWE++ Workflow Engine CLI")
prompt_app = typer.Typer(help="Prompt management commands.")
preset_app = typer.Typer(help="Model preset commands.")
workflow_app = typer.Typer(help="Workflow commands.")
run_app = typer.Typer(help="Run inspection commands.")

app.add_typer(prompt_app, name="prompt")
app.add_typer(preset_app, name="preset")
app.add_typer(workflow_app, name="wf")
app.add_typer(run_app, name="run")


def get_session_manager(config: LWEConfig) -> DatabaseSessionManager:
    return DatabaseSessionManager(config.database_url)


def ensure_project(session, name: str) -> models.Project:
    slug = slugify(name)
    stmt = select(models.Project).where(models.Project.slug == slug)
    project = session.execute(stmt).scalar_one_or_none()
    if project is None:
        project = models.Project(name=name, slug=slug)
        session.add(project)
        session.flush()
    return project


@app.command()
def version() -> None:
    """Display CLI version."""
    console.print(f"LWE++ CLI v{__version__}")


@app.command()
def init(
    database_url: Optional[str] = typer.Option(None, help="Database URL, defaults to sqlite:///./lwe.db"),
    project_name: str = typer.Option("Default Project", help="Project to initialize"),
) -> None:
    """Create local config and bootstrap the database schema."""
    config = load_config()
    if database_url:
        config.database_url = database_url
    config.project_name = project_name
    save_config(config)

    init_db(config.database_url)

    manager = get_session_manager(config)
    with manager.session_scope() as session:
        project = ensure_project(session, project_name)
        console.print(f"Initialized project '{project.name}' ({project.slug}) using {config.database_url}")


@prompt_app.command("new")
def prompt_new(
    name: str = typer.Argument(..., help="Prompt name"),
    file: Path = typer.Option(..., "--file", "-f", help="Prompt YAML specification"),
    description: str = typer.Option("", help="Prompt description"),
    created_by: str = typer.Option("cli", help="Author identifier"),
) -> None:
    """Create a new prompt version from YAML spec."""
    config = load_config()
    manager = get_session_manager(config)
    payload = yaml.safe_load(file.read_text(encoding="utf-8"))

    template = payload.get("template", "")
    system_msg = payload.get("system", "")
    variables = payload.get("input_schema", {})
    metadata = payload.get("validators", [])

    with manager.session_scope() as session:
        project = ensure_project(session, config.project_name)
        prompt = (
            session.execute(
                select(models.Prompt).where(
                    models.Prompt.project_id == project.id,
                    models.Prompt.name == name,
                )
            ).scalar_one_or_none()
        )
        if prompt is None:
            prompt = models.Prompt(project_id=project.id, name=name, description=description)
            session.add(prompt)
            session.flush()

        version_number = max((v.version for v in prompt.versions), default=0) + 1
        prompt_version = models.PromptVersion(
            prompt_id=prompt.id,
            version=version_number,
            template_text=template,
            system_msg=system_msg,
            variables_json=variables,
            metadata_json={"validators": metadata},
            created_by=created_by,
        )
        session.add(prompt_version)
        session.flush()
        prompt.latest_version_id = prompt_version.id
        console.print(f"Stored prompt {name}@v{version_number}")


@prompt_app.command("list")
def prompt_list() -> None:
    """List prompts in the current project."""
    config = load_config()
    manager = get_session_manager(config)
    with manager.session_scope() as session:
        project = ensure_project(session, config.project_name)
        prompts = (
            session.execute(
                select(models.Prompt).where(models.Prompt.project_id == project.id).order_by(models.Prompt.name)
            ).scalars().all()
        )
        for prompt in prompts:
            latest = prompt.latest_version.version if prompt.latest_version else "n/a"
            console.print(f"- {prompt.name} (latest v{latest})")


@preset_app.command("new")
def preset_new(
    name: str = typer.Argument(...),
    provider: str = typer.Option("openai"),
    model: str = typer.Option("gpt-4o"),
    params: str = typer.Option("{}", help="JSON payload of model params"),
) -> None:
    """Register a model preset."""
    config = load_config()
    manager = get_session_manager(config)
    params_payload = json.loads(params)
    with manager.session_scope() as session:
        project = ensure_project(session, config.project_name)
        preset = models.ModelPreset(
            project_id=project.id,
            name=name,
            provider=provider,
            model=model,
            params_json=params_payload,
            tools_json=[],
        )
        session.add(preset)
        console.print(f"Stored preset {name} ({provider}:{model})")


@preset_app.command("list")
def preset_list() -> None:
    """List model presets."""
    config = load_config()
    manager = get_session_manager(config)
    with manager.session_scope() as session:
        project = ensure_project(session, config.project_name)
        presets = (
            session.execute(
                select(models.ModelPreset).where(models.ModelPreset.project_id == project.id).order_by(models.ModelPreset.name)
            ).scalars().all()
        )
        for preset in presets:
            console.print(f"- {preset.name} ({preset.provider}:{preset.model})")


@workflow_app.command("new")
def workflow_new(
    name: str = typer.Argument(..., help="Workflow name"),
    file: Path = typer.Option(..., "--file", "-f", help="Workflow YAML spec"),
    description: str = typer.Option("", help="Workflow description"),
    created_by: str = typer.Option("cli", help="Author identifier"),
) -> None:
    """Create or update a workflow version."""
    config = load_config()
    manager = get_session_manager(config)
    raw_spec = yaml.safe_load(file.read_text(encoding="utf-8"))
    compiler = WorkflowCompiler()
    try:
        compiler.compile(raw_spec)
    except WorkflowCompilerError as exc:
        typer.echo(f"Validation failed: {exc}")
        raise typer.Exit(code=1)

    with manager.session_scope() as session:
        project = ensure_project(session, config.project_name)
        workflow = (
            session.execute(
                select(models.Workflow).where(
                    models.Workflow.project_id == project.id,
                    models.Workflow.name == name,
                )
            ).scalar_one_or_none()
        )
        if workflow is None:
            workflow = models.Workflow(project_id=project.id, name=name, description=description)
            session.add(workflow)
            session.flush()

        version_number = max((v.version for v in workflow.versions), default=0) + 1
        workflow_version = models.WorkflowVersion(
            workflow_id=workflow.id,
            version=version_number,
            yaml=file.read_text(encoding="utf-8"),
            dag_json=raw_spec,
            created_by=created_by,
        )
        session.add(workflow_version)
        session.flush()
        workflow.latest_version_id = workflow_version.id
        console.print(f"Stored workflow {name}@v{version_number}")


@workflow_app.command("validate")
def workflow_validate(file: Path = typer.Argument(...)) -> None:
    """Validate a workflow file."""
    compiler = WorkflowCompiler()
    raw_spec = yaml.safe_load(file.read_text(encoding="utf-8"))
    try:
        compiler.compile(raw_spec)
        console.print(f"{file} validation passed.")
    except WorkflowCompilerError as exc:
        typer.echo(f"Validation failed: {exc}")
        raise typer.Exit(code=1)


@workflow_app.command("run")
def workflow_run(
    name: str = typer.Argument(...),
    vars_file: Optional[Path] = typer.Option(None, "--vars", "-v", help="JSON file with input variables"),
) -> None:
    """Execute a workflow by name."""
    config = load_config()
    manager = get_session_manager(config)
    payload = json.loads(vars_file.read_text(encoding="utf-8")) if vars_file else {}

    with manager.session_scope() as session:
        project = ensure_project(session, config.project_name)
        workflow_version = (
            session.execute(
                select(models.WorkflowVersion)
                .join(models.Workflow, models.WorkflowVersion.workflow_id == models.Workflow.id)
                .where(models.Workflow.project_id == project.id, models.Workflow.name == name)
                .order_by(models.WorkflowVersion.version.desc())
            ).scalars().first()
        )
        if workflow_version is None:
            typer.echo(f"Workflow '{name}' not found.")
            raise typer.Exit(code=1)

        runner = WorkflowRunner()
        result = runner.run(session=session, workflow_version=workflow_version, run_input=payload)
        console.print(f"Run {result.run.id} completed with status {result.run.status.value}")
        console.print(json.dumps(result.output, indent=2))


@run_app.command("show")
def run_show(run_id: str = typer.Argument(...)) -> None:
    """Show run details."""
    config = load_config()
    manager = get_session_manager(config)
    with manager.session_scope() as session:
        run = session.get(models.Run, run_id)
        if run is None:
            typer.echo(f"Run {run_id} not found.")
            raise typer.Exit(code=1)
        console.print(f"Run {run.id} - status {run.status.value}")
        for step in run.steps:
            console.print(
                f"  [{step.status.value}] {step.name} ({step.type}) "
                f"tokens={step.tokens_prompt + step.tokens_completion} cost=${step.cost_usd:.4f}"
            )


def app_factory() -> typer.Typer:
    return app


def main() -> None:
    app()
