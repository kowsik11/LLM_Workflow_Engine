from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

import pendulum
import structlog
import yaml
from sqlalchemy.orm import Session

from lwe.db import models
from lwe.db.repositories import ModelPresetRepository, PromptRepository
from lwe.engine.compiler.compiler import WorkflowCompiler
from lwe.engine.compiler.types import NodeKind, NodeSpec, WorkflowSpec
from lwe.engine.plugins.providers import LLMResult, ModelPresetConfig, provider_registry
from lwe.engine.plugins.tools import tool_registry
from lwe.engine.runner.context import WorkflowContext
from lwe.engine.runner.templates import create_environment, render_template

logger = structlog.get_logger(__name__)


@dataclass
class RunResult:
    run: models.Run
    output: Dict[str, Any]


class WorkflowRunner:
    """Sequential workflow runner for llm/python nodes."""

    def __init__(self) -> None:
        self.compiler = WorkflowCompiler()
        self.jinja_env = create_environment()

    def run(
        self,
        session: Session,
        workflow_version: models.WorkflowVersion,
        run_input: Dict[str, Any],
        tags: Optional[list[str]] = None,
        trigger: Optional[str] = None,
        triggered_by: Optional[str] = None,
    ) -> RunResult:
        raw_spec = workflow_version.dag_json or yaml.safe_load(workflow_version.yaml)
        spec = self.compiler.compile(raw_spec)

        run = models.Run(
            project_id=workflow_version.workflow.project_id,
            workflow_version_id=workflow_version.id,
            input_json=run_input,
            tags=tags or [],
            trigger=trigger,
            triggered_by=triggered_by,
            status=models.RunStatus.RUNNING,
            started_at=pendulum.now("UTC"),
        )
        session.add(run)
        session.flush()

        prompt_repo = PromptRepository(session)
        preset_repo = ModelPresetRepository(session)
        context = WorkflowContext(variables={**spec.variables, **run_input})

        current_node = spec.entry
        last_output: Dict[str, Any] = {}

        logger.info("workflow.run.start", run_id=run.id, workflow=spec.name)

        try:
            while current_node:
                node_spec = spec.nodes[current_node]
                step_output = self._execute_node(
                    session=session,
                    run=run,
                    node=node_spec,
                    context=context,
                    prompt_repo=prompt_repo,
                    preset_repo=preset_repo,
                )
                last_output = step_output
                current_node = self._select_next(node_spec, context)

            run.status = models.RunStatus.SUCCEEDED
        except Exception as exc:
            logger.exception("workflow.run.failed", run_id=run.id, error=str(exc))
            run.status = models.RunStatus.FAILED
            raise
        finally:
            run.finished_at = pendulum.now("UTC")
            session.flush()

        logger.info("workflow.run.success", run_id=run.id)
        return RunResult(run=run, output=last_output)

    def _execute_node(
        self,
        session: Session,
        run: models.Run,
        node: NodeSpec,
        context: WorkflowContext,
        prompt_repo: PromptRepository,
        preset_repo: ModelPresetRepository,
    ) -> Dict[str, Any]:
        started_at = pendulum.now("UTC")
        step = models.Step(
            run_id=run.id,
            name=node.name,
            type=node.kind.value,
            status=models.StepStatus.RUNNING,
            attempt=1,
            started_at=started_at,
        )
        run.steps.append(step)
        session.flush()

        try:
            if node.kind == NodeKind.PYTHON:
                result, metrics = self._execute_python(node=node, context=context)
            elif node.kind == NodeKind.LLM:
                result, metrics = self._execute_llm(
                    run=run,
                    step=step,
                    node=node,
                    context=context,
                    prompt_repo=prompt_repo,
                    preset_repo=preset_repo,
                )
            else:
                raise NotImplementedError(f"Node kind '{node.kind.value}' is not supported yet.")

            step.status = models.StepStatus.SUCCEEDED
            step.finished_at = pendulum.now("UTC")
            step.latency_ms = int((step.finished_at - started_at).total_seconds() * 1000)
            step.output_json = result
            step.cost_usd = metrics["cost_usd"]
            step.tokens_prompt = metrics["tokens_prompt"]
            step.tokens_completion = metrics["tokens_completion"]
            context.set_step_output(node.name, result)

            run.cost_usd += step.cost_usd
            run.tokens_prompt += step.tokens_prompt
            run.tokens_completion += step.tokens_completion

            return result
        except Exception as exc:
            step.status = models.StepStatus.FAILED
            step.finished_at = pendulum.now("UTC")
            step.error_text = str(exc)
            session.flush()
            raise
        finally:
            session.flush()

    def _execute_python(self, node: NodeSpec, context: WorkflowContext) -> tuple[Dict[str, Any], Dict[str, Any]]:
        fn_name = node.config.get("fn")
        if not fn_name:
            raise ValueError(f"Python node '{node.name}' requires 'fn'.")
        raw_args = node.config.get("args", {})
        rendered_args = render_template(raw_args, self._render_ctx(context), self.jinja_env)
        context.set_step_input(node.name, rendered_args)
        output = tool_registry.run(fn_name, **rendered_args)
        if not isinstance(output, dict):
            raise TypeError(f"Tool '{fn_name}' must return a dict, received {type(output).__name__}.")

        metrics = {"cost_usd": 0.0, "tokens_prompt": 0, "tokens_completion": 0}
        return output, metrics

    def _execute_llm(
        self,
        run: models.Run,
        step: models.Step,
        node: NodeSpec,
        context: WorkflowContext,
        prompt_repo: PromptRepository,
        preset_repo: ModelPresetRepository,
    ) -> tuple[Dict[str, Any], Dict[str, Any]]:
        prompt_ref = node.config.get("prompt")
        model_ref = node.config.get("model")
        if not prompt_ref or not model_ref:
            raise ValueError(f"LLM node '{node.name}' requires 'prompt' and 'model'.")

        prompt_name, prompt_version = self._parse_versioned_ref(prompt_ref)
        preset_name, preset_version = self._parse_versioned_ref(model_ref)

        prompt_version_obj = prompt_repo.get_version(run.project_id, prompt_name, prompt_version)
        preset_obj = preset_repo.get(run.project_id, preset_name, preset_version)

        rendered_input = render_template(node.config.get("input", {}), self._render_ctx(context), self.jinja_env)
        context.set_step_input(node.name, rendered_input)

        messages = self._build_messages(prompt_version_obj, rendered_input)
        provider = provider_registry.get(preset_obj.provider)
        preset_config = ModelPresetConfig(
            id=preset_obj.id,
            name=preset_obj.name,
            provider=preset_obj.provider,
            model=preset_obj.model,
            params=preset_obj.params_json,
            tools=preset_obj.tools_json,
            auth_ref=preset_obj.auth_ref,
        )
        llm_result = provider.create(preset=preset_config, messages=messages, tools=preset_config.tools)

        result_payload = {"content": llm_result.content, "raw": llm_result.raw}
        metrics = {
            "cost_usd": llm_result.cost_usd,
            "tokens_prompt": llm_result.prompt_tokens,
            "tokens_completion": llm_result.completion_tokens,
        }
        return result_payload, metrics

    def _build_messages(self, prompt_version: models.PromptVersion, rendered_input: Dict[str, Any]):
        render_ctx = {"input": rendered_input}
        content = render_template(prompt_version.template_text, render_ctx, self.jinja_env)
        from lwe.engine.plugins.providers import Message

        messages: list[Message] = []
        if prompt_version.system_msg:
            messages.append(Message(role="system", content=prompt_version.system_msg))
        messages.append(Message(role="user", content=content))
        return messages

    def _select_next(self, node: NodeSpec, context: WorkflowContext) -> Optional[str]:
        if not node.transitions:
            return None
        render_ctx = self._render_ctx(context)
        for transition in node.transitions:
            if transition.when is None:
                return transition.to
            rendered = render_template(transition.when, render_ctx, self.jinja_env)
            decision = rendered
            if isinstance(rendered, str):
                decision = rendered.strip().lower() in {"true", "1", "yes"}
            if decision:
                return transition.to
        return None

    def _render_ctx(self, context: WorkflowContext) -> Dict[str, Any]:
        return {"vars": context.variables, "steps": context.steps}

    def _parse_versioned_ref(self, ref: str) -> tuple[str, Optional[int]]:
        if "@v" in ref:
            name, version = ref.split("@v", 1)
            try:
                return name, int(version)
            except ValueError as exc:
                raise ValueError(f"Invalid version spec '{ref}'.") from exc
        return ref, None
