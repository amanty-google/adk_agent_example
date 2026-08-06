from google.adk.agents import SequentialAgent
from app.sub_agents import researcher_agent, writer_agent, editor_agent, publisher_agent

root_agent = SequentialAgent(
    name="BlogWriterWorkflow",
    sub_agents=[researcher_agent, writer_agent, editor_agent, publisher_agent]
)
