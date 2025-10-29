# LWE++ Task Backlog

## Immediate (M1 Core Engine & CLI)
- [ ] Scaffold repository layout per spec (`lwe/` modules, `examples/`, `tests/`, etc.) with `pyproject.toml`, tooling configs, and docs stubs.
- [ ] Define SQLAlchemy models and Alembic migrations covering projects, users, prompts, versions, workflows, runs, steps, artifacts, experiments, audit logs.
- [ ] Implement workflow YAML schema (jsonschema) and compiler translating to internal DAG representation with validation for references and expressions.
- [ ] Build engine runner supporting `llm` and `python` nodes, deterministic Jinja templating context, retries placeholder, and artifact persistence.
- [ ] Add OpenAI provider plugin with environment-based credentials, support for streaming responses, and basic token accounting.
- [ ] Implement prompt and model preset registries enforcing immutability per version and linking to DB models.
- [ ] Deliver Typer-based CLI commands (`init`, `prompt/preset/workflow new|list|run`, `run show`) tied into engine and persistence.
- [ ] Assemble contract-QA example assets (prompt, preset, workflow, inputs) and validation tests to run end-to-end locally.

## Near Term (M2–M3 Enhancements)
- [ ] Extend runner with retries, timeouts, fallbacks, human approval nodes, and step cache keyed by node/input/version.
- [ ] Integrate structured JSON logging, OpenTelemetry traces, Prometheus metrics, and per-step cost/token aggregation.
- [ ] Develop experiment runner executing prompt/model matrices with pluggable evaluators and CSV reporting.
- [ ] Harden CLI/API for observability commands (`runs list`, `run tail`) and experiment workflows.

## Mid Term (M4–M5 Platform)
- [ ] Build minimal Streamlit UI: Dashboard, Runs table with filters, Run detail DAG view, Prompts, Presets, Workflows pages.
- [ ] Implement FastAPI endpoints for prompts, presets, workflows, runs, metrics, and artifacts with OpenAPI documentation.
- [ ] Add multi-user RBAC model, API key issuance with scoped permissions, middleware enforcement, and audit logging for mutating actions.
- [ ] Document deployment paths (pipx, Dockerfile, docker-compose) and update examples to support UI-driven runs.

## Optional / Stretch (M6 & Beyond)
- [ ] Introduce Celery/RQ-backed queue for asynchronous execution, map/reduce fan-out, rate limiting, and budget guardrails.
- [ ] Add advanced evaluator plugins (regex, pydantic, human feedback integrations) and extensible tool/provider discovery via entry points.
- [ ] Implement deterministic replay tooling, idempotency keys for HTTP triggers, and workflow version diffing utilities.
