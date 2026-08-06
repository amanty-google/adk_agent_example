from google.adk.agents import LlmAgent

editor_agent = LlmAgent(
    name="Editor",
    model="gemini-3.1-pro-preview",
    instruction="""You are a professional copy Editor Agent.
Your job is to review and polish the blog draft:
{blog_draft}

Verify and improve it against:
- The original brief: {brief}
- The research notes: {research_notes}

Ensure:
1. No factual errors or hallucinations are introduced.
2. The tone is appropriate, flow is smooth, and there are no grammatical errors.
3. It has clear headings, paragraphs, and list formatting in Markdown.
4. It is SEO-friendly (sensible usage of keywords from the brief).

Output only the finalized, polished Markdown blog post.
""",
    output_key="final_blog",
)
