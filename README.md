# Docker Infrastructure & Container Automation

Automated Dockerfiles, `docker-compose.yml` stacks, `.dockerignore` rules, daemon configurations, and supporting service files generated from a self-replenishing task queue via Gemini and GitHub Actions.

## Suggested Repository Description

`Automated Dockerfiles, docker-compose.yml stacks, .dockerignore rules, and container configs generated via Gemini and GitHub Actions.`

## Directory Layout

```text
├── services/               # Per-service images, Compose definitions, and .dockerignore files
├── apps/                   # Application container builds (Python workers, Node APIs, etc.)
├── stacks/                 # Multi-service Compose stacks and supporting configs (monitoring, DB, edge)
├── daemon/                 # Docker Engine daemon configuration (e.g., daemon.json)
├── scripts/
│   ├── dockergen.py        # Generates Docker artifacts from list.txt tasks via Gemini
│   └── next_task.py        # Appends a unique Docker task to list.txt above the trailing comma
├── .github/workflows/
│   └── daily-commit.yml    # Automated workflow for generation, commit, and push
├── list.txt                # Pipe-delimited queue of target_path|Create <description> entries
└── script.sh               # Wrapper managing queue consumption, replenishment, and commit metadata
