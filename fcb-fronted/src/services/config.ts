import api, { rawApiClient } from './client'
import { multipartUploadConfig } from './shared'
import type { ApiResponse, ConfigState, PublicConfigPayload } from '@/types'

export interface DataBackupStats {
  storage_method: string
  storage_path: string
  db_size: number
  files_count: number
  files_size: number
  local_share_count: number
  local_share_size: number
  total_size: number
  free_space: number
}

export interface ConfigImportResult {
  imported_fields: number
  password_changed: boolean
}

export interface DataRestoreResult {
  storage_path: string
  files_count: number
  files_bytes: number
  local_share_count: number
  exported_at: string | null
}

const readBlobErrorMessage = async (data: unknown): Promise<string | null> => {
  if (!(data instanceof Blob)) return null
  try {
    const text = await data.text()
    const parsed = JSON.parse(text) as { detail?: unknown; message?: unknown }
    if (typeof parsed.detail === 'string') return parsed.detail
    if (typeof parsed.message === 'string') return parsed.message
  } catch {
    return null
  }
  return null
}

const rethrowWithBlobMessage = async (error: unknown): Promise<never> => {
  const responseData = (error as { response?: { data?: unknown } })?.response?.data
  const message = await readBlobErrorMessage(responseData)
  if (message) {
    throw new Error(message)
  }
  throw error
}

const isPublicConfigEnvelope = (
  detail: ConfigState | PublicConfigPayload | null | undefined
): detail is PublicConfigPayload => {
  return !!detail && typeof detail === 'object' && 'config' in detail
}

const normalizeUserConfigResponse = (
  response: ApiResponse<ConfigState | PublicConfigPayload>
): ApiResponse<PublicConfigPayload> => {
  if (isPublicConfigEnvelope(response.detail)) {
    return {
      ...response,
      detail: {
        config: response.detail.config,
        meta: response.detail.meta
      }
    }
  }

  return {
    ...response,
    detail: {
      config: response.detail ?? {}
    }
  }
}

export class ConfigService {
  static async getConfig(): Promise<ApiResponse<ConfigState>> {
    return api.get('/admin/config/get')
  }

  static async getUserConfig(): Promise<ApiResponse<PublicConfigPayload>> {
    try {
      const response = (await api.get('/api/v1/config')) as ApiResponse<
        ConfigState | PublicConfigPayload
      >

      return normalizeUserConfigResponse(response)
    } catch {
      const response = (await api.post('/')) as ApiResponse<ConfigState>
      return normalizeUserConfigResponse(response)
    }
  }

  static async updateConfig(config: Partial<ConfigState>): Promise<ApiResponse> {
    return api.patch('/admin/config/update', config)
  }

  static async exportConfigFile(): Promise<Blob> {
    try {
      const response = await rawApiClient.get('/admin/config/export', {
        responseType: 'blob'
      })
      return response.data as Blob
    } catch (error) {
      return rethrowWithBlobMessage(error)
    }
  }

  static async importConfig(
    payload: Record<string, unknown>
  ): Promise<ApiResponse<ConfigImportResult>> {
    return api.post('/admin/config/import', payload)
  }

  static async getDataStats(): Promise<ApiResponse<DataBackupStats>> {
    return api.get('/admin/data/stats')
  }

  static async exportDataFile(): Promise<Blob> {
    try {
      const response = await rawApiClient.get('/admin/data/export', {
        responseType: 'blob',
        timeout: 0
      })
      return response.data as Blob
    } catch (error) {
      return rethrowWithBlobMessage(error)
    }
  }

  static async importDataFile(file: File): Promise<ApiResponse<DataRestoreResult>> {
    const formData = new FormData()
    formData.append('file', file)
    try {
      const response = await rawApiClient.post('/admin/data/import', formData, {
        ...multipartUploadConfig(),
        responseType: 'json'
      })
      return response.data as ApiResponse<DataRestoreResult>
    } catch (error) {
      return rethrowWithBlobMessage(error)
    }
  }
}
