# Automated Blog Writer Agent (ADK Example)

A production-grade, multi-agent sequential workflow built using the **Google Agent Development Kit (ADK)**. This agent automate research, drafting, copy-editing, and draft-publishing of technical blog posts to Medium. 

It is fully aligned with the **AgentOps Code Review Matrix** standards, incorporating structured logging, distributed tracing, explicit validation schemas, context compaction, persistent state services, and human-in-the-loop confirmations.

---

## 🏗️ Architecture & Multi-Agent Flow

The workflow is structured as a `SequentialAgent` pipeline containing 4 specialized agents:

```mermaid
graph TD
    User([User Prompt]) --> Researcher
    subgraph SequentialAgent [BlogWriterWorkflow]
        Researcher[Researcher Agent] -->|Reads URL & extracts notes| Writer[Writer Agent]
        Writer -->|Drafts Markdown post| Editor[Editor Agent]
        Editor -->|Polishes copy & tone| Publisher[Publisher Agent]
    end
    Publisher -->|Wrapped in HITL Confirmation| MediumAPI[Medium Drafts]
```

1. **Researcher Agent** (`gemini-3.5-flash`): Gathers material from an input brief and an optional URL (using `fetch_web_page_content`) and generates detailed research notes.
2. **Writer Agent** (`gemini-3.1-pro-preview`): Formulates an engaging, structured blog post in Markdown based on the research notes.
3. **Editor Agent** (`gemini-3.1-pro-preview`): Reviews the post against constraints, fixes grammar, enhances tone, and optimizes SEO keywords.
4. **Publisher Agent** (`gemini-3.5-flash`): Extracts the H1 header as the post title and calls the `publish_to_medium` tool (requiring explicit human confirmation) to publish the draft.

---

## 🌟 Core Features

### 1. Robust Tool Design & Validation
* **Strict Pydantic Schemas:** Both tools use explicit input and output schemas (`WebReaderInput`/`WebReaderOutput` and `PublishInput`/`PublishOutput`) to strictly validate LLM-generated arguments and output results.
* **Guided Error Recovery:** Handlers return actionable troubleshooting steps directly back to the LLM context in case of timeouts, rate-limits, or missing credentials.

### 2. Context & Memory management
* **History Compaction:** Integrates `EventsCompactionConfig` with `LlmEventSummarizer` to perform sliding-window summarization on session event histories every 3 steps, preventing context window bloat.
* **Persistent Session State:** Utilizes `VertexAiSessionService` and `VertexAiMemoryBankService` for state and conversational history persistence across turns, with a defensive fallback to local in-memory services for developer environments.
* **Async Memory Operations:** Saves session context to the long-term memory bank inside an asynchronous task (`asyncio.create_task`) to prevent UI blocking.

### 3. Safety & Human-in-the-Loop Hooks
* **Input Pre-validation:** Employs a `before_model_callback` on the Researcher agent to prevent execution on empty or excessively short briefs.
* **Human-in-the-Loop Hook:** The `publish_to_medium` tool is wrapped with `require_confirmation=True`. High-stakes publishing actions halt execution and prompt the runner for explicit authorization before publishing.

### 4. Telemetry & Observability
* **Structured JSON Logging:** Implements a custom `StructuredLoggingPlugin` that outputs execution telemetry to stdout as structured JSON objects.
* **Intent vs. Outcome Capture:** Plugin intercepts and logs detailed spans for `before_agent`, `after_agent`, `before_model`, `after_model`, `before_tool`, and `after_tool`.
* **PII Redaction:** Automatically scrubs arguments matching key patterns like `token`, `key`, or `secret` and replaces them with `[REDACTED]`.
* **Distributed Tracing:** Auto-instruments ADK execution spans using `openinference-instrumentation-google-adk` and OpenTelemetry to allow request tracing.

---

## 🛠️ Getting Started

### Prerequisites
* Python 3.13+
* [uv](https://github.com/astral-sh/uv) (recommended package manager)

### Installation
Clone the repository and install dependencies using `uv`:
```bash
uv sync
```

### Environment Configuration
Create a `.env` file in the root directory:
```bash
GEMINI_API_KEY=your_gemini_api_key
MEDIUM_INTEGRATION_TOKEN=your_medium_integration_token
```

### Running the Workflow
Execute the end-to-end local test runner:
```bash
uv run python main.py
```

### Running the Agent CLI
For comprehensive usage instructions of the Google ADK CLI commands (such as running, debugging, and deploying), refer to the [ADK CLI Guide](file:///usr/local/google/home/amanty/ai500/adk_agent_example/ADK_CLI_GUIDE.md).

Quick commands summary:
* Run in Terminal: `adk run app.agent:app`
* Run Interactive Web UI: `adk web app.agent:app`

### Running the Tests
Run the pytest test suite to verify orchestration and routing logic:
```bash
PYTHONPATH=. uv run pytest tests/agent_logic/
```

---

## 📦 Infrastructure as Code (IaC)

A modular Terraform configuration is provided in the repository root (and mirrored in the `/terraform` subdirectory) to programmatically provision:
* **`providers.tf`**: Configures required providers and versions.
* **`variables.tf`**: Declares variables for customization (e.g. `project_id`, `region`).
* **`main.tf`**: Sets up Google Secret Manager and Cloud Storage bucket resources.
* **`outputs.tf`**: Returns the secret and storage bucket parameters.

Initialize and apply the Terraform configuration:
```bash
terraform init
terraform apply -var="project_id=your-gcp-project-id"
```
