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
    before_model_callback=input_safety_guardrail,
)
