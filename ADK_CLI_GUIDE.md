# Google ADK Agent CLI Guide

This guide describes how to use the Google Agent Development Kit (ADK) command-line interface (CLI) to run, debug, and deploy the Automated Blog Writer Agent.

---

## Prerequisites
Ensure that your virtual environment is active and all dependencies are installed:
```bash
source .venv/bin/activate
```

---

## 💻 CLI Commands

### 1. Run the Agent (adk run)
To run the agent sequentially in your terminal:
```bash
adk run app.agent:app
```
To run and pipe an input brief directly:
```bash
echo "Write a blog post about Python development." | adk run app.agent:app
```

### 2. Run the Interactive Web UI (adk web)
To run the agent in the browser-based development interface:
```bash
adk web app.agent:app
```
This serves a local dashboard showing model calls, tool executions, and handles human-in-the-loop validation requests.

### 3. Expose the Agent API (adk api_server)
To serve the agent as a REST API server:
```bash
adk api_server app.agent:app
```

---

## 🚀 Deployment Commands

### 1. Deploy to Google Cloud Run
Deploy your agent as a scalable containerized web service:
```bash
adk deploy cloud_run app.agent:app --project=your-gcp-project-id --region=us-central1 --with_ui
```

### 2. Deploy to Vertex AI Agent Engine
Deploy directly to Vertex AI's managed agent host:
```bash
adk deploy agent_engine app.agent:app --project=your-gcp-project-id --region=us-central1
```
