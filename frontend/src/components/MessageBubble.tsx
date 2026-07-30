import React from "react";
import ReactMarkdown from "react-markdown";
import type { Message, ToolCallInfo } from "../types";

interface Props {
  message: Message;
}

const TOOL_LABELS: Record<string, string> = {
  web_search: "Web Search",
  summarize_text: "Summarize",
  generate_research_report: "Research Report",
};

function ToolCallBadge({ tool }: { tool: ToolCallInfo }) {
  const [open, setOpen] = React.useState(false);
  const label = TOOL_LABELS[tool.name] || tool.name;

  return (
    <div className="tool-badge">
      <button className="tool-badge-btn" onClick={() => setOpen(!open)}>
        <span className="tool-icon">⚡</span>
        {label}
        <span className="tool-chevron">{open ? "▾" : "▸"}</span>
      </button>
      {open && (
        <div className="tool-detail">
          <pre>{JSON.stringify(tool.arguments, null, 2)}</pre>
          <details>
            <summary>Result</summary>
            <pre>{tool.result.slice(0, 600)}{tool.result.length > 600 ? "…" : ""}</pre>
          </details>
        </div>
      )}
    </div>
  );
}

export default function MessageBubble({ message }: Props) {
  const isUser = message.role === "user";

  return (
    <div className={`message-row ${isUser ? "user" : "assistant"}`}>
      <div className="avatar">{isUser ? "You" : "AI"}</div>
      <div className="bubble">
        {!isUser && message.tool_calls && message.tool_calls.length > 0 && (
          <div className="tool-calls">
            {message.tool_calls.map((tc, i) => (
              <ToolCallBadge key={i} tool={tc} />
            ))}
          </div>
        )}
        <div className="bubble-content">
          {isUser ? (
            <p>{message.content}</p>
          ) : (
            <ReactMarkdown>{message.content}</ReactMarkdown>
          )}
        </div>
      </div>
    </div>
  );
}
