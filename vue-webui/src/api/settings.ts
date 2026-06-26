import apiClient from './client'
import type {
  SettingsResponse,
  SettingsUpdateRequest,
  SettingsBatchUpdateRequest,
  ModelChoice,
} from '../types'

export const settingsApi = {
  /** Get all current settings */
  async getAll(): Promise<SettingsResponse> {
    const { data } = await apiClient.get<SettingsResponse>('/settings')
    return data
  },

  /** Update a single setting */
  async update(req: SettingsUpdateRequest): Promise<{ success: boolean }> {
    const { data } = await apiClient.put<{ success: boolean }>('/settings', req)
    return data
  },

  /** Batch update settings */
  async updateBatch(req: SettingsBatchUpdateRequest): Promise<{ success: boolean }> {
    const { data } = await apiClient.put<{ success: boolean }>('/settings/batch', req)
    return data
  },

  /** Get available models for a provider */
  async getModels(provider: string): Promise<ModelChoice> {
    const { data } = await apiClient.get<ModelChoice>(`/models/${provider}`)
    return data
  },
}
