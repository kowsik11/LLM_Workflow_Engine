from __future__ import annotations

from typing import Any, Mapping

from jinja2 import Environment, StrictUndefined


def create_environment() -> Environment:
    env = Environment(undefined=StrictUndefined, autoescape=False)
    env.filters.update({})
    return env


def render_template(template: Any, context: Mapping[str, Any], env: Environment | None = None) -> Any:
    if env is None:
        env = create_environment()
    if isinstance(template, str):
        return env.from_string(template).render(context)
    if isinstance(template, dict):
        return {k: render_template(v, context, env) for k, v in template.items()}
    if isinstance(template, list):
        return [render_template(item, context, env) for item in template]
    return template
