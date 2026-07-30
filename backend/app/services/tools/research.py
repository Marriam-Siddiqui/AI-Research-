import json

from tavily import TavilyClient

import config


async def web_search(query: str, max_results: int = 5) -> str:
    """Search the web for current information on a topic."""
    if not config.TAVILY_API_KEY:
        return json.dumps({"error": "TAVILY_API_KEY is not configured"})

    try:
        client = TavilyClient(api_key=config.TAVILY_API_KEY)
        response = client.search(query=query, max_results=max_results, include_answer=True)

        results = []
        for item in response.get("results", []):
            results.append(
                {
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "content": item.get("content", "")[:500],
                }
            )

        answer = response.get("answer", "")
        return json.dumps({"query": query, "answer": answer, "results": results})
    except Exception as exc:
        return json.dumps({"error": f"Search failed: {exc}"})


async def summarize_text(text: str, focus: str = "") -> str:
    """Summarize a block of text, optionally focusing on a specific aspect."""
    words = text.split()
    if len(words) <= 80:
        return json.dumps({"summary": text, "word_count": len(words)})

    trimmed = " ".join(words[:400])
    return json.dumps(
        {
            "summary": trimmed,
            "word_count": len(words),
            "focus": focus or "general",
            "note": "Text trimmed for context; agent will produce final summary.",
        }
    )


async def generate_research_report(topic: str, findings: str) -> str:
    """Structure research findings into a formatted report outline."""
    return json.dumps(
        {
            "topic": topic,
            "report_template": {
                "executive_summary": "Brief overview of key findings",
                "key_findings": findings,
                "sources": "List URLs from search results",
                "follow_up_questions": [
                    f"What are the latest developments in {topic}?",
                    f"Who are the main players in {topic}?",
                ],
            },
            "instruction": "Use this template to format your final research report.",
        }
    )
