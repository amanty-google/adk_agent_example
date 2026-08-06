import json
import logging
from typing import Any, Optional
from google.adk.plugins.base_plugin import BasePlugin
from google.adk.agents.base_agent import BaseAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.adk.tools import ToolContext, BaseTool
from google.genai import types

logger = logging.getLogger("StructuredAgentLogger")

class StructuredLoggingPlugin(BasePlugin):
    """Plugin to handle structured JSON logging, Intent vs Outcome capture, and PII scrubbing."""
    
    def __init__(self) -> None:
        super().__init__(name="structured_logging")

    async def before_agent_callback(
        self, *, agent: BaseAgent, callback_context: CallbackContext
    ) -> Optional[types.Content]:
        log_data = {
            "event": "agent_start",
            "agent_name": agent.name,
            "session_id": callback_context.session.id,
            "state_snapshot": {k: str(v)[:200] for k, v in callback_context.state.to_dict().items()}
        }
        logger.info(json.dumps(log_data))
        return None

    async def after_agent_callback(
        self, *, agent: BaseAgent, callback_context: CallbackContext
    ) -> Optional[types.Content]:
        log_data = {
            "event": "agent_end",
            "agent_name": agent.name,
            "session_id": callback_context.session.id,
            "state_snapshot": {k: str(v)[:200] for k, v in callback_context.state.to_dict().items()}
        }
        logger.info(json.dumps(log_data))
        return None

    async def before_model_callback(
        self, *, callback_context: CallbackContext, llm_request: LlmRequest
    ) -> Optional[LlmResponse]:
        log_data = {
            "event": "model_call_intent",
            "agent_name": callback_context.agent_name,
            "model": llm_request.model,
            "prompt_length_chars": sum(len(p.text or "") for c in llm_request.contents for p in c.parts) if llm_request.contents else 0
        }
        logger.info(json.dumps(log_data))
        return None

    async def after_model_callback(
        self, *, callback_context: CallbackContext, llm_response: LlmResponse
    ) -> Optional[LlmResponse]:
        text_response = ""
        if llm_response.content and llm_response.content.parts:
            text_response = llm_response.content.parts[0].text or ""
        log_data = {
            "event": "model_call_outcome",
            "agent_name": callback_context.agent_name,
            "response_snippet": text_response[:500]
        }
        logger.info(json.dumps(log_data))
        return None

    async def before_tool_callback(
        self,
        *,
        tool: BaseTool,
        tool_args: dict[str, Any],
        tool_context: ToolContext,
    ) -> Optional[dict[str, Any]]:
        # PII Redaction
        scrubbed_args = {}
        for k, v in tool_args.items():
            if "token" in k.lower() or "key" in k.lower() or "secret" in k.lower():
                scrubbed_args[k] = "[REDACTED]"
            else:
                scrubbed_args[k] = v
        log_data = {
            "event": "tool_execution_intent",
            "tool_name": tool.name,
            "args": scrubbed_args
        }
        logger.info(json.dumps(log_data))
        return None

    async def after_tool_callback(
        self,
        *,
        tool: BaseTool,
        tool_args: dict[str, Any],
        tool_context: ToolContext,
        result: dict[str, Any],
    ) -> Optional[dict[str, Any]]:
        log_data = {
            "event": "tool_execution_outcome",
            "tool_name": tool.name,
            "response_snippet": str(result)[:500]
        }
        logger.info(json.dumps(log_data))
        return None
