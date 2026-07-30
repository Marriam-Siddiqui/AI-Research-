export interface ToolCallInfo {
  name: string;
  arguments: Record<string, unknown>;
  result: string;
}

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  tool_calls?: ToolCallInfo[] | null;
  created_at?: string;
}

export interface Conversation {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  message_count: number;
}

export interface ChatResponse {
  conversation_id: string;
  reply: string;
  tool_calls: ToolCallInfo[];
  title?: string;
}
