import apiClient from './client'
import type { DeepResearchStatus } from '../types'

export const researchApi = {
  /** Get deep research status */
  async getStatus(): Promise<DeepResearchStatus> {
    const { data } = await apiClient.get<DeepResearchStatus>('/deep-research/status')
    return data
  },

  /** Stop the currently running deep research */
  async stop(): Promise<{ success: boolean }> {
    const { data } = await apiClient.post<{ success: boolean }>('/deep-research/stop')
    return data
  },
}

/** Build WebSocket URL for deep research progress */
export function buildResearchWsUrl(): string {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  return `${protocol}//${window.location.host}/ws/deep-research/progress`
}
