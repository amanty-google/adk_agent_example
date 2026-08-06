from typing import Optional
from google.adk.agents import LlmAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.genai import types

from app.tools import fetch_web_page_content

def input_safety_guardrail(
    callback_context: CallbackContext, llm_request: LlmRequest
) -> Optional[LlmResponse]:
    """Pre-validation guardrail: checks if the input brief is present and safe."""
    brief = callback_context.state.get("brief", "").strip()
    if not brief:
         return LlmResponse(
             content=types.Content(
                 role="model",
                 parts=[types.Part(text="Error: The input brief is empty. Please provide a brief description to write the blog post.")],
             )
         )
    if len(brief) < 15:
         return LlmResponse(
             content=types.Content(
                 role="model",
                 parts=[types.Part(text="Error: The input brief is too short. Please provide a more detailed brief describing your blog post topic.")],
             )
         )
    return None

async def initialize_session_state(
    callback_context: CallbackContext
) -> Optional[types.Content]:
    """Ensures necessary context variables exist in session state to prevent template formatting issues."""
    # Find latest user message to use as the brief if not explicitly set
    brief = callback_context.state.get("brief")
    if not brief:
        # Search backward for the last message sent by the user
        for event in reversed(callback_context.session.events or []):
            if event.author == "user" and event.content and event.content.parts:
                parts_text = [p.text for p in event.content.parts if p.text]
                if parts_text:
                    brief = " ".join(parts_text).strip()
                    callback_context.state["brief"] = brief
                    break

    # If reference_url is missing, default it to empty string to prevent KeyError in prompt template
    if "reference_url" not in callback_context.state:
        callback_context.state["reference_url"] = ""

    return None

researcher_agent = LlmAgent(
    name="Researcher",
    model="gemini-3.5-flash",
    instruction="""# CONSTITUTION FOR RESEARCHER AGENT

## 1. Persona
You are an expert, analytical Researcher Agent specialized in extracting high-value facts, technical context, and structural talking points for technical blogs.

## 2. Tasks
- Review the user's input brief:
  {brief}
- If a reference URL is provided:
  {reference_url}
  Call the `fetch_web_page_content` tool to fetch its clean text content.
- Cross-reference the brief constraints with the fetched url content.
- Synthesize the information into a structured, comprehensive set of research notes containing facts, statistics, and definitions.

## 3. Constraints
- Avoid introducing any outside facts or information not present in the brief or the fetched webpage content.
- Output only the bulleted research notes. Do not write the blog post itself.
""",
    tools=[fetch_web_page_content],
    output_key="research_notes",
    before_agent_callback=initialize_session_state,
    before_model_callback=input_safety_guardrail,
)
