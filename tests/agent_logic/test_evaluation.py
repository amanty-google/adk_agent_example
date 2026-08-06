import os
import json
import pytest
from unittest.mock import patch
from dotenv import load_dotenv

# Load env variables (.env) containing the GEMINI_API_KEY
load_dotenv()

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from app.agent import app

# Load golden dataset
GOLDEN_DATASET_PATH = os.path.join(os.path.dirname(__file__), "..", "golden_dataset.json")

def load_golden_dataset():
    with open(GOLDEN_DATASET_PATH, "r") as f:
        return json.load(f)

@pytest.mark.asyncio
@patch("app.sub_agents.publisher_agent.publish_to_medium")
async def test_agent_regression_against_golden_dataset(mock_publish):
    # Mock publish tool to return a successful mock output response
    from app.tools.publisher import PublishOutput
    mock_publish.return_value = PublishOutput(
        status="success",
        post_url="https://medium.com/@test/mock-post",
        title="Mock Title",
        message="Success! Draft published."
    )

    dataset = load_golden_dataset()
    assert len(dataset) > 0

    # Initialize a clean session service for testing
    session_service = InMemorySessionService()

    # We evaluate the first sample in the golden dataset
    sample = dataset[0]
    brief = sample["brief"]
    ref_url = sample["reference_url"]
    expected_keywords = sample["expected_keywords"]
    expected_sections = sample["expected_sections"]

    app_name = app.name
    user_id = "eval_user"
    session_id = "eval_session_1"

    initial_state = {
        "brief": brief,
        "reference_url": ref_url
    }

    await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id,
        state=initial_state
    )

    # Disable require_confirmation during unit testing to prevent UI pause/hang
    publisher_agent = app.root_agent.sub_agents[3]
    publish_tool = publisher_agent.tools[0]
    original_confirm = publish_tool._require_confirmation
    publish_tool._require_confirmation = False

    try:
        runner = Runner(
            app=app,
            session_service=session_service
        )
        print("\n=== DEBUG INFO ===")
        print("session_service.sessions:", session_service.sessions)
        print("runner.app_name:", runner.app_name)
        print("===================\n")

        # Triggering message
        new_msg = types.Content(
            role='user',
            parts=[types.Part(text="Start the blog writing workflow.")]
        )

        # Run the runner and wait for completion
        events = []
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=new_msg
        ):
            events.append(event)

        # Retrieve final session state to verify outputs
        session = await session_service.get_session(
            app_name=app_name, user_id=user_id, session_id=session_id
        )
        final_state = session.state

        # 1. Verify Researcher output (research_notes)
        research_notes = final_state.get("research_notes", "")
        assert research_notes, "Researcher did not produce research notes."
        
        # Check that expected keywords exist in research notes (case-insensitive)
        for keyword in expected_keywords:
            assert keyword.lower() in research_notes.lower(), f"Expected keyword '{keyword}' missing from research notes."

        # 2. Verify Final Blog output (final_blog)
        final_blog = final_state.get("final_blog", "")
        assert final_blog, "Editor did not produce final polished blog."

        # Check that expected headings/sections are present in the markdown
        for section in expected_sections:
            assert section.lower() in final_blog.lower(), f"Expected section '{section}' missing from final blog."
            
    finally:
        # Restore confirmation configuration
        publish_tool._require_confirmation = original_confirm
