from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from lwe import providers  # noqa: F401
from lwe import tools  # noqa: F401
from lwe.db import models
from lwe.db.base import Base
from lwe.engine.runner.core import WorkflowRunner


def setup_database() -> Session:
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=engine)
    return Session(bind=engine)


def test_runner_executes_python_and_echo_nodes():
    session = setup_database()

    project = models.Project(name="Demo", slug="demo")
    session.add(project)
    session.flush()

    prompt = models.Prompt(project_id=project.id, name="demo_prompt", description="demo")
    session.add(prompt)
    session.flush()

    prompt_version = models.PromptVersion(
        prompt_id=prompt.id,
        version=1,
        template_text="Echo: {{ input.payload }}",
        system_msg="system",
        variables_json={},
        metadata_json={},
        created_by="tests",
    )
    session.add(prompt_version)
    session.flush()
    prompt.latest_version_id = prompt_version.id

    preset = models.ModelPreset(
        project_id=project.id,
        name="demo_preset",
        provider="echo",
        model="echo-model",
        params_json={},
        tools_json=[],
    )
    session.add(preset)
    session.flush()

    workflow = models.Workflow(project_id=project.id, name="demo_workflow", description="")
    session.add(workflow)
    session.flush()

    output_path = "test_output.json"

    raw_spec = {
        "version": 1,
        "name": "demo_workflow",
        "entry": "start",
        "vars": {},
        "nodes": {
            "start": {
                "kind": "python",
                "fn": "write_json",
                "args": {"path": output_path, "data": {"foo": "bar"}},
                "next": "ask",
            },
            "ask": {
                "kind": "llm",
                "prompt": "demo_prompt@v1",
                "model": "demo_preset",
                "input": {"payload": "{{ vars.text }}"},
            },
        },
    }

    workflow_version = models.WorkflowVersion(
        workflow_id=workflow.id,
        version=1,
        yaml="",
        dag_json=raw_spec,
        created_by="tests",
    )
    session.add(workflow_version)
    session.flush()
    workflow.latest_version_id = workflow_version.id

    runner = WorkflowRunner()
    result = runner.run(
        session=session,
        workflow_version=workflow_version,
        run_input={"text": "hello"},
    )

    assert result.run.status == models.RunStatus.SUCCEEDED
    assert "Echo:" in result.output["content"]

    from pathlib import Path

    path = Path(output_path)
    if path.exists():
        path.unlink()
