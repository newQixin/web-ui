import { defineStore } from 'pinia'
import { ref } from 'vue'
import { configApi, mcpApi } from '../api/config'
import { useAgentSettingsStore } from './agentSettings'
import { useBrowserSettingsStore } from './browserSettings'
import { useDeepResearchStore } from './deepResearch'

export const useConfigIOStore = defineStore('configIO', () => {
  const status = ref('')
  const isProcessing = ref(false)
  const selectedFile = ref<File | null>(null)

  async function saveConfig(): Promise<string | null> {
    isProcessing.value = true
    status.value = 'Saving configuration...'
    try {
      const result = await configApi.save()
      status.value = `Configuration saved: ${result.filename}`
      return result.path
    } catch (e) {
      status.value = `Error saving configuration: ${e}`
      console.error('Save config error:', e)
      return null
    } finally {
      isProcessing.value = false
    }
  }

  async function loadConfig(file: File): Promise<boolean> {
    isProcessing.value = true
    status.value = 'Loading configuration...'
    try {
      const result = await configApi.load(file)
      const settings = result.settings

      // Restore settings to all stores
      const agentStore = useAgentSettingsStore()
      const browserStore = useBrowserSettingsStore()
      const drStore = useDeepResearchStore()

      if (settings.agent_settings) {
        agentStore.fromObject(settings.agent_settings as Record<string, unknown>)
      }
      if (settings.browser_settings) {
        browserStore.fromObject(settings.browser_settings as Record<string, unknown>)
      }
      if (settings.deep_research_agent) {
        const dr = settings.deep_research_agent as Record<string, unknown>
        if (typeof dr.research_task === 'string') drStore.researchTask = dr.research_task
        if (typeof dr.parallel_num === 'number') drStore.parallelNum = dr.parallel_num
        if (typeof dr.max_query === 'string') drStore.saveDir = dr.max_query
        if (typeof dr.mcp_server_config === 'string') drStore.mcpServerConfig = dr.mcp_server_config
      }

      status.value = `Configuration loaded successfully from: ${file.name}`
      return true
    } catch (e) {
      status.value = `Error loading configuration: ${e}`
      console.error('Load config error:', e)
      return false
    } finally {
      isProcessing.value = false
    }
  }

  async function parseMcpFile(file: File): Promise<string | null> {
    try {
      const result = await mcpApi.parse(file)
      return JSON.stringify(result.config, null, 2)
    } catch (e) {
      status.value = `Error parsing MCP file: ${e}`
      console.error('Parse MCP error:', e)
      return null
    }
  }

  return {
    status,
    isProcessing,
    selectedFile,
    saveConfig,
    loadConfig,
    parseMcpFile,
  }
})
