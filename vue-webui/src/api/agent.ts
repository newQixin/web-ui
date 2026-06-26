import apiClient from './client'
import type { AgentStatusResponse } from '../types'

export const agentApi = {
  /** Get current agent status */
  async getStatus(): Promise<AgentStatusResponse> {
    const { data } = await apiClient.get<AgentStatusResponse>('/agent/status')
    return data
  },

  /** Stop the currently running agent */
  async stop(): Promise<{ success: boolean }> {
    const { data } = await apiClient.post<{ success: boolean }>('/agent/stop')
    return data
  },

  /** Pause the currently running agent */
  async pause(): Promise<{ success: boolean; paused: boolean }> {
    const { data } = await apiClient.post<{ success: boolean; paused: boolean }>('/agent/pause')
    return data
  },

  /** Resume a paused agent */
  async resume(): Promise<{ success: boolean; paused: boolean }> {
    const { data } = await apiClient.post<{ success: boolean; paused: boolean }>('/agent/resume')
    return data
  },

  /** Clear agent state */
  async clear(): Promise<{ success: boolean }> {
    const { data } = await apiClient.post<{ success: boolean }>('/agent/clear')
    return data
  },

  /** Submit a response to an agent help request */
  async helpResponse(response: string): Promise<{ success: boolean }> {
    const { data } = await apiClient.post<{ success: boolean }>('/agent/help-response', { response })
    return data
  },
}

/** Build WebSocket URL for agent run stream */
export function buildAgentWsUrl(): string {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  return `${protocol}//${window.location.host}/ws/agent/run`
}

/** Build WebSocket URL for browser screenshot stream */
export function buildBrowserWsUrl(): string {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  return `${protocol}//${window.location.host}/ws/browser/screenshot`
}
