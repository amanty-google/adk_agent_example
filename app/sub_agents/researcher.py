from google.adk.agents import LlmAgent
from app.tools import fetch_web_page_content

researcher_agent = LlmAgent(
    name="Researcher",
    model="gemini-3.5-flash",
    instruction="""You are a professional Researcher Agent.
Your job is to read the user's brief/technical document:
{brief}

If a reference URL is provided:
{reference_url}
Use the `fetch_web_page_content` tool to fetch its content.

Analyze the brief and the fetched web page content (if any), extract all relevant facts, key themes, and main talking points.
Output detailed research notes summarizing these points.
""",
    tools=[fetch_web_page_content],
    output_key="research_notes",
)
