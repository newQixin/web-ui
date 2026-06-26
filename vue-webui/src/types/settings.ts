// Agent Settings Types
export interface AgentSettings {
  // LLM Config
  llm_provider: string
  llm_model_name: string
  llm_temperature: number
  use_vision: boolean
  ollama_num_ctx: number
  llm_base_url: string
  llm_api_key: string

  // Planner LLM Config
  planner_llm_provider: string
  planner_llm_model_name: string
  planner_llm_temperature: number
  planner_use_vision: boolean
  planner_ollama_num_ctx: number
  planner_llm_base_url: string
  planner_llm_api_key: string

  // System Prompt
  override_system_prompt: string
  extend_system_prompt: string

  // Agent Limits
  max_steps: number
  max_actions: number
  max_input_tokens: number
  tool_calling_method: string

  // MCP Config
  mcp_server_config: string
}

export const DEFAULT_AGENT_SETTINGS: AgentSettings = {
  llm_provider: 'openai',
  llm_model_name: 'gpt-4o',
  llm_temperature: 0.6,
  use_vision: true,
  ollama_num_ctx: 16000,
  llm_base_url: '',
  llm_api_key: '',
  planner_llm_provider: '',
  planner_llm_model_name: '',
  planner_llm_temperature: 0.6,
  planner_use_vision: false,
  planner_ollama_num_ctx: 16000,
  planner_llm_base_url: '',
  planner_llm_api_key: '',
  override_system_prompt: '',
  extend_system_prompt: '',
  max_steps: 100,
  max_actions: 10,
  max_input_tokens: 128000,
  tool_calling_method: 'auto',
  mcp_server_config: '',
}

// Browser Settings Types
export interface BrowserSettings {
  browser_binary_path: string
  browser_user_data_dir: string
  use_own_browser: boolean
  keep_browser_open: boolean
  headless: boolean
  disable_security: boolean
  window_w: number
  window_h: number
  cdp_url: string
  wss_url: string
  save_recording_path: string
  save_trace_path: string
  save_agent_history_path: string
  save_download_path: string
}

export const DEFAULT_BROWSER_SETTINGS: BrowserSettings = {
  browser_binary_path: '',
  browser_user_data_dir: '',
  use_own_browser: false,
  keep_browser_open: true,
  headless: false,
  disable_security: false,
  window_w: 1280,
  window_h: 1100,
  cdp_url: '',
  wss_url: '',
  save_recording_path: '',
  save_trace_path: '',
  save_agent_history_path: './tmp/agent_history',
  save_download_path: './tmp/downloads',
}

export interface ModelChoice {
  provider: string
  choices: string[]
  default: string
}
