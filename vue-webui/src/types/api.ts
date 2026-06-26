// Generic API response wrapper
export interface ApiResponse<T = unknown> {
  success: boolean
  data?: T
  message?: string
}

// Settings API
export interface SettingsUpdateRequest {
  tab: string
  key: string
  value: unknown
}

export interface SettingsBatchUpdateRequest {
  agent_settings?: Record<string, unknown>
  browser_settings?: Record<string, unknown>
}

export interface SettingsResponse {
  agent_settings: Record<string, unknown>
  browser_settings: Record<string, unknown>
}

// Agent API
export interface AgentRunRequest {
  task: string
  agent_settings: Record<string, unknown>
  browser_settings: Record<string, unknown>
}

export interface AgentRunResponse {
  task_id: string
}

export interface AgentStatusResponse {
  running: boolean
  paused: boolean
  task_id: string | null
  chat_history: Array<{ role: string; content: string }>
}

export interface HelpResponseRequest {
  response: string
}

// Deep Research API
export interface DeepResearchRunRequest {
  topic: string
  resume_task_id?: string
  parallel_num: number
  save_dir: string
  agent_settings: Record<string, unknown>
  browser_settings: Record<string, unknown>
  mcp_server_config?: string
}

export interface DeepResearchRunResponse {
  task_id: string
}

// MCP API
export interface McpParseResponse {
  config: Record<string, unknown>
}
