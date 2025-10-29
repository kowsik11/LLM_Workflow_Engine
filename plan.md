# LWE++ Project Plan

## Vision & Scope
- Deliver a single workflow engine covering definition, execution, observability, and debugging for LLM-centric workloads.
- Guarantee reproducible runs via versioned prompts, presets, and pinned tool/plugin versions.
- Support branching DAGs, retries, fallbacks, and human approvals while remaining CLI-first.
- Provide multi-user access with RBAC, API keys, audit trails, and cost awareness.
- Ship a minimal web UI to monitor runs and launch workflows for non-CLI personas.

## Architecture Snapshot
- FastAPI gateway fronts the engine, exposing REST endpoints for runs, artifacts, prompts, presets, workflows, metrics, and admin actions.
- Engine compiles YAML workflow specs to DAGs, executes nodes (LLM, Python, HTTP, approval, map/reduce, sleep, shell) with deterministic Jinja templating.
- Persistence handled by Postgres (prod) / SQLite (dev) via SQLAlchemy + Alembic; captures projects, users, prompts, presets, workflow versions, runs, steps, artifacts, experiments, audit logs.
- Optional Celery/RQ queue enables asynchronous and concurrent execution with backoff and budget enforcement.
- Plugin system covers providers (OpenAI, Anthropic, Azure) and tool/adapters discovered via entry points or local `plugins/`.

## Milestones
- **M1 Core Engine & CLI:** DAG compiler, sequential runner (LLM/Python nodes), SQLite persistence, core CLI (`init`, prompt/preset/workflow commands, run inspect); execute contract-QA example.
- **M2 Observability & Resilience:** Retries, timeouts, fallbacks, structured logging, cost/token tracking, OpenTelemetry tracing, Prometheus metrics.
- **M3 Experimentation:** Prompt/model matrix executor with pluggable evaluators and CSV reporting.
- **M4 Web UI v0:** Streamlit dashboards for runs, prompts, presets, workflows with DAG visualization and basic run control.
- **M5 Security & RBAC:** Multi-user projects, roles, scoped API keys, audit logging enforcement.
- **M6 Queue & Parallelism (optional):** Celery/RQ integration, map/reduce fan-out/in semantics, budget-based throttling.

## Key Decisions & Standards
- Python 3.11+, FastAPI, Typer, SQLAlchemy 2.x, Pydantic v2, Jinja2, OpenTelemetry, Prometheus instrumentator, Ruff/Black/Mypy toolchain.
- Workflow spec v1 YAML with Jinja sandbox, immutable prompt/model versions, deterministic mode toggles, step-level caching keyed by node/input/version.
- Observability via structured JSON logs, OTLP-exported traces, Prometheus metrics; UI built with Streamlit initially for fast delivery.
- Secrets stored via env or file vault; never persist provider credentials in DB; API keys hashed and scoped.

## Risks & Mitigations
- **Provider limits/cost spikes:** Implement retries with jitter, per-project/provider budgets, and queue-based throttling.
- **Prompt drift:** Enforce immutable versions, pin metadata per run, supply deterministic replay tooling.
- **Security gaps:** Adopt RBAC, audit logs, hashed API keys, and secrets isolation; gate privileged actions by scope.
- **Scope creep:** Anchor work to milestones and acceptance criteria; ship optional features (queue, UI enhancements) behind flags.
