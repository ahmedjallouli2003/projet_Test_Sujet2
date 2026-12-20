# SmartOrder integration testing

SmartOrder pairs a Spring Boot order-management API with a Python engine that generates and repairs Java integration tests. The repository includes handwritten and generated suites, along with experiments comparing their coverage, stability, and ability to detect injected faults.

## Run the API

Install JDK 17 and start Docker with Compose support. From the repository root, run these commands in PowerShell.

```powershell
cd Smartorder
docker compose up -d --wait
.\mvnw.cmd spring-boot:run
```

The API listens on port 8085 and connects to PostgreSQL 16 on host port 5433. In another terminal, list the products with `curl.exe http://localhost:8085/api/products`. The order endpoints are under `/api/orders`. See the [business requirements](Smartorder/docs/requirements.md) and [interface contracts](Smartorder/docs/interface-contracts.md).

## Run the integration tests

With Docker running, execute the following from `Smartorder/`. Testcontainers starts its own PostgreSQL instance for the tests.

```powershell
.\mvnw.cmd clean verify
```

Look in `target/failsafe-reports/` for test results and open `target/site/jacoco/index.html` for coverage. On Linux or macOS, use `sh mvnw` in place of `.\mvnw.cmd`.

## Explore the test-generation engine

From the repository root, create a Python environment and launch the Streamlit dashboard.

```powershell
cd ai-engine
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard.py
```

For live generation and repair, set `GROQ_API_KEY` in the environment or in a local `ai-engine/.env` file. The engine reads its model and repair settings from [config.py](ai-engine/config.py).

To generate a fresh suite from the command line, first archive the existing Java tests outside `Smartorder/src/test/java/tn/enis/smartorder/generated/`. Then run `.\.venv\Scripts\python.exe main.py` from `ai-engine/`. The command exits early while that directory contains Java files. A fresh run analyzes the application, generates tests, executes them, and attempts repairs when needed.

## Repository guide

| Path | Contents |
| --- | --- |
| [Smartorder/](Smartorder/) | Java API, Maven wrapper, database configuration, requirements, and integration tests under `src/test/java/`. |
| [ai-engine/](ai-engine/) | Dashboard, generation and repair prompts, test runner, and evaluation scripts. |
| [reports/](reports/) | Project context, generation metadata, generated tests, and quality evaluation from a recorded run. |
| [experiments/](experiments/) | Archived runs, injected faults, mutation results, stability measurements, and repair benchmarks. |
| [presentations/](presentations/) | Project presentation in PowerPoint format. |
| [.smartorder-deck-build/](.smartorder-deck-build/) and `.chart-data-*/` | Presentation build scripts, preview images, chart snapshots, and intermediate decks. |
