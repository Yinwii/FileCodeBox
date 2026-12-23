import { onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import { ConfigService } from '@/services'
import type { DataBackupStats } from '@/services'
import { ROUTES } from '@/constants'
import { useAdminStore } from '@/stores/adminStore'
import { useAlertStore } from '@/stores/alertStore'
import { useConfigStore } from '@/stores/configStore'
import { getErrorMessage } from '@/utils/common'
import { saveBlobAsFile } from '@/utils/download-action'

interface BackupToolsOptions {
  refreshConfig?: () => Promise<void>
  applyDefaultTheme?: () => void
}

const pad = (value: number) => String(value).padStart(2, '0')

const buildTimestamp = () => {
  const now = new Date()
  return `${now.getFullYear()}${pad(now.getMonth() + 1)}${pad(now.getDate())}-${pad(now.getHours())}${pad(now.getMinutes())}${pad(now.getSeconds())}`
}

export function useBackupTools(options: BackupToolsOptions = {}) {
  const { t } = useI18n()
  const router = useRouter()
  const alertStore = useAlertStore()
  const adminStore = useAdminStore()
  const configStore = useConfigStore()

  const isExportingConfig = ref(false)
  const isImportingConfig = ref(false)
  const isExportingData = ref(false)
  const isRestoringData = ref(false)
  const isLoadingStats = ref(false)
  const dataStats = ref<DataBackupStats | null>(null)

  const themeSignature = () =>
    `${configStore.config.default_theme_mode}|${configStore.config.default_theme_skin}|${configStore.config.force_default_theme}`

  const filenameWithTimestamp = (base: string, ext: string) =>
    `${base}-${buildTimestamp()}.${ext}`

  const loadDataStats = async () => {
    if (isLoadingStats.value) return
    isLoadingStats.value = true
    try {
      const response = await ConfigService.getDataStats()
      if (response.code === 200 && response.detail) {
        dataStats.value = response.detail
      }
    } catch {
      // 数据统计仅用于展示，失败时保留旧值
    } finally {
      isLoadingStats.value = false
    }
  }

  const exportConfig = async () => {
    if (isExportingConfig.value) return
    isExportingConfig.value = true
    try {
      const blob = await ConfigService.exportConfigFile()
      await saveBlobAsFile(blob, filenameWithTimestamp('filecodebox-config', 'json'))
      alertStore.showAlert(t('manage.settings.backup.configExportSuccess'), 'success')
    } catch (error) {
      alertStore.showAlert(
        getErrorMessage(error, t('manage.settings.backup.configExportFailed')),
        'error'
      )
    } finally {
      isExportingConfig.value = false
    }
  }

  const importConfig = async (file: File): Promise<boolean> => {
    if (isImportingConfig.value) return false
    let parsed: unknown
    try {
      parsed = JSON.parse(await file.text())
    } catch {
      alertStore.showAlert(t('manage.settings.backup.configFileInvalid'), 'error')
      return false
    }
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) {
      alertStore.showAlert(t('manage.settings.backup.configFileInvalid'), 'error')
      return false
    }
    if (!window.confirm(t('manage.settings.backup.configImportConfirm'))) {
      return false
    }
    isImportingConfig.value = true
    try {
      const beforeTheme = themeSignature()
      const response = await ConfigService.importConfig(parsed as Record<string, unknown>)
      if (response.code !== 200) {
        throw new Error(response.message || t('manage.settings.backup.configImportFailed'))
      }
      await options.refreshConfig?.()
      if (themeSignature() !== beforeTheme) {
        options.applyDefaultTheme?.()
      }
      await loadDataStats()
      const passwordChanged = Boolean(response.detail?.password_changed)
      alertStore.showAlert(t('manage.settings.backup.configImportSuccess'), 'success')
      if (passwordChanged) {
        alertStore.showAlert(t('manage.settings.backup.passwordChangedRelogin'), 'warning')
        adminStore.logout()
        void router.replace(ROUTES.LOGIN)
      }
      return true
    } catch (error) {
      alertStore.showAlert(
        getErrorMessage(error, t('manage.settings.backup.configImportFailed')),
        'error'
      )
      return false
    } finally {
      isImportingConfig.value = false
    }
  }

  const exportData = async () => {
    if (isExportingData.value) return
    isExportingData.value = true
    try {
      const blob = await ConfigService.exportDataFile()
      await saveBlobAsFile(blob, filenameWithTimestamp('filecodebox-data', 'zip'))
      alertStore.showAlert(t('manage.settings.backup.dataExportSuccess'), 'success')
    } catch (error) {
      alertStore.showAlert(
        getErrorMessage(error, t('manage.settings.backup.dataExportFailed')),
        'error'
      )
    } finally {
      isExportingData.value = false
    }
  }

  const restoreData = async (file: File): Promise<boolean> => {
    if (isRestoringData.value) return false
    if (!window.confirm(t('manage.settings.backup.dataRestoreConfirm'))) {
      return false
    }
    isRestoringData.value = true
    try {
      const response = await ConfigService.importDataFile(file)
      if (response.code !== 200) {
        throw new Error(response.message || t('manage.settings.backup.dataRestoreFailed'))
      }
      alertStore.showAlert(t('manage.settings.backup.dataRestoreSuccess'), 'success')
      adminStore.logout()
      void router.replace(ROUTES.LOGIN)
      return true
    } catch (error) {
      alertStore.showAlert(
        getErrorMessage(error, t('manage.settings.backup.dataRestoreFailed')),
        'error'
      )
      return false
    } finally {
      isRestoringData.value = false
    }
  }

  onMounted(() => {
    void loadDataStats()
  })

  return {
    dataStats,
    isLoadingStats,
    isExportingConfig,
    isImportingConfig,
    isExportingData,
    isRestoringData,
    loadDataStats,
    exportConfig,
    importConfig,
    exportData,
    restoreData
  }
}
