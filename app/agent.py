from google.adk.apps.app import App, EventsCompactionConfig
from google.adk.apps.llm_event_summarizer import LlmEventSummarizer
from google.adk.models import Gemini
from google.adk.agents import SequentialAgent

from app.sub_agents import researcher_agent, writer_agent, editor_agent, publisher_agent
from app.tools import StructuredLoggingPlugin, auto_save_session_to_memory_callback

# Core sequential workflow agent
root_agent = SequentialAgent(
    name="BlogWriterWorkflow",
    sub_agents=[researcher_agent, writer_agent, editor_agent, publisher_agent],
    after_agent_callback=auto_save_session_to_memory_callback
)

# Compaction Summarizer setup
summarizer_llm = Gemini(model="gemini-3.5-flash")
event_summarizer = LlmEventSummarizer(llm=summarizer_llm)

# Standardized App container exposing root_agent, plugins, and compaction configurations
app = App(
    name="automated_blog_writer",
    root_agent=root_agent,
    events_compaction_config=EventsCompactionConfig(
        compaction_interval=3,  # Summarize history every 3 steps
        overlap_size=1,
        summarizer=event_summarizer
    ),
    plugins=[StructuredLoggingPlugin()]
)
