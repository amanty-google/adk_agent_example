import asyncio
import logging
from dotenv import load_dotenv

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app.agent import root_agent

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def run_blog_writer():
    # Load env variables from .env
    load_dotenv()

    # Test inputs
    brief_content = (
        "Write a blog post about the benefits of AI agent pair programming. "
        "Highlight how tools like Antigravity help developers save time, "
        "reduce context-switching, and implement code safely."
    )
    # Reference URL
    ref_url = "https://www.python.org/about/"

    initial_state = {
        "brief": brief_content,
        "reference_url": ref_url
    }

    # Setup Session Service and Runner
    app_name = "blog_writer_app"
    user_id = "test_user_1"
    session_id = "test_session_1"

    session_service = InMemorySessionService()
    await session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id,
        state=initial_state
    )

    logger.info("Initialized session with state.")

    # Initialize Runner
    runner = Runner(
        agent=root_agent,
        app_name=app_name,
        session_service=session_service
    )

    logger.info("Starting agent workflow execution...")

    # Triggering message
    new_msg = types.Content(
        role='user',
        parts=[types.Part(text="Start the blog writing and publishing workflow.")]
    )

    events = runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=new_msg
    )

    async for event in events:
        # Stream raw events
        event_json = event.model_dump_json(indent=2, exclude_none=True)
        print(f"\n--- Event [{event.author}] ---\n{event_json}")

    # Inspect final session state
    final_session = await session_service.get_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id
    )

    print("\n================ FINAL RESULTS ================")
    print("Researcher Notes:\n", final_session.state.get("research_notes"))
    print("\n-----------------------------------------------\n")
    print("Initial Blog Draft:\n", final_session.state.get("blog_draft"))
    print("\n-----------------------------------------------\n")
    print("Final Blog (Edited):\n", final_session.state.get("final_blog"))
    print("\n-----------------------------------------------\n")
    print("Publishing Result:\n", final_session.state.get("publishing_result"))
    print("===============================================")

if __name__ == "__main__":
    asyncio.run(run_blog_writer())
