# LLM_Workflow_Engine 🚀

![Built with Love](https://img.shields.io/badge/Built%20with-❤️-ff69b4)
![License](https://img.shields.io/badge/License-MIT-blue.svg)

## Overview 🌟

The LLM_Workflow_Engine (LWE++) is a production-grade workflow engine designed for LLM-centric workloads. It provides a comprehensive solution for authoring, executing, observing, experimenting with, and collaborating on complex LLM-driven tasks. Featuring a modular architecture with a FastAPI backend, a dedicated engine for workflow execution, LLM provider integrations, and a Streamlit-based user interface, the system is built to unify the entire lifecycle of LLM applications. It supports interpreting high-level natural language requests, breaking them down into actionable steps, executing them, and presenting the results through a CLI-first experience, a robust REST API, and a minimal web UI.

## Features ✨

*   **LLM-Centric Workflow Orchestration:** 🧠 Enables dynamic planning and execution of complex workflows tailored for Large Language Models, from prompt engineering to model inference.
*   **Modular Architecture:** 🏗️ Separates concerns into distinct services and components:
    *   **CLI:** 💻 Typer-based command-line interface for authoring, managing, and running workflows.
    *   **Engine:** ⚙️ Core compiler, runner, nodes, and plugin interfaces for workflow execution.
    *   **Providers:** 🔌 Pluggable LLM provider implementations (e.g., OpenAI, Anthropic).
    *   **Tools:** 🛠️ Built-in and extensible tool plugins for enhanced workflow capabilities.
    *   **API:** 🚀 FastAPI backend for managing API requests, job queues, artifact storage, and overall system orchestration.
    *   **DB:** 🗄️ SQLAlchemy models and migrations for persistent data storage.
    *   **UI:** 🌐 Minimal Streamlit UI for monitoring, operations, and basic interaction.
*   **Deterministic & Versioned Prompts:** 📝 Manage and version prompts and model presets for consistent and reproducible results.
*   **Advanced Workflow Capabilities:** 🔄 Supports branching DAG workflows with retries, fallbacks, and human approvals.
*   **Comprehensive Observability:** 🩺 Includes run observability with detailed logs, traces, metrics, cost tracking, and token usage monitoring.
*   **Experiment Runner:** 🧪 Facilitates experimentation with prompt/model matrices and custom evaluators.
*   **Multi-User Support:** 👥 Features RBAC (Role-Based Access Control), API keys, and audit logging for secure multi-user environments.
*   **Containerized Deployment:** 🐳 Leverages Docker and Docker Compose for easy setup, deployment, and scalability.
*   **Shared DSL:** 🤝 Defines a Domain Specific Language (DSL) for consistent communication and data modeling across services (within the engine).

## Technologies Used 🛠️

*   **Backend:** Python, FastAPI, SQLAlchemy, Typer
*   **Frontend/UI:** Streamlit
*   **LLM Integration:** OpenAI, Anthropic (pluggable provider architecture)
*   **Containerization:** Docker, Docker Compose
*   **Package Management:** `pyproject.toml` (Poetry/PDM) for Python

## Setup and Installation 🚀

This project uses Docker Compose for a streamlined setup, or can be run directly via `pip`.

### Prerequisites ✅

*   Docker Desktop (or Docker Engine and Docker Compose) installed on your system (for Docker setup).
*   Python 3.11+ (for direct `pip` installation).

### Docker Compose Setup 🐳

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/kowsik11/LLM_Workflow_Engine.git
    cd LLM_Workflow_Engine
    ```

2.  **Build and run the services:**
    Navigate to the `infra` directory and start the services using Docker Compose:
    ```bash
    cd infra
    docker-compose up --build -d
    ```
    This command will:
    *   Build Docker images for the `api`, `engine`, `providers`, `tools`, and `ui` services (or relevant services defined in `docker-compose.yml`).
    *   Start all services in detached mode (`-d`).

3.  **Access the UI:**
    Once all services are up and running, you can access the web interface (UI) in your browser, typically at:
    `http://localhost:8501` (default Streamlit port, or as configured in `infra/docker-compose.yml`).

4.  **Stop the services:**
    To stop and remove the running containers, networks, and volumes:
    ```bash
    cd infra
    docker-compose down
    ```

### Direct Python Installation (CLI-first) 🐍

1.  **Create and activate a Python 3.11+ environment.**
2.  **Install the project in editable mode:**
    ```bash
    pip install -e .
    ```
3.  **Initialize a new LWE project:**
    ```bash
    lwe init
    ```
4.  **Run an example workflow (e.g., contract QA):**
    ```bash
    lwe wf run contract_qc_pipeline -i examples/inputs/contract_blocks.json
    ```

## Project Structure 📂

```
.
├── alembic.ini           # Alembic configuration for database migrations
├── lwe.db                # SQLite database file (if used)
├── pyproject.toml        # Project dependencies and metadata (Poetry/PDM)
├── README.md             # This file
├── plan.md               # Detailed roadmap
├── task.md               # Backlog and task details
├── examples/             # Sample prompts, presets, workflows, inputs, evaluators
│   ├── evaluators/
│   ├── inputs/
│   ├── presets/
│   ├── prompts/
│   └── workflows/
├── lwe/                  # Main application source code
│   ├── __init__.py
│   ├── config.py         # Configuration management
│   ├── api/              # FastAPI application for REST API
│   │   ├── __init__.py
│   │   └── main.py
│   ├── cli/              # Typer-based CLI commands
│   │   ├── __init__.py
│   │   └── main.py
│   ├── db/               # SQLAlchemy models, migrations, and database management
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── management.py
│   │   ├── models.py
│   │   ├── repositories.py
│   │   ├── session.py
│   │   └── migrations/
│   ├── engine/           # Core workflow engine components
│   │   ├── __init__.py
│   │   ├── compiler/     # Workflow compiler
│   │   ├── nodes/        # Workflow nodes
│   │   ├── plugins/      # Plugin interfaces (providers, tools)
│   │   └── runner/       # Workflow runner
│   ├── providers/        # LLM provider implementations
│   │   ├── __init__.py
│   │   ├── echo.py
│   │   ├── anthropic/
│   │   └── openai/
│   ├── tests/            # Unit and integration tests
│   ├── tools/            # Built-in tool plugins
│   │   └── stdlib/       # Standard library tools (e.g., files)
│   ├── ui/               # Streamlit dashboards
│   │   └── app.py
│   └── utils/            # Utility functions
└── lwepp.egg-info/       # Python package metadata
```

## Usage 💡

The LLM_Workflow_Engine can be interacted with primarily through its CLI, offering a powerful way to define, run, and manage LLM-centric workflows. The REST API provides programmatic access for integration into other systems, while the Streamlit UI offers a visual interface for monitoring and basic operations.

*   **CLI:** Use `lwe --help` to explore available commands for workflow management, prompt/preset definition, and more.
*   **API:** Refer to the API documentation (available at `/docs` endpoint when the FastAPI service is running) for details on interacting programmatically.
*   **UI:** Access the Streamlit UI in your browser to monitor active runs, view logs, and manage resources.

## Roadmap 🗺️

This project is under active development. Refer to `plan.md` and `task.md` for detailed roadmap and backlog information, including:

*   **Phase 1: Core Functionality**
    *   Implement basic LLM workflow planning and execution.
    *   Develop core engine capabilities for common LLM operations.
    *   Establish robust API endpoints for job submission and status tracking.
    *   Create a user-friendly CLI and basic UI for task interaction.
*   **Phase 2: Advanced Features**
    *   Integrate more sophisticated LLM models and advanced prompt techniques.
    *   Expand engine to support a wider range of custom nodes and tools.
    *   Implement artifact visualization and detailed result reporting.
    *   Add advanced user authentication and authorization.
*   **Phase 3: Scalability & Optimization**
    *   Optimize performance for large-scale LLM workloads.
    *   Implement distributed execution for the engine.
    *   Enhance error handling and resilience across all services.
    *   Improve deployment and CI/CD pipelines.

## Contributing 🤝

We welcome contributions! Please see our `CONTRIBUTING.md` (if available) for guidelines on how to contribute to this project.

## License 📄

This project is licensed under the MIT License - see the `LICENSE` file for details.
