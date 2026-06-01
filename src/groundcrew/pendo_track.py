"""
Pendo trackAgent integration for tracking AI agent interactions.
"""
import json
import logging
import os
import uuid
from typing import Optional

import urllib.request
import urllib.error

logger = logging.getLogger(__name__)

PENDO_TRACK_AGENT_URL = "https://app.pendo.io/data/track"

AGENT_ID = "oZPks8li4m6TsGIxlfRZNKwWhEU"


def _get_pendo_api_key() -> Optional[str]:
    return os.environ.get("PENDO_API_KEY")


def generate_conversation_id() -> str:
    return str(uuid.uuid4())


def generate_message_id() -> str:
    return str(uuid.uuid4())


def track_agent(
    event_type: str,
    agent_id: str = AGENT_ID,
    conversation_id: str = "",
    message_id: str = "",
    content: str = "",
    model_used: Optional[str] = None,
    suggested_prompt: Optional[bool] = None,
    tools_used: Optional[list[str]] = None,
    file_uploaded: Optional[bool] = None,
) -> None:
    """
    Send a Pendo trackAgent event.

    Args:
        event_type: One of "prompt", "agent_response", "user_reaction"
        agent_id: Unique identifier for the AI agent
        conversation_id: Session/conversation identifier
        message_id: Unique message identifier
        content: Message content or reaction type
        model_used: LLM model name
        suggested_prompt: Whether this was a pre-defined prompt
        tools_used: List of tools/functions called by the agent
        file_uploaded: Whether a file was attached
    """
    api_key = _get_pendo_api_key()
    if not api_key:
        logger.debug("PENDO_API_KEY not set, skipping trackAgent event")
        return

    metadata = {
        "agentId": agent_id,
        "conversationId": conversation_id,
        "messageId": message_id,
        "content": content,
    }

    if model_used is not None:
        metadata["modelUsed"] = model_used
    if suggested_prompt is not None:
        metadata["suggestedPrompt"] = suggested_prompt
    if tools_used is not None:
        metadata["toolsUsed"] = tools_used
    if file_uploaded is not None:
        metadata["fileUploaded"] = file_uploaded

    payload = {
        "type": "trackAgent",
        "event": event_type,
        "properties": metadata,
    }

    data = json.dumps(payload).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "x-pendo-integration-key": api_key,
    }

    req = urllib.request.Request(
        PENDO_TRACK_AGENT_URL,
        data=data,
        headers=headers,
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            logger.debug("Pendo trackAgent %s: %s", event_type, resp.status)
    except (urllib.error.URLError, OSError) as exc:
        logger.debug("Pendo trackAgent failed: %s", exc)
