import json
from typing import Any

from app.services.tools.notifications import generate_email, send_slack_message
from app.services.tools.research import (
    generate_research_report,
    summarize_text,
    web_search,
)

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Search the web for current information, news, facts, or research on any topic.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "The search query"},
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum number of results (default 5)",
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "summarize_text",
            "description": "Summarize a block of text, optionally focusing on a specific aspect.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Text to summarize"},
                    "focus": {
                        "type": "string",
                        "description": "Optional focus area for the summary",
                    },
                },
                "required": ["text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "generate_research_report",
            "description": "Structure research findings into a formatted report with follow-up questions.",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {"type": "string", "description": "Research topic"},
                    "findings": {
                        "type": "string",
                        "description": "Key findings gathered from research",
                    },
                },
                "required": ["topic", "findings"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "send_slack_message",
            "description": "Send a short update or summary to a Slack channel.",
            "parameters": {
                "type": "object",
                "properties": {
                    "message": {"type": "string", "description": "The message to send"},
                    "channel": {"type": "string", "description": "Optional Slack channel"},
                    "title": {"type": "string", "description": "Optional title prefix"},
                },
                "required": ["message"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "generate_email",
            "description": "Create a polished email draft from a subject and message body.",
            "parameters": {
                "type": "object",
                "properties": {
                    "subject": {"type": "string", "description": "Email subject"},
                    "body": {"type": "string", "description": "Email body"},
                    "recipient": {"type": "string", "description": "Optional recipient"},
                },
                "required": ["subject", "body"],
            },
        },
    },
]

TOOL_HANDLERS = {
    "web_search": web_search,
    "summarize_text": summarize_text,
    "generate_research_report": generate_research_report,
    "send_slack_message": send_slack_message,
    "generate_email": generate_email,
}


async def execute_tool(name: str, arguments: dict[str, Any]) -> str:
    handler = TOOL_HANDLERS.get(name)
    if not handler:
        return json.dumps({"error": f"Unknown tool: {name}"})
    try:
        return await handler(**arguments)
    except TypeError as exc:
        return json.dumps({"error": f"Invalid arguments for {name}: {exc}"})
    except Exception as exc:
        return json.dumps({"error": f"Tool {name} failed: {exc}"})
