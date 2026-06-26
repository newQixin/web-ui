// Agent message and execution types
export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}

export interface AgentStatus {
  running: boolean
  paused: boolean
  stopped: boolean
  task_id: string | null
  chat_history: ChatMessage[]
}

// WebSocket message types for agent stream
export type WsServerMessage =
  | { type: 'status'; running: boolean; paused: boolean; stopped: boolean }
  | { type: 'step'; step_num: number; message: ChatMessage; screenshot?: string }
  | { type: 'help_request'; query: string }
  | { type: 'done'; summary: string; history_file?: string; gif_file?: string }
  | { type: 'error'; message: string }
  | { type: 'screenshot'; data: string; format: string }

export type WsClientMessage =
  | { type: 'start'; task: string; agent_settings: Record<string, unknown>; browser_settings: Record<string, unknown> }
  | { type: 'stop' }
  | { type: 'pause' }
  | { type: 'resume' }
  | { type: 'help_response'; response: string }

// Deep Research types
export interface DeepResearchStatus {
  running: boolean
  task_id: string | null
  report_ready: boolean
  markdown_content: string
}

// Config I/O types
export interface ConfigSaveResult {
  filename: string
  path: string
}

export interface ConfigLoadResult {
  settings: Record<string, unknown>
}
