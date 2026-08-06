import pytest
from app.agent import root_agent, app

def test_workflow_orchestration():
    """Verify that the sequential agent contains the correct sub-agents in order."""
    assert root_agent.name == "BlogWriterWorkflow"
    assert len(root_agent.sub_agents) == 4
    
    sub_agent_names = [sa.name for sa in root_agent.sub_agents]
    assert sub_agent_names == ["Researcher", "Writer", "Editor", "Publisher"]

def test_app_configuration():
    """Verify the App container is configured with correct name, compaction and plugins."""
    assert app.name == "automated_blog_writer"
    assert app.events_compaction_config is not None
    assert app.events_compaction_config.compaction_interval == 3
    assert len(app.plugins) == 1
    assert app.plugins[0].name == "structured_logging"

def test_sub_agent_routing():
    """Verify that the agents route tasks to correct models strategically."""
    researcher = root_agent.sub_agents[0]
    writer = root_agent.sub_agents[1]
    editor = root_agent.sub_agents[2]
    publisher = root_agent.sub_agents[3]
    
    # Fast tasks mapped to Flash
    assert researcher.model == "gemini-3.5-flash"
    assert publisher.model == "gemini-3.5-flash"
    # Creative writing/planning mapped to Pro
    assert writer.model == "gemini-3.1-pro-preview"
    assert editor.model == "gemini-3.1-pro-preview"

def test_agent_callbacks():
    """Verify that root agent has after_agent_callback registered for memory saving."""
    from app.tools import auto_save_session_to_memory_callback
    assert root_agent.after_agent_callback == auto_save_session_to_memory_callback
