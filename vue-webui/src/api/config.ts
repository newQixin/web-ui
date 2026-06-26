import apiClient from './client'
import type { ConfigSaveResult, ConfigLoadResult } from '../types'

export const configApi = {
  /** Save current settings to JSON file */
  async save(): Promise<ConfigSaveResult> {
    const { data } = await apiClient.post<ConfigSaveResult>('/config/save')
    return data
  },

  /** Load settings from JSON file */
  async load(file: File): Promise<ConfigLoadResult> {
    const formData = new FormData()
    formData.append('file', file)
    const { data } = await apiClient.post<ConfigLoadResult>('/config/load', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return data
  },

  /** Get download URL for a file */
  getDownloadUrl(path: string): string {
    return `/api/download/${encodeURIComponent(path)}`
  },
}

export const mcpApi = {
  /** Parse MCP JSON config file */
  async parse(file: File): Promise<{ config: Record<string, unknown> }> {
    const formData = new FormData()
    formData.append('file', file)
    const { data } = await apiClient.post<{ config: Record<string, unknown> }>('/mcp/parse', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return data
  },
}
