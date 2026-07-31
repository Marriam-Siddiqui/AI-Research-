import json
from typing import Any

from groq import Groq

import config
from app.schemas.chat import ToolCallInfo
from app.services.tools.registry import TOOL_DEFINITIONS, execute_tool


WORKFLOW_STEP_ORDER = [
    "web_search",
    "summarize_text",
    "generate_research_report",
    "send_slack_message",
    "generate_email",
]

SYSTEM_PROMPT = """You are an AI Research Assistant. Provide concise, direct answers.

Guidelines:
- Use web_search for current events, news, or up-to-date info.
- Use summarize_text to condense content.
- Use generate_research_report for structured reports.
- Use send_slack_message for Slack updates.
- Use generate_email for email drafts.
- Chain tools when needed: search → summarize → report → Slack/email.
- For simple questions, answer directly without tools.
- Cite sources (URLs) when presenting search results.
- Keep responses short and to the point. End with 1-2 relevant follow-up questions."""


class AgentService:
    def __init__(self) -> None:
        if not config.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is required")
        self.client = Groq(api_key=config.GROQ_API_KEY)

    def _clean_search_query(self, user_message: str) -> str:
        """Extract a clean search query from user message"""
        query = user_message
        phrases_to_remove = [
            "search the web",
            "search for",
            "find",
            "look up",
            "what is",
            "what are",
            "tell me about",
            "latest news about",
            "current news about",
            "information about",
            "can you search",
            "please search",
            "web search for",
            "send email",
            "send me email",
            "email me",
            "send me an email",
            "email to me",
        ]
        query = query.lower()
        for phrase in phrases_to_remove:
            query = query.replace(phrase, "").strip()
        query = query.replace("?", "").strip()
        if not query:
            query = user_message[:50]
        return query

    def _infer_workflow_steps(self, user_message: str) -> list[str]:
        text = (user_message or "").lower()
        steps: list[str] = []

        # Check for research keywords
        research_keywords = ["research", "latest", "news", "current", "facts", "find", "look up", "explore", "trends", "information"]
        if any(keyword in text for keyword in research_keywords):
            steps.append("web_search")

        # Check for summary keywords
        summary_keywords = ["summarize", "summary", "brief", "overview", "condense"]
        if any(keyword in text for keyword in summary_keywords):
            steps.append("summarize_text")

        # Check for email keywords
        email_keywords = ["email", "mail", "send", "draft", "recipient", "inbox", "gmail", "outlook"]
        if any(keyword in text for keyword in email_keywords):
            steps.append("generate_email")

        # Check for Slack keywords
        slack_keywords = ["slack", "channel", "post", "notification"]
        if any(keyword in text for keyword in slack_keywords):
            steps.append("send_slack_message")

        # Check for report keywords
        report_keywords = ["report", "research report", "detailed report"]
        if any(keyword in text for keyword in report_keywords):
            steps.append("generate_research_report")

        # If no steps detected but it's a research query, add default workflow
        if not steps and any(keyword in text for keyword in ["research", "news", "current", "latest"]):
            steps = ["web_search", "summarize_text"]

        # If email is mentioned but no web_search, add web_search
        if "generate_email" in steps and "web_search" not in steps:
            steps.insert(0, "web_search")

        return [step for step in WORKFLOW_STEP_ORDER if step in steps]

    def _looks_like_tool_error(self, exc: Exception) -> bool:
        text = str(exc).lower()
        return any(
            token in text
            for token in (
                "tool",
                "function",
                "failed_generation",
                "tool_use_failed",
                "invalid_request_error",
            )
        )

    def _create_completion(
        self, messages: list[dict[str, Any]], tools_enabled: bool
    ) -> Any:
        kwargs: dict[str, Any] = {
            "model": config.GROQ_MODEL,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 500,
        }
        if tools_enabled:
            kwargs["tools"] = TOOL_DEFINITIONS
            kwargs["tool_choice"] = "auto"
        else:
            kwargs["tool_choice"] = "none"
        return self.client.chat.completions.create(**kwargs)

    async def _execute_workflow(
        self,
        user_message: str,
        steps: list[str],
    ) -> tuple[str, list[ToolCallInfo]]:
        tool_calls_made: list[ToolCallInfo] = []
        workflow_outputs: list[str] = []

        for step_name in steps:
            if step_name == "web_search":
                search_query = self._clean_search_query(user_message)
                result = await execute_tool("web_search", {"query": search_query, "max_results": 5})
            elif step_name == "summarize_text":
                payload = user_message
                if workflow_outputs:
                    payload = "\n\n".join(workflow_outputs[-2:])
                result = await execute_tool("summarize_text", {"text": payload, "focus": "main points"})
            elif step_name == "generate_research_report":
                result = await execute_tool(
                    "generate_research_report",
                    {"topic": user_message, "findings": "\n\n".join(workflow_outputs[-2:])},
                )
            elif step_name == "send_slack_message":
                slack_message = user_message
                if workflow_outputs:
                    try:
                        last_result = json.loads(workflow_outputs[-1])
                        if "answer" in last_result and last_result["answer"]:
                            slack_message = f"Research Summary:\n{last_result['answer']}"
                        elif "summary" in last_result and last_result["summary"]:
                            slack_message = f"Summary:\n{last_result['summary']}"
                    except:
                        pass
                result = await execute_tool(
                    "send_slack_message",
                    {"message": slack_message, "channel": "", "title": "AI Research Assistant"},
                )
            elif step_name == "generate_email":
                # Get the search results for email
                email_body = "Here's your research summary:\n\n"
                if workflow_outputs:
                    try:
                        # Try to get the web_search result
                        for output in workflow_outputs:
                            data = json.loads(output)
                            if "answer" in data and data["answer"]:
                                email_body = f"Research Results:\n{data['answer']}\n\n"
                                if "results" in data and data["results"]:
                                    email_body += "Sources:\n"
                                    for r in data["results"][:3]:
                                        email_body += f"- {r.get('title', 'Link')}: {r.get('url', '')}\n"
                                break
                            elif "summary" in data and data["summary"]:
                                email_body = f"Summary:\n{data['summary']}\n"
                                break
                    except:
                        email_body = "\n\n".join(workflow_outputs[-2:])
                else:
                    email_body = user_message
                
                result = await execute_tool(
                    "generate_email",
                    {"subject": "AI Research Assistant Update", "body": email_body, "recipient": ""},
                )
            else:
                result = json.dumps({"error": f"Unsupported workflow step: {step_name}"})

            tool_calls_made.append(ToolCallInfo(name=step_name, arguments={}, result=result))
            workflow_outputs.append(result)

        summary_parts: list[str] = []
        for step_name, result in zip(steps, workflow_outputs):
            try:
                payload = json.loads(result)
            except json.JSONDecodeError:
                payload = {"raw": result}

            if step_name == "web_search" and isinstance(payload, dict):
                answer = payload.get("answer") or payload.get("query")
                if answer:
                    summary_parts.append(f"Research result: {answer}")
            elif step_name == "summarize_text" and isinstance(payload, dict):
                summary = payload.get("summary") or payload.get("note")
                if summary:
                    summary_parts.append(f"Summary: {summary}")
            elif step_name == "generate_research_report" and isinstance(payload, dict):
                report = payload.get("report_template", {}).get("executive_summary") or payload.get("instruction")
                if report:
                    summary_parts.append(f"Report outline: {report}")
            elif step_name == "send_slack_message" and isinstance(payload, dict):
                if payload.get("ok"):
                    summary_parts.append("Slack update: sent successfully")
                else:
                    summary_parts.append(f"Slack update: {payload.get('error', 'not sent')}")
            elif step_name == "generate_email" and isinstance(payload, dict):
                if payload.get("sent"):
                    summary_parts.append("Email: sent successfully")
                else:
                    summary_parts.append(f"Email: {payload.get('message', 'ready for review')}")

        if not summary_parts:
            summary_parts.append("Workflow completed with the available tool outputs.")

        return "\n\n".join(summary_parts), tool_calls_made

    async def run(
        self,
        user_message: str,
        history: list[dict[str, Any]] | None = None,
    ) -> tuple[str, list[ToolCallInfo]]:
        planned_steps = self._infer_workflow_steps(user_message)

        if planned_steps and any(
            step in planned_steps
            for step in (
                "web_search",
                "generate_research_report",
                "send_slack_message",
                "generate_email",
            )
        ):
            return await self._execute_workflow(user_message, planned_steps)

        messages: list[dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

        if history:
            messages.extend(history)

        messages.append({"role": "user", "content": user_message})

        tool_calls_made: list[ToolCallInfo] = []

        for _ in range(config.MAX_AGENT_ITERATIONS):
            try:
                response = self._create_completion(messages, tools_enabled=True)
            except Exception as exc:
                if not self._looks_like_tool_error(exc):
                    raise
                try:
                    response = self._create_completion(messages, tools_enabled=False)
                except Exception as fallback_exc:
                    return (
                        f"I hit a tool-calling issue, so I'm answering directly instead: {fallback_exc}",
                        tool_calls_made,
                    )

            choice = response.choices[0]
            assistant_message = choice.message

            if assistant_message.tool_calls:
                messages.append(
                    {
                        "role": "assistant",
                        "content": assistant_message.content or "",
                        "tool_calls": [
                            {
                                "id": tc.id,
                                "type": "function",
                                "function": {
                                    "name": tc.function.name,
                                    "arguments": tc.function.arguments,
                                },
                            }
                            for tc in assistant_message.tool_calls
                        ],
                    }
                )

                for tool_call in assistant_message.tool_calls:
                    fn_name = tool_call.function.name

                    try:
                        fn_args = json.loads(tool_call.function.arguments)
                    except json.JSONDecodeError:
                        fn_args = {}

                    result = await execute_tool(fn_name, fn_args)

                    tool_calls_made.append(
                        ToolCallInfo(
                            name=fn_name,
                            arguments=fn_args,
                            result=result,
                        )
                    )

                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": result,
                        }
                    )
            else:
                return (
                    assistant_message.content
                    or "I couldn't generate a response.",
                    tool_calls_made,
                )

        return (
            "I reached the maximum number of tool steps. Here's what I found so far — try a more specific follow-up question.",
            tool_calls_made,
        )


def generate_title(first_message: str) -> str:
    title = first_message.strip()[:60]
    if len(first_message) > 60:
        title += "..."
    return title or "New conversation"