import type { Conversation } from "../types";

interface Props {
  conversations: Conversation[];
  activeId: string | null;
  onSelect: (id: string) => void;
  onNew: () => void;
  onDelete: (id: string) => void;
}

export default function Sidebar({
  conversations,
  activeId,
  onSelect,
  onNew,
  onDelete,
}: Props) {
  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <h1>Research AI</h1>
        <button className="btn-new" onClick={onNew}>
          + New Chat
        </button>
      </div>

      <div className="conversation-list">
        {conversations.length === 0 && (
          <p className="empty-hint">No conversations yet</p>
        )}
        {conversations.map((conv) => (
          <div
            key={conv.id}
            className={`conv-item ${conv.id === activeId ? "active" : ""}`}
          >
            <button className="conv-title" onClick={() => onSelect(conv.id)}>
              {conv.title}
            </button>
            <button
              className="conv-delete"
              onClick={(e) => {
                e.stopPropagation();
                onDelete(conv.id);
              }}
              title="Delete"
            >
              ×
            </button>
          </div>
        ))}
      </div>
    </aside>
  );
}
