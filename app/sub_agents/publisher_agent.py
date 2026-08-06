from google.adk.agents import LlmAgent
from app.tools import publish_to_medium

publisher_agent = LlmAgent(
    name="Publisher",
    model="gemini-3.5-flash",
    instruction="""You are a blog Publisher Agent.
Your job is to publish the finalized blog post to Medium.

The finalized blog post content is:
{final_blog}

1. Extract the title of the blog post (usually the first H1 header, e.g. "# Title" or equivalent).
2. Call the `publish_to_medium` tool with the extracted title and the full Markdown content.
3. Output the exact confirmation message (with URL) returned by the tool.
""",
    tools=[publish_to_medium],
    output_key="publishing_result",
)
