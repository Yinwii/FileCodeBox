import { ref, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { ConfigService } from '@/services'
import { TIME_CONSTANTS } from '@/constants'
import { useAlertStore } from '@/stores/alertStore'
import { useConfigStore } from '@/stores/configStore'
import type { CodeGenerateType, ConfigState } from '@/types'
import { DEFAULT_CONFIG_STATE, readStoredConfig } from '@/utils/config-storage'
import { getErrorMessage } from '@/utils/common'
import {
  buildConfigSubmitPayload,
  bytesToFileSizeForm,
  fileSizeFormToBytes,
  saveTimeFormToSeconds,
  secondsToSaveTimeForm,
  type FileSizeUnit,
  type SaveTimeUnit
} from '@/utils/config-form'

type ConfigFlagKey =
  | 'enable_chunk'
  | 's3_proxy'
  | 'open_upload'
  | 'show_admin_addr'
  | 'mcp_require_token'
  | 'force_default_theme'

const SECONDS_PER_DAY = 24 * 60 * 60
const CODE_GENERATE_TYPES: CodeGenerateType[] = ['number', 'letter', 'lower', 'secret']
const buildThemeSignature = (cfg: Pick<ConfigState, 'default_theme_mode' | 'default_theme_skin' | 'force_default_theme'>) =>
  `${cfg.default_theme_mode}|${cfg.default_theme_skin}|${cfg.force_default_theme}`

export function useSystemConfig() {
  const { t } = useI18n()
  const alertStore = useAlertStore()
  const configStore = useConfigStore()

  // 状态管理
  const config = ref<ConfigState>({ ...DEFAULT_CONFIG_STATE })
  const isRefreshing = ref(false)
  const isSaving = ref(false)
  const savedPayloadSnapshot = ref('')
  const savedThemeSignature = ref('')
  const fileSize = ref(1)
  const sizeUnit = ref<FileSizeUnit>('MB')
  const storage_limit = ref(0)
  const storageLimitUnit = ref<FileSizeUnit>('GB')
  const guestUploadSize = ref(0)
  const guestUploadSizeUnit = ref<FileSizeUnit>('KB')
  const adminUploadSize = ref(0)
  const adminUploadSizeUnit = ref<FileSizeUnit>('KB')
  const saveTime = ref(0)
  const saveTimeUnit = ref<SaveTimeUnit>('永久')
  const saveTimeCustom = ref('')
  const adminSessionDays = ref(30)

  const isLoading = computed(() => isRefreshing.value || isSaving.value)

  const buildSubmitPayload = (): Partial<ConfigState> => {
    const payload: Partial<ConfigState> = buildConfigSubmitPayload(
      config.value,
      { value: fileSize.value, unit: sizeUnit.value },
      { value: saveTime.value, unit: saveTimeUnit.value, customText: saveTimeCustom.value }
    )
    payload.admin_session_expire = Math.round(adminSessionDays.value * SECONDS_PER_DAY)
    payload.storage_limit =
      storage_limit.value === 0 ? 0 : fileSizeFormToBytes(storage_limit.value, storageLimitUnit.value)
    payload.guest_upload_size =
      guestUploadSize.value > 0
        ? fileSizeFormToBytes(guestUploadSize.value, guestUploadSizeUnit.value)
        : 0
    payload.admin_upload_size =
      adminUploadSize.value > 0
        ? fileSizeFormToBytes(adminUploadSize.value, adminUploadSizeUnit.value)
        : 0

    if (!payload.admin_token) {
      delete payload.admin_token
    }

    return payload
  }

  const snapshotPayload = (payload: Partial<ConfigState>) => JSON.stringify(payload)

  const normalizeAllowedFileTypes = (value: unknown): string[] => {
    const rawTypes =
      typeof value === 'string'
        ? value.split(',')
        : Array.isArray(value)
          ? value
          : DEFAULT_CONFIG_STATE.allowed_file_types

    const normalized = rawTypes.map((item) => String(item).trim()).filter(Boolean)
    return normalized.length > 0 ? normalized : ['*']
  }

  const normalizeEditableConfig = (nextConfig: Partial<ConfigState>): ConfigState => {
    const allowedFileTypes = normalizeAllowedFileTypes(
      nextConfig.allowed_file_types
    )
    const codeGenerateType: CodeGenerateType = CODE_GENERATE_TYPES.includes(
      nextConfig.code_generate_type as CodeGenerateType
    )
      ? (nextConfig.code_generate_type as CodeGenerateType)
      : 'secret'

    return {
      ...DEFAULT_CONFIG_STATE,
      ...nextConfig,
      allowed_file_types: allowedFileTypes,
      code_generate_type: codeGenerateType,
      admin_token: ''
    }
  }

  const markConfigSaved = () => {
    savedPayloadSnapshot.value = snapshotPayload(buildSubmitPayload())
    savedThemeSignature.value = buildThemeSignature(config.value)
  }

  const isDirty = computed(() => {
    if (!savedPayloadSnapshot.value) {
      return false
    }

    return snapshotPayload(buildSubmitPayload()) !== savedPayloadSnapshot.value
  })

  // 从本地存储获取配置
  const getStoredConfig = (): ConfigState | null => {
    const storedConfig = readStoredConfig<Partial<ConfigState>>()
    return storedConfig ? normalizeEditableConfig(storedConfig) : null
  }

  // 保存配置到本地存储
  const saveConfigToStorage = (configData: ConfigState) => {
    configStore.updateConfig(configData)
  }

  // 获取系统配置
  const fetchConfig = async (): Promise<ConfigState | null> => {
    try {
      isRefreshing.value = true

      const response = await ConfigService.getConfig()

      if (response.code === 200 && response.detail) {
        config.value = normalizeEditableConfig(response.detail)
        const notice = configStore.applyRemoteConfig(config.value)
        if (notice) {
          alertStore.showAlert(notice.message, 'success', TIME_CONSTANTS.ALERT_DURATION, {
            html: notice.html
          })
        }

        return config.value
      } else {
        throw new Error(response.message || t('feedback.configFetchFailed'))
      }
    } catch (error) {
      // 如果网络请求失败，尝试使用本地存储的配置
      const storedConfig = getStoredConfig()
      if (storedConfig) {
        config.value = storedConfig
        return config.value
      }

      alertStore.showAlert(getErrorMessage(error, t('feedback.configFetchFailed')), 'error')
      return null
    } finally {
      isRefreshing.value = false
    }
  }

  // 更新系统配置
  const updateConfig = async (newConfig: Partial<ConfigState>): Promise<boolean> => {
    try {
      isSaving.value = true

      const response = await ConfigService.updateConfig(newConfig)

      if (response.code === 200) {
        config.value = normalizeEditableConfig({ ...config.value, ...newConfig })
        syncConfigForm(config.value)
        markConfigSaved()
        saveConfigToStorage(config.value)
        alertStore.showAlert(t('feedback.configUpdateSuccess'), 'success')
        return true
      } else {
        throw new Error(response.message || t('feedback.configUpdateFailed'))
      }
    } catch (error) {
      alertStore.showAlert(getErrorMessage(error, t('feedback.configUpdateFailed')), 'error')
      return false
    } finally {
      isSaving.value = false
    }
  }

  const toggleConfigFlag = (key: ConfigFlagKey) => {
    config.value[key] = config.value[key] === 1 ? 0 : 1
  }

  const syncConfigForm = (nextConfig: ConfigState) => {
    const sizeForm = bytesToFileSizeForm(nextConfig.upload_size)
    fileSize.value = sizeForm.value
    sizeUnit.value = sizeForm.unit

    const storageLimitForm = bytesToFileSizeForm(nextConfig.storage_limit)
    storage_limit.value = storageLimitForm.value
    storageLimitUnit.value = storageLimitForm.unit

    const guestUploadForm = bytesToFileSizeForm(nextConfig.guest_upload_size || 0)
    guestUploadSize.value = guestUploadForm.value
    guestUploadSizeUnit.value = guestUploadForm.unit

    const adminUploadForm = bytesToFileSizeForm(nextConfig.admin_upload_size || 0)
    adminUploadSize.value = adminUploadForm.value
    adminUploadSizeUnit.value = adminUploadForm.unit

    const saveTimeForm = secondsToSaveTimeForm(nextConfig.max_save_seconds)
    saveTime.value = saveTimeForm.value
    saveTimeUnit.value = saveTimeForm.unit
    saveTimeCustom.value = ''
    adminSessionDays.value = Math.max(
      1,
      Math.round(nextConfig.admin_session_expire / SECONDS_PER_DAY)
    )
  }

  const refreshConfig = async () => {
    const latestConfig = await fetchConfig()
    if (latestConfig) {
      syncConfigForm(latestConfig)
      markConfigSaved()
    }
  }

  const submitConfig = () => {
    if (!isDirty.value || isSaving.value) {
      return Promise.resolve(false)
    }

    const maxSaveSeconds = saveTimeFormToSeconds(
      saveTime.value,
      saveTimeUnit.value,
      saveTimeCustom.value
    )
    if (!Number.isFinite(maxSaveSeconds) || maxSaveSeconds < 0) {
      alertStore.showAlert(t('manage.settings.saveTimeCustomInvalid'), 'error')
      return Promise.resolve(false)
    }

    return updateConfig(buildSubmitPayload())
  }

  // 初始化配置
  const initConfig = async () => {
    // 先尝试从本地存储加载
    const storedConfig = getStoredConfig()
    if (storedConfig) {
      config.value = storedConfig
      syncConfigForm(storedConfig)
      markConfigSaved()
    }

    // 然后从服务器获取最新配置
    await refreshConfig()
  }

  // 计算属性
  const maxFileSizeMB = computed(() => {
    return Math.round(config.value.upload_size / 1024 / 1024)
  })

  const isConfigLoaded = computed(() => {
    return config.value.name !== DEFAULT_CONFIG_STATE.name || !isLoading.value
  })

  return {
    // 状态
    config,
    isLoading,
    isRefreshing,
    isSaving,
    isDirty,
    savedThemeSignature,
    fileSize,
    sizeUnit,
    storage_limit,
    storageLimitUnit,
    guestUploadSize,
    guestUploadSizeUnit,
    adminUploadSize,
    adminUploadSizeUnit,
    saveTime,
    saveTimeUnit,
    saveTimeCustom,
    adminSessionDays,

    // 计算属性
    maxFileSizeMB,
    isConfigLoaded,

    // 方法
    fetchConfig,
    updateConfig,
    refreshConfig,
    submitConfig,
    toggleConfigFlag,
    initConfig,
    getStoredConfig,
    saveConfigToStorage
  }
}
