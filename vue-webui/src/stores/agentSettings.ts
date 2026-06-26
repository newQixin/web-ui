import { defineStore } from 'pinia'
import { ref, watch } from 'vue'
import { settingsApi } from '../api/settings'
import { DEFAULT_AGENT_SETTINGS } from '../types'
import type { AgentSettings } from '../types'

export const useAgentSettingsStore = defineStore('agentSettings', () => {
  // LLM Config
  const llmProvider = ref(DEFAULT_AGENT_SETTINGS.llm_provider)
  const llmModelName = ref(DEFAULT_AGENT_SETTINGS.llm_model_name)
  const llmTemperature = ref(DEFAULT_AGENT_SETTINGS.llm_temperature)
  const useVision = ref(DEFAULT_AGENT_SETTINGS.use_vision)
  const ollamaNumCtx = ref(DEFAULT_AGENT_SETTINGS.ollama_num_ctx)
  const llmBaseUrl = ref(DEFAULT_AGENT_SETTINGS.llm_base_url)
  const llmApiKey = ref(DEFAULT_AGENT_SETTINGS.llm_api_key)

  // Planner LLM Config
  const plannerLlmProvider = ref(DEFAULT_AGENT_SETTINGS.planner_llm_provider)
  const plannerLlmModelName = ref(DEFAULT_AGENT_SETTINGS.planner_llm_model_name)
  const plannerLlmTemperature = ref(DEFAULT_AGENT_SETTINGS.planner_llm_temperature)
  const plannerUseVision = ref(DEFAULT_AGENT_SETTINGS.planner_use_vision)
  const plannerOllamaNumCtx = ref(DEFAULT_AGENT_SETTINGS.planner_ollama_num_ctx)
  const plannerLlmBaseUrl = ref(DEFAULT_AGENT_SETTINGS.planner_llm_base_url)
  const plannerLlmApiKey = ref(DEFAULT_AGENT_SETTINGS.planner_llm_api_key)

  // System Prompt
  const overrideSystemPrompt = ref(DEFAULT_AGENT_SETTINGS.override_system_prompt)
  const extendSystemPrompt = ref(DEFAULT_AGENT_SETTINGS.extend_system_prompt)

  // Agent Limits
  const maxSteps = ref(DEFAULT_AGENT_SETTINGS.max_steps)
  const maxActions = ref(DEFAULT_AGENT_SETTINGS.max_actions)
  const maxInputTokens = ref(DEFAULT_AGENT_SETTINGS.max_input_tokens)
  const toolCallingMethod = ref(DEFAULT_AGENT_SETTINGS.tool_calling_method)

  // MCP Config
  const mcpServerConfig = ref(DEFAULT_AGENT_SETTINGS.mcp_server_config)

  // Dynamic model choices
  const modelChoices = ref<string[]>([])
  const plannerModelChoices = ref<string[]>([])
  const modelChoicesLoading = ref(false)

  /** Load available models for a provider */
  async function loadModels(provider: string): Promise<string[]> {
    if (!provider) {
      modelChoices.value = []
      return []
    }
    modelChoicesLoading.value = true
    try {
      const result = await settingsApi.getModels(provider)
      modelChoices.value = result.choices
      if (result.choices.length > 0 && !result.choices.includes(llmModelName.value)) {
        llmModelName.value = result.choices[0]
      }
      return result.choices
    } catch (e) {
      console.error('Failed to load models:', e)
      modelChoices.value = []
      return []
    } finally {
      modelChoicesLoading.value = false
    }
  }

  /** Load planner models for a provider */
  async function loadPlannerModels(provider: string): Promise<string[]> {
    if (!provider) {
      plannerModelChoices.value = []
      return []
    }
    try {
      const result = await settingsApi.getModels(provider)
      plannerModelChoices.value = result.choices
      if (result.choices.length > 0 && !result.choices.includes(plannerLlmModelName.value)) {
        plannerLlmModelName.value = result.choices[0]
      }
      return result.choices
    } catch (e) {
      console.error('Failed to load planner models:', e)
      plannerModelChoices.value = []
      return []
    }
  }

  // Watch provider changes to auto-load models
  watch(llmProvider, (p) => {
    if (p) loadModels(p)
  })
  watch(plannerLlmProvider, (p) => {
    if (p) loadPlannerModels(p)
  })

  /** Export all settings as a plain object */
  function toObject(): AgentSettings {
    return {
      llm_provider: llmProvider.value,
      llm_model_name: llmModelName.value,
      llm_temperature: llmTemperature.value,
      use_vision: useVision.value,
      ollama_num_ctx: ollamaNumCtx.value,
      llm_base_url: llmBaseUrl.value,
      llm_api_key: llmApiKey.value,
      planner_llm_provider: plannerLlmProvider.value,
      planner_llm_model_name: plannerLlmModelName.value,
      planner_llm_temperature: plannerLlmTemperature.value,
      planner_use_vision: plannerUseVision.value,
      planner_ollama_num_ctx: plannerOllamaNumCtx.value,
      planner_llm_base_url: plannerLlmBaseUrl.value,
      planner_llm_api_key: plannerLlmApiKey.value,
      override_system_prompt: overrideSystemPrompt.value,
      extend_system_prompt: extendSystemPrompt.value,
      max_steps: maxSteps.value,
      max_actions: maxActions.value,
      max_input_tokens: maxInputTokens.value,
      tool_calling_method: toolCallingMethod.value,
      mcp_server_config: mcpServerConfig.value,
    }
  }

  /** Import settings from a plain object */
  function fromObject(settings: Partial<AgentSettings>) {
    if (settings.llm_provider !== undefined) llmProvider.value = settings.llm_provider
    if (settings.llm_model_name !== undefined) llmModelName.value = settings.llm_model_name
    if (settings.llm_temperature !== undefined) llmTemperature.value = settings.llm_temperature
    if (settings.use_vision !== undefined) useVision.value = settings.use_vision
    if (settings.ollama_num_ctx !== undefined) ollamaNumCtx.value = settings.ollama_num_ctx
    if (settings.llm_base_url !== undefined) llmBaseUrl.value = settings.llm_base_url
    if (settings.llm_api_key !== undefined) llmApiKey.value = settings.llm_api_key
    if (settings.planner_llm_provider !== undefined) plannerLlmProvider.value = settings.planner_llm_provider
    if (settings.planner_llm_model_name !== undefined) plannerLlmModelName.value = settings.planner_llm_model_name
    if (settings.planner_llm_temperature !== undefined) plannerLlmTemperature.value = settings.planner_llm_temperature
    if (settings.planner_use_vision !== undefined) plannerUseVision.value = settings.planner_use_vision
    if (settings.planner_ollama_num_ctx !== undefined) plannerOllamaNumCtx.value = settings.planner_ollama_num_ctx
    if (settings.planner_llm_base_url !== undefined) plannerLlmBaseUrl.value = settings.planner_llm_base_url
    if (settings.planner_llm_api_key !== undefined) plannerLlmApiKey.value = settings.planner_llm_api_key
    if (settings.override_system_prompt !== undefined) overrideSystemPrompt.value = settings.override_system_prompt
    if (settings.extend_system_prompt !== undefined) extendSystemPrompt.value = settings.extend_system_prompt
    if (settings.max_steps !== undefined) maxSteps.value = settings.max_steps
    if (settings.max_actions !== undefined) maxActions.value = settings.max_actions
    if (settings.max_input_tokens !== undefined) maxInputTokens.value = settings.max_input_tokens
    if (settings.tool_calling_method !== undefined) toolCallingMethod.value = settings.tool_calling_method
    if (settings.mcp_server_config !== undefined) mcpServerConfig.value = settings.mcp_server_config
  }

  return {
    // State
    llmProvider, llmModelName, llmTemperature, useVision, ollamaNumCtx,
    llmBaseUrl, llmApiKey,
    plannerLlmProvider, plannerLlmModelName, plannerLlmTemperature,
    plannerUseVision, plannerOllamaNumCtx,
    plannerLlmBaseUrl, plannerLlmApiKey,
    overrideSystemPrompt, extendSystemPrompt,
    maxSteps, maxActions, maxInputTokens, toolCallingMethod,
    mcpServerConfig,
    modelChoices, plannerModelChoices, modelChoicesLoading,
    // Actions
    loadModels, loadPlannerModels,
    toObject, fromObject,
  }
})
