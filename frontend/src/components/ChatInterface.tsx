import React, { useCallback, useEffect, useRef, useState } from "react";
import {
  deleteConversation,
  getConversation,
  listConversations,
  sendMessage,
} from "../api";
import type { Conversation, Message } from "../types";
import MessageBubble from "./MessageBubble";
import Sidebar from "./Sidebar";

const SUGGESTIONS = [
  "Search the web for latest AI agent frameworks",
  "Research quantum computing and write a summary report",
  "What are the top React 19 features?",
];

export default function ChatInterface() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  const loadConversations = useCallback(async () => {
    try {
      const list = await listConversations();
      setConversations(list);
    } catch {
      /* backend may not be up yet */
    }
  }, []);

  useEffect(() => {
    loadConversations();
  }, [loadConversations]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const loadConversation = async (id: string) => {
    setActiveId(id);
    setError(null);
    try {
      const detail = await getConversation(id);
      setMessages(detail.messages);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load");
    }
  };

  const handleNew = () => {
    setActiveId(null);
    setMessages([]);
    setError(null);
  };

  const handleDelete = async (id: string) => {
    try {
      await deleteConversation(id);
      if (activeId === id) handleNew();
      await loadConversations();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Delete failed");
    }
  };

  const handleSend = async (text?: string) => {
    const msg = (text ?? input).trim();
    if (!msg || loading) return;

    setInput("");
    setError(null);
    setLoading(true);

    const tempUser: Message = {
      id: crypto.randomUUID(),
      role: "user",
      content: msg,
    };
    setMessages((prev) => [...prev, tempUser]);

    try {
      const res = await sendMessage(msg, activeId ?? undefined);

      if (!activeId) {
        setActiveId(res.conversation_id);
      }

      const assistant: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: res.reply,
        tool_calls: res.tool_calls,
      };
      setMessages((prev) => [...prev, assistant]);
      await loadConversations();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="app-layout">
      <Sidebar
        conversations={conversations}
        activeId={activeId}
        onSelect={loadConversation}
        onNew={handleNew}
        onDelete={handleDelete}
      />

      <main className="chat-main">
        <div className="chat-messages">
          {messages.length === 0 && !loading && (
            <div className="welcome">
              <h2>AI Research & Automation Assistant</h2>
              <p>
                Ask questions, search the web, and generate research reports.
              </p>
              <div className="suggestions">
                {SUGGESTIONS.map((s) => (
                  <button key={s} onClick={() => handleSend(s)}>
                    {s}
                  </button>
                ))}
              </div>
            </div>
          )}

          {messages.map((m) => (
            <MessageBubble key={m.id} message={m} />
          ))}

          {loading && (
            <div className="message-row assistant">
              <div className="avatar">AI</div>
              <div className="bubble loading-bubble">
                <span className="dot-pulse" />
                Researching…
              </div>
            </div>
          )}

          <div ref={bottomRef} />
        </div>

        {error && <div className="error-bar">{error}</div>}

        <div className="chat-input-area">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask anything — search, summarize, report, notify…"
            rows={1}
            disabled={loading}
          />
          <button
            className="btn-send"
            onClick={() => handleSend()}
            disabled={loading || !input.trim()}
          >
            Send
          </button>
        </div>
      </main>
    </div>
  );
}
