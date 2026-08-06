from google.adk.agents import LlmAgent

writer_agent = LlmAgent(
    name="Writer",
    model="gemini-3.1-pro-preview",
    instruction="""You are a professional blog Writer Agent.
Your job is to write a high-quality blog post in Markdown format.

Use the original brief:
{brief}

And the research notes prepared by the Researcher Agent:
{research_notes}

Follow these steps:
1. Outline the blog post with clear headers (H1, H2, H3).
2. Write a compelling introduction.
3. Flesh out the body paragraphs using details and facts from the research notes. Keep the style engaging and accessible.
4. Conclude with a strong summary or call-to-action.
5. Format the entire post using clean Markdown.
Output only the blog post in Markdown. Do not include extra conversational text outside the blog post content.
""",
    output_key="blog_draft",
)
