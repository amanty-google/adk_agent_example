# SPEC.md - Automated Blog Writer Agent

## 1. Technical Environment
The project requires the following environment variables. Create a `.env` file in the project root:

```bash
# LLM Provider Configuration
GEMINI_API_KEY="AIzaSy..." # Use Google AI Studio / Gemini API
# OR Vertex AI Configuration:
# GOOGLE_CLOUD_PROJECT="your-project-id"
# GOOGLE_CLOUD_LOCATION="us-central1"

# Medium Integration
MEDIUM_INTEGRATION_TOKEN="your-medium-integration-token"
```

## 2. System Architecture
We will use the **Google Agent Development Kit (ADK)** to build a multi-agent system orchestrating the workflow.

```mermaid
graph TD
    Input[Input: Brief & Reference URL] --> Researcher[Researcher Agent]
    Researcher -->|Extracts Facts| Writer[Writer Agent]
    Writer -->|Drafts Blog| Editor[Editor Agent]
    Editor -->|Refines Markdown| Publisher[Publisher Tool]
    Publisher -->|Medium API| Medium[Medium Draft]
```

### Core Components
1. **Application Entrypoint (`app/agent.py`)**: Runs a `SequentialAgent` combining the agents.
2. **Researcher Agent (`app/sub_agents/researcher.py`)**:
   - Model: `gemini-3-flash-preview`
   - Tools: `fetch_web_page_tool`
   - Role: Scrapes the reference URL, reads the brief, and extracts key facts/context.
3. **Writer Agent (`app/sub_agents/writer.py`)**:
   - Model: `gemini-3-pro-preview`
   - Role: Creates a structured outline, then drafts the blog post in Markdown.
4. **Editor Agent (`app/sub_agents/editor.py`)**:
   - Model: `gemini-3-pro-preview`
   - Role: Reviews the draft for tone, flow, accuracy against the research, and SEO.
5. **Medium Publisher Tool (`app/tools/medium_publisher.py`)**:
   - Publishes the final markdown draft to Medium using HTTP REST API.

## 3. Data & Security
- **Authentication:** Medium token is read from environment variables and never logged or committed.
- **Data Protection:** No custom training of models. User briefs and reference URLs are processed transiently.

## 4. Directory Structure
```
adk_agent_example/
├── app/
│   ├── __init__.py          # Exports root_agent
│   ├── agent.py             # Main SequentialAgent orchestration
│   ├── sub_agents/
│   │   ├── __init__.py
│   │   ├── researcher.py    # Researcher Agent
│   │   ├── writer.py        # Writer Agent
│   │   └── editor.py        # Editor Agent
│   └── tools/
│       ├── __init__.py
│       ├── web_reader.py    # URL content scraping tool
│       └── publisher.py     # Medium publishing tool
├── .env                     # Tokens and configurations
├── pyproject.toml           # uv project definition
└── README.md
```

## 5. Technical Gaps & Next Steps
1. Get approval for `SCOPE.md` and `SPEC.md`.
2. Generate the files in the workspace.
3. Scaffold the ADK project using `uv` and define dependencies (`google-adk`, `requests`, `beautifulsoup4` for scraping).
4. Implement the web reader and Medium publisher tools.
5. Implement Researcher, Writer, and Editor sub-agents.
6. Connect them into a `SequentialAgent` in `app/agent.py`.
7. Test the full workflow locally.
