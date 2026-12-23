<script setup lang="ts">
import { computed, inject, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { DownloadIcon, RefreshCwIcon, SaveIcon, UploadIcon } from 'lucide-vue-next'
import SettingNumberInput from '@/components/common/SettingNumberInput.vue'
import SettingSwitch from '@/components/common/SettingSwitch.vue'
import ModernSelect from '@/components/common/ModernSelect.vue'
import type { FileSizeUnit, SaveTimeUnit } from '@/utils/config-form'
import { formatFileSize } from '@/utils/common'
import { useBackupTools, useSystemConfig } from '@/composables'

import { useAdminHeaderActions } from '@/composables'
const isDarkMode = inject('isDarkMode')
const applyDefaultTheme = inject<() => void>('applyDefaultTheme')
const { t } = useI18n()
const {
  config,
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
  refreshConfig,
  submitConfig,
  toggleConfigFlag
} = useSystemConfig()

const {
  dataStats,
  isLoadingStats,
  isExportingConfig,
  isImportingConfig,
  isExportingData,
  isRestoringData,
  exportConfig,
  importConfig,
  exportData,
  restoreData
} = useBackupTools({
  refreshConfig,
  applyDefaultTheme: applyDefaultTheme ?? undefined
})

const configFileInput = ref<HTMLInputElement | null>(null)
const dataFileInput = ref<HTMLInputElement | null>(null)

const dataStatsText = computed(() => {
  if (!dataStats.value) return ''
  const stats = dataStats.value
  return t('manage.settings.backup.dataStats', {
    db: formatFileSize(stats.db_size),
    files: formatFileSize(stats.files_size),
    count: stats.files_count,
    local: formatFileSize(stats.local_share_size),
    free: formatFileSize(stats.free_space)
  })
})

const handleConfigFileChange = async (event: Event) => {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return
  await importConfig(file)
}

const handleDataFileChange = async (event: Event) => {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return
  await restoreData(file)
}

const updateAllowedFileTypes = (event: Event) => {
  const target = event.target as HTMLInputElement
  config.value.allowed_file_types = target.value
    .split(',')
    .map((item) => item.trim())
    .filter(Boolean)
}

const themeSelectOptions = computed(() =>
  (config.value.themes_choices || []).map((item) => ({
    value: item.key,
    label: `${item.name} (by ${item.author} V${item.version})`
  }))
)
const themeSkinOptions = computed(() => [
  { value: 'default', label: t('manage.settings.appearance.skinDefault') },
  { value: 'clone', label: t('manage.settings.appearance.skinClone') }
])
const themeModeOptions = computed(() => [
  { value: 'system', label: t('manage.settings.appearance.modeSystem') },
  { value: 'light', label: t('manage.settings.appearance.modeLight') },
  { value: 'dark', label: t('manage.settings.appearance.modeDark') }
])
const editToggleStyleOptions = computed(() => [
  { value: 'pill', label: t('manage.settings.appearance.editToggleStylePill') },
  { value: 'checkbox', label: t('manage.settings.appearance.editToggleStyleCheckbox') }
])
const storageMethodOptions = computed(() => [
  { value: 'local', label: t('manage.settings.localStorage') },
  { value: 's3', label: t('manage.settings.s3Storage') },
  { value: 'webdav', label: t('manage.settings.webdavStorage') }
])
const s3SignatureOptions = computed(() => [
  { value: 's3v2', label: t('manage.settings.s3v2') },
  { value: 's3v4', label: t('manage.settings.s3v4') }
])
const s3AddressingOptions = computed(() => [
  { value: 'auto', label: t('manage.settings.s3AddressingAuto') },
  { value: 'path', label: t('manage.settings.s3AddressingPath') },
  { value: 'virtual', label: t('manage.settings.s3AddressingVirtual') }
])
const fileSizeUnitOptions = computed(() => [
  { value: 'KB', label: t('manage.settings.fileSizeUnits.kb') },
  { value: 'MB', label: t('manage.settings.fileSizeUnits.mb') },
  { value: 'GB', label: t('manage.settings.fileSizeUnits.gb') }
])
const codeGenerateOptions = computed(() => [
  { value: 'number', label: t('manage.settings.codeGenerateNumber') },
  { value: 'letter', label: t('manage.settings.codeGenerateLetter') },
  { value: 'lower', label: t('manage.settings.codeGenerateLower') },
  { value: 'secret', label: t('manage.settings.codeGenerateSecret') }
])
const saveTimeUnitOptions = computed<Array<{ value: SaveTimeUnit; label: string }>>(() => [
  { value: '秒', label: t('common.second') },
  { value: '分', label: t('common.minute') },
  { value: '时', label: t('common.hour') },
  { value: '天', label: t('common.day') },
  { value: '周', label: t('manage.settings.timeUnits.week') },
  { value: '月', label: t('manage.settings.timeUnits.month') },
  { value: '年', label: t('manage.settings.timeUnits.year') },
  { value: '自定义', label: t('manage.settings.timeUnits.custom') },
  { value: '永久', label: t('manage.settings.timeUnits.forever') }
])
const storageLimitUnitOptions: Array<{ value: FileSizeUnit; label: string }> = [
  { value: 'KB', label: 'KB' },
  { value: 'MB', label: 'MB' },
  { value: 'GB', label: 'GB' }
]

const setThemesSelect = (value: string | number) => {
  config.value.themes_select = String(value)
}
const setDefaultThemeSkin = (value: string | number) => {
  config.value.default_theme_skin = value === 'clone' ? 'clone' : 'default'
}
const setDefaultThemeMode = (value: string | number) => {
  if (value === 'light' || value === 'dark' || value === 'system') {
    config.value.default_theme_mode = value
  }
}
const setEditToggleStyle = (value: string | number) => {
  config.value.file_edit_toggle_style = value === 'checkbox' ? 'checkbox' : 'pill'
}
const setFileStorage = (value: string | number) => {
  config.value.file_storage = String(value)
}
const setS3SignatureVersion = (value: string | number) => {
  config.value.s3_signature_version = String(value)
}
const setS3AddressingStyle = (value: string | number) => {
  config.value.s3_addressing_style = String(value)
}
const setCodeGenerateType = (value: string | number) => {
  const next = String(value)
  if (next === 'number' || next === 'letter' || next === 'lower' || next === 'secret') {
    config.value.code_generate_type = next
  }
}
const setSizeUnit = (value: string | number) => {
  const next = String(value)
  if (next === 'KB' || next === 'MB' || next === 'GB') {
    sizeUnit.value = next
  }
}
const setSaveTimeUnit = (value: string | number) => {
  const next = String(value)
  if (saveTimeUnitOptions.value.some((option) => option.value === next)) {
    saveTimeUnit.value = next as SaveTimeUnit
  }
}
const setStorageLimitUnit = (value: string | number) => {
  const next = String(value)
  if (next === 'KB' || next === 'MB' || next === 'GB') {
    storageLimitUnit.value = next
  }
}
const setGuestUploadSizeUnit = (value: string | number) => {
  const next = String(value)
  if (next === 'KB' || next === 'MB' || next === 'GB') {
    guestUploadSizeUnit.value = next
  }
}
const setAdminUploadSizeUnit = (value: string | number) => {
  const next = String(value)
  if (next === 'KB' || next === 'MB' || next === 'GB') {
    adminUploadSizeUnit.value = next
  }
}

const headerConfig = computed(() => ({
  status: isDirty.value ? t('manage.settings.unsavedChanges') : t('manage.settings.allChangesSaved'),
  statusTone: isDirty.value ? 'warning' as const : 'muted' as const,
  actions: [
    {
      key: 'refresh',
      label: isRefreshing.value ? t('manage.settings.refreshing') : t('manage.settings.refreshConfig'),
      icon: RefreshCwIcon,
      loading: isRefreshing.value,
      disabled: isSaving.value || isDirty.value,
      onClick: (): void => {
        void refreshConfig()
      }
    },
    {
      key: 'save',
      label: isSaving.value ? t('manage.settings.saving') : t('manage.settings.saveChanges'),
      icon: SaveIcon,
      variant: 'primary' as const,
      loading: isSaving.value,
      disabled: !isDirty.value || isRefreshing.value,
      onClick: (): void => {
        const previousSavedTheme = savedThemeSignature.value
        void submitConfig().then((saved) => {
          if (!saved) return
          const themeChanged = savedThemeSignature.value !== previousSavedTheme
          if (config.value.force_default_theme === 1 || themeChanged) {
            applyDefaultTheme?.()
          }
        })
      }
    }
  ]
}))
useAdminHeaderActions(headerConfig)

onMounted(() => {
  void refreshConfig()
})
</script>

<template>
  <div class="settings-page p-6">

    <div
      class="theme-panel space-y-6 rounded-2xl border p-6 backdrop-blur-xl"
    >
      <!-- 基本设置 -->
      <section class="space-y-4">
        <h3 class="text-lg font-medium mb-4" :class="[isDarkMode ? 'text-white' : 'text-zinc-800']">
          {{ t('admin.settings.basicSettings') }}
        </h3>

        <!-- 网基本信息 -->
        <div class="grid grid-cols-1 gap-6">
          <div class="space-y-2">
            <label
              class="block text-sm font-medium"
              :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
            >
              {{ t('admin.settings.siteName') }}
            </label>
            <input
              type="text"
              v-model="config.name"
              class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
              :class="[
                isDarkMode
                  ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                  : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
              ]"
            />
          </div>

          <div class="space-y-2">
            <label
              class="block text-sm font-medium"
              :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
            >
              {{ t('admin.settings.websiteDescription') }}
            </label>
            <input
              type="text"
              v-model="config.description"
              class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
              :class="[
                isDarkMode
                  ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                  : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
              ]"
            />
          </div>

          <div class="space-y-2">
            <label
              class="block text-sm font-medium"
              :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
            >
              {{ t('admin.settings.adminPassword') }}
            </label>
            <div class="relative">
              <input
                type="password"
                minlength="6"
                v-model="config.admin_token"
                :placeholder="t('admin.settings.passwordPlaceholder')"
                class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
                :class="[
                  isDarkMode
                    ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                    : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
                ]"
              />
              <div
                class="absolute inset-y-0 right-0 flex items-center pr-3 text-sm text-zinc-400"
                :class="[isDarkMode ? 'text-zinc-500' : 'text-zinc-400']"
              >
                <span class="text-xs">{{ t('admin.settings.passwordNote') }}</span>
              </div>
            </div>
          </div>

          <div class="grid grid-cols-1 gap-6 md:grid-cols-2">
            <div>
              <SettingNumberInput
                v-model="adminSessionDays"
                :label="t('admin.settings.sessionDuration')"
                :suffix="t('common.day')"
                :min="1"
                :max="365"
              />
              <p class="mt-2 text-xs" :class="[isDarkMode ? 'text-zinc-400' : 'text-zinc-500']">
                {{ t('admin.settings.sessionDurationHelp') }}
              </p>
            </div>

            <SettingSwitch
              :label="t('admin.settings.showAdminAddress')"
              :model-value="config.show_admin_addr"
              :enabled-text="t('common.enabled')"
              :disabled-text="t('common.disabled')"
              @toggle="toggleConfigFlag('show_admin_addr')"
            />
          </div>

          <div class="space-y-2">
            <label
              class="block text-sm font-medium"
              :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
            >
              {{ t('admin.settings.keywords') }}
            </label>
            <input
              type="text"
              v-model="config.keywords"
              class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
              :class="[
                isDarkMode
                  ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                  : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
              ]"
            />
          </div>

          <!-- 主题选择 -->
          <div class="space-y-2">
            <label
              class="block text-sm font-medium"
              :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
            >
              {{ t('manage.settings.themeSelection') }}
            </label>
            <ModernSelect
              :model-value="config.themes_select"
              :options="themeSelectOptions"
              @update:model-value="setThemesSelect"
            />
          </div>

          <!-- 默认外观（全站主题） -->
          <div class="space-y-3">
            <h4 class="text-sm font-semibold" :class="[isDarkMode ? 'text-zinc-200' : 'text-zinc-800']">
              {{ t('manage.settings.appearance.title') }}
            </h4>
            <div class="grid grid-cols-1 gap-4 md:grid-cols-2">
              <div class="space-y-2">
                <label
                  class="block text-sm font-medium"
                  :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
                >
                  {{ t('manage.settings.appearance.defaultSkin') }}
                </label>
                <ModernSelect
                  :model-value="config.default_theme_skin"
                  :options="themeSkinOptions"
                  @update:model-value="setDefaultThemeSkin"
                />
              </div>
              <div class="space-y-2">
                <label
                  class="block text-sm font-medium"
                  :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
                >
                  {{ t('manage.settings.appearance.defaultMode') }}
                </label>
                <ModernSelect
                  :model-value="config.default_theme_mode"
                  :options="themeModeOptions"
                  @update:model-value="setDefaultThemeMode"
                />
              </div>
            </div>
            <SettingSwitch
              :label="t('manage.settings.appearance.forceOverride')"
              :model-value="config.force_default_theme"
              :enabled-text="t('common.enabled')"
              :disabled-text="t('common.disabled')"
              @toggle="toggleConfigFlag('force_default_theme')"
            />
            <p class="text-xs" :class="[isDarkMode ? 'text-zinc-400' : 'text-zinc-500']">
              {{ t('manage.settings.appearance.forceOverrideHelp') }}
            </p>
            <div class="space-y-2">
              <label
                class="block text-sm font-medium"
                :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
              >
                {{ t('manage.settings.appearance.editToggleStyle') }}
              </label>
              <ModernSelect
                :model-value="config.file_edit_toggle_style"
                :options="editToggleStyleOptions"
                @update:model-value="setEditToggleStyle"
              />
              <p class="text-xs" :class="[isDarkMode ? 'text-zinc-400' : 'text-zinc-500']">
                {{ t('manage.settings.appearance.editToggleStyleHelp') }}
              </p>
            </div>
          </div>

          <div class="space-y-2">
            <label
              for="site-background"
              class="block text-sm font-medium"
              :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
            >
              {{ t('manage.settings.backgroundImage') }}
            </label>
            <input
              id="site-background"
              type="url"
              v-model.trim="config.background"
              :placeholder="t('manage.settings.backgroundImagePlaceholder')"
              class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
              :class="[
                isDarkMode
                  ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                  : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
              ]"
            />
            <p class="mt-2 text-xs" :class="[isDarkMode ? 'text-zinc-400' : 'text-zinc-500']">
              {{ t('manage.settings.backgroundImageHelp') }}
            </p>
          </div>
          <div class="space-y-2">
            <label
              class="block text-sm font-medium"
              :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
            >
              {{ t('manage.settings.robotsFile') }}
            </label>
            <textarea
              v-model="config.robots_text"
              rows="3"
              class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border resize-none focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
              :class="[
                isDarkMode
                  ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                  : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
              ]"
            ></textarea>
          </div>
        </div>

        <!-- 通知设置 -->
        <div class="grid grid-cols-1 gap-6 mt-8">
          <div class="space-y-2">
            <label
              class="block text-sm font-medium"
              :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
            >
              {{ t('manage.settings.notificationTitle') }}
            </label>
            <input
              type="text"
              v-model="config.notify_title"
              class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
              :class="[
                isDarkMode
                  ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                  : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
              ]"
            />
          </div>

          <div class="space-y-2">
            <label
              class="block text-sm font-medium"
              :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
            >
              {{ t('manage.settings.notificationContent') }}
            </label>
            <textarea
              v-model="config.notify_content"
              rows="3"
              class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border resize-none focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
              :class="[
                isDarkMode
                  ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                  : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
              ]"
            ></textarea>
          </div>
        </div>

        <!-- 存储设置 -->
        <div class="space-y-4">
          <h3
            class="text-lg font-medium mb-4"
            :class="[isDarkMode ? 'text-white' : 'text-zinc-800']"
          >
            {{ t('manage.settings.storageSettings') }}
          </h3>
          <!-- 通知设置 -->
          <div class="space-y-2">
            <label
              class="block text-sm font-medium"
              :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
            >
              {{ t('manage.settings.storagePath') }}
            </label>
            <input
              type="text"
              :placeholder="t('manage.settings.storagePathPlaceholder')"
              v-model="config.storage_path"
              class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
              :class="[
                isDarkMode
                  ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                  : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
              ]"
            />
          </div>

          <div class="space-y-4">
            <div class="space-y-2">
              <label
                class="block text-sm font-medium"
                :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
              >
                {{ t('manage.settings.storageMethod') }}
              </label>
              <ModernSelect
                :model-value="config.file_storage"
                :options="storageMethodOptions"
                @update:model-value="setFileStorage"
              />
            </div>
            <SettingSwitch
              v-if="config.file_storage === 'local'"
              :label="t('manage.settings.chunkUploadNote')"
              :model-value="config.enable_chunk"
              :enabled-text="t('common.enabled')"
              :disabled-text="t('common.disabled')"
              @toggle="toggleConfigFlag('enable_chunk')"
            />
            <div v-if="config.file_storage === 'webdav'" class="space-y-4">
              <!-- 通知设置 -->
              <div class="space-y-2">
                <label
                  class="block text-sm font-medium"
                  :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
                >
                  Webdav URL
                </label>
                <input
                  type="text"
                  :placeholder="t('manage.settings.webdavUrlPlaceholder')"
                  v-model="config.webdav_url"
                  class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
                  :class="[
                    isDarkMode
                      ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                      : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
                  ]"
                />
              </div>
              <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div class="space-y-2">
                  <label
                    class="block text-sm font-medium"
                    :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
                  >
                    Webdav Username
                  </label>
                  <input
                    type="text"
                    :placeholder="t('manage.settings.webdavUsernamePlaceholder')"
                    v-model="config.webdav_username"
                    class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
                    :class="[
                      isDarkMode
                        ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                        : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
                    ]"
                  />
                </div>

                <div class="space-y-2">
                  <label
                    class="block text-sm font-medium"
                    :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
                  >
                    Webdav Password
                  </label>
                  <input
                    type="password"
                    :placeholder="t('manage.settings.webdavPasswordPlaceholder')"
                    v-model="config.webdav_password"
                    class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
                    :class="[
                      isDarkMode
                        ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                        : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
                    ]"
                  />
                </div>
              </div>
            </div>
            <!-- S3 配置 -->
            <div v-if="config.file_storage === 's3'" class="space-y-4">
              <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div class="space-y-2">
                  <label
                    class="block text-sm font-medium"
                    :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
                  >
                    {{ t('manage.settings.s3AccessKeyId') }}
                  </label>
                  <input
                    type="text"
                    v-model="config.s3_access_key_id"
                    class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
                    :class="[
                      isDarkMode
                        ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                        : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
                    ]"
                  />
                </div>

                <div class="space-y-2">
                  <label
                    class="block text-sm font-medium"
                    :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
                  >
                    {{ t('manage.settings.s3SecretAccessKey') }}
                  </label>
                  <input
                    type="password"
                    v-model="config.s3_secret_access_key"
                    class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
                    :class="[
                      isDarkMode
                        ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                        : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
                    ]"
                  />
                </div>

                <div class="space-y-2">
                  <label
                    class="block text-sm font-medium"
                    :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
                  >
                    {{ t('manage.settings.s3BucketName') }}
                  </label>
                  <input
                    type="text"
                    v-model="config.s3_bucket_name"
                    class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
                    :class="[
                      isDarkMode
                        ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                        : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
                    ]"
                  />
                </div>

                <div class="space-y-2">
                  <label
                    class="block text-sm font-medium"
                    :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
                  >
                    {{ t('manage.settings.s3EndpointUrl') }}
                  </label>
                  <input
                    type="text"
                    v-model="config.s3_endpoint_url"
                    class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
                    :class="[
                      isDarkMode
                        ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                        : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
                    ]"
                  />
                </div>

                <div class="space-y-2">
                  <label
                    class="block text-sm font-medium"
                    :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
                  >
                    {{ t('manage.settings.s3RegionName') }}
                  </label>
                  <input
                    type="text"
                    v-model="config.s3_region_name"
                    :placeholder="t('manage.settings.autoPlaceholder')"
                    class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
                    :class="[
                      isDarkMode
                        ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                        : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
                    ]"
                  />
                </div>

                <div class="space-y-2">
                  <label
                    class="block text-sm font-medium"
                    :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
                  >
                    {{ t('manage.settings.s3SignatureVersion') }}
                  </label>
                  <ModernSelect
                    :model-value="config.s3_signature_version"
                    :options="s3SignatureOptions"
                    @update:model-value="setS3SignatureVersion"
                  />
                </div>

                <div class="space-y-2">
                  <label
                    class="block text-sm font-medium"
                    :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
                  >
                    {{ t('manage.settings.s3AddressingStyle') }}
                  </label>
                  <ModernSelect
                    :model-value="config.s3_addressing_style"
                    :options="s3AddressingOptions"
                    @update:model-value="setS3AddressingStyle"
                  />
                </div>

                <div class="space-y-2">
                  <label
                    class="block text-sm font-medium"
                    :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
                  >
                    {{ t('manage.settings.s3Hostname') }}
                  </label>
                  <input
                    type="text"
                    v-model="config.s3_hostname"
                    class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
                    :class="[
                      isDarkMode
                        ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                        : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
                    ]"
                  />
                </div>

                <SettingSwitch
                  :label="t('manage.settings.enableProxy')"
                  :model-value="config.s3_proxy"
                  :enabled-text="t('common.enabled')"
                  :disabled-text="t('common.disabled')"
                  @toggle="toggleConfigFlag('s3_proxy')"
                />

                <SettingSwitch
                  :label="t('manage.settings.chunkUploadNote')"
                  :model-value="config.enable_chunk"
                  :enabled-text="t('common.enabled')"
                  :disabled-text="t('common.disabled')"
                  @toggle="toggleConfigFlag('enable_chunk')"
                />
              </div>
            </div>
          </div>
        </div>

        <!-- 上传限制 -->
        <div class="mt-8">
          <h3
            class="text-lg font-medium mb-4"
            :class="[isDarkMode ? 'text-white' : 'text-zinc-800']"
          >
            {{ t('manage.settings.uploadLimits') }}
          </h3>

          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <SettingNumberInput
              v-model="config.upload_minute"
              :label="t('manage.settings.uploadPerMinute')"
              :suffix="t('common.minute')"
            />

            <SettingNumberInput
              v-model="config.upload_count"
              :label="t('manage.settings.uploadCountLimit')"
              :suffix="t('common.files')"
            />

            <div class="space-y-2">
              <label
                class="block text-sm font-medium"
                :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
              >
                {{ t('manage.settings.fileSizeLimit') }}
              </label>
              <div class="flex items-center space-x-2">
                <input
                  type="number"
                  v-model="fileSize"
                  class="w-24 rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
                  :class="[
                    isDarkMode
                      ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                      : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
                  ]"
                />
                <ModernSelect
                  :model-value="sizeUnit"
                  :options="fileSizeUnitOptions"
                  class="w-28"
                  @update:model-value="setSizeUnit"
                />
              </div>
            </div>

            <div class="space-y-2">
              <label
                class="block text-sm font-medium"
                :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
              >
                {{ t('manage.settings.guestUploadSize') }}
              </label>
              <div class="flex items-center space-x-2">
                <input
                  type="number"
                  min="0"
                  v-model.number="guestUploadSize"
                  class="w-24 rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
                  :class="[
                    isDarkMode
                      ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                      : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
                  ]"
                />
                <ModernSelect
                  :model-value="guestUploadSizeUnit"
                  :options="fileSizeUnitOptions"
                  class="w-24"
                  @update:model-value="setGuestUploadSizeUnit"
                />
              </div>
              <p class="text-xs" :class="[isDarkMode ? 'text-zinc-400' : 'text-zinc-500']">
                {{ t('manage.settings.roleUploadSizeHelp') }}
              </p>
            </div>

            <div class="space-y-2">
              <label
                class="block text-sm font-medium"
                :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
              >
                {{ t('manage.settings.adminUploadSize') }}
              </label>
              <div class="flex items-center space-x-2">
                <input
                  type="number"
                  min="0"
                  v-model.number="adminUploadSize"
                  class="w-24 rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
                  :class="[
                    isDarkMode
                      ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                      : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
                  ]"
                />
                <ModernSelect
                  :model-value="adminUploadSizeUnit"
                  :options="fileSizeUnitOptions"
                  class="w-24"
                  @update:model-value="setAdminUploadSizeUnit"
                />
              </div>
              <p class="text-xs" :class="[isDarkMode ? 'text-zinc-400' : 'text-zinc-500']">
                {{ t('manage.settings.roleUploadSizeHelp') }}
              </p>
            </div>

            <div class="space-y-2 md:col-span-2">
              <label
                class="block text-sm font-medium"
                :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
              >
                {{ t('manage.settings.allowedFileTypes') }}
              </label>
              <input
                type="text"
                :value="config.allowed_file_types.join(', ')"
                @input="updateAllowedFileTypes"
                class="w-full rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
                :class="[
                  isDarkMode
                    ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                    : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
                ]"
                :placeholder="t('manage.settings.allowedFileTypesPlaceholder')"
              />
              <p class="text-xs" :class="[isDarkMode ? 'text-zinc-400' : 'text-zinc-500']">
                {{ t('manage.settings.allowedFileTypesHelp') }}
              </p>
            </div>

            <div class="space-y-2">
              <label
                class="block text-sm font-medium mb-2"
                :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
              >
                {{ t('manage.settings.expirationType') }}
              </label>
              <div class="flex flex-wrap gap-3">
                <label
                  v-for="style in ['day', 'hour', 'minute', 'week', 'month', 'year', 'forever', 'count', 'custom']"
                  :key="style"
                  class="relative inline-flex items-center group cursor-pointer"
                >
                  <input
                    type="checkbox"
                    :value="style"
                    v-model="config.expire_style"
                    class="peer sr-only"
                  />
                  <div
                    class="px-4 py-2 rounded-full border-2 transition-all duration-200 select-none"
                    :class="[
                      config.expire_style.includes(style)
                        ? isDarkMode
                          ? 'bg-zinc-600 border-zinc-600 text-white'
                          : 'bg-zinc-600 border-zinc-600 text-white'
                        : isDarkMode
                          ? 'bg-white/[0.06] border-white/10 text-zinc-300 hover:border-white/20 hover:bg-white/10'
                          : 'bg-white/70 border-zinc-200/80 text-zinc-700 hover:border-zinc-300 hover:bg-zinc-50'
                    ]"
                  >
                    {{ t(`manage.settings.expiration.${style}`) }}
                  </div>
                </label>
              </div>
            </div>

            <div class="space-y-2">
              <label
                class="block text-sm font-medium"
                :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
              >
                {{ t('manage.settings.codeGenerateType') }}
              </label>
              <ModernSelect
                :model-value="config.code_generate_type"
                :options="codeGenerateOptions"
                @update:model-value="setCodeGenerateType"
              />
              <p class="text-xs" :class="[isDarkMode ? 'text-zinc-400' : 'text-zinc-500']">
                {{ t('manage.settings.codeGenerateTypeHelp') }}
              </p>

            </div>

            <div class="space-y-2">
              <label
                class="block text-sm font-medium"
                :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
              >
                {{ t('manage.settings.maxSaveTime') }}
              </label>
              <div class="flex flex-wrap items-center gap-2">
                <input
                  v-if="saveTimeUnit !== '永久' && saveTimeUnit !== '自定义'"
                  type="number"
                  min="0"
                  v-model.number="saveTime"
                  class="w-24 rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
                  :class="[
                    isDarkMode
                      ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                      : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
                  ]"
                />
                <input
                  v-if="saveTimeUnit === '自定义'"
                  type="text"
                  v-model="saveTimeCustom"
                  :placeholder="t('manage.settings.saveTimeCustomPlaceholder')"
                  class="w-52 rounded-md shadow-sm px-4 py-2.5 transition-all duration-200 ease-in-out border focus:ring-2 focus:ring-zinc-500 focus:border-zinc-500 outline-none"
                  :class="[
                    isDarkMode
                      ? 'border-white/10 bg-zinc-950/45 text-white placeholder-zinc-500 hover:border-white/20'
                      : 'border-zinc-200/80 bg-white/80 text-zinc-950 placeholder-zinc-400 hover:border-zinc-300'
                  ]"
                />
                <ModernSelect
                  :model-value="saveTimeUnit"
                  :options="saveTimeUnitOptions"
                  class="w-28"
                  @update:model-value="setSaveTimeUnit"
                />
              </div>
              <p class="text-xs" :class="[isDarkMode ? 'text-zinc-400' : 'text-zinc-500']">
                {{ t('manage.settings.saveTimeHelp') }}
              </p>
            </div>

            <div class="space-y-2">
              <label
                class="block text-sm font-medium"
                :class="[isDarkMode ? 'text-zinc-300' : 'text-zinc-700']"
              >
                {{ t('admin.settings.storage_limit') }}
              </label>
              <div class="flex items-center space-x-2">
                <input
                  v-model.number="storage_limit"
                  type="number"
                  min="0"
                  step="1"
                  class="w-28 rounded-md border px-4 py-2.5 shadow-sm outline-none transition-all duration-200 focus:border-zinc-500 focus:ring-2 focus:ring-zinc-500"
                  :class="[
                    isDarkMode
                      ? 'border-white/10 bg-zinc-950/45 text-white hover:border-white/20'
                      : 'border-zinc-200/80 bg-white/80 text-zinc-950 hover:border-zinc-300'
                  ]"
                />
                <ModernSelect
                  :model-value="storageLimitUnit"
                  :options="storageLimitUnitOptions"
                  class="w-24"
                  @update:model-value="setStorageLimitUnit"
                />
              </div>
              <p class="text-xs" :class="[isDarkMode ? 'text-zinc-400' : 'text-zinc-500']">
                {{ t('admin.settings.storageLimitHelp') }}
              </p>
            </div>

            <SettingSwitch
              :label="t('manage.settings.guestUpload')"
              :model-value="config.open_upload"
              :enabled-text="t('common.enabled')"
              :disabled-text="t('common.disabled')"
              @toggle="toggleConfigFlag('open_upload')"
            />
          </div>
        </div>

        <!-- 错误限制 -->
        <div class="mt-8">
          <h3
            class="text-lg font-medium mb-4"
            :class="[isDarkMode ? 'text-white' : 'text-zinc-800']"
          >
            {{ t('manage.settings.errorLimits') }}
          </h3>

          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <SettingNumberInput
              v-model="config.error_minute"
              :label="t('manage.settings.errorPerMinute')"
              :suffix="t('common.minute')"
            />

            <SettingNumberInput
              v-model="config.error_count"
              :label="t('manage.settings.errorCountLimit')"
              :suffix="t('common.times')"
            />
          </div>
        </div>

        <!-- 参数配置备份与恢复 -->
        <div class="mt-8">
          <h3
            class="text-lg font-medium mb-2"
            :class="[isDarkMode ? 'text-white' : 'text-zinc-800']"
          >
            {{ t('manage.settings.backup.configTitle') }}
          </h3>
          <p class="mb-4 text-sm" :class="[isDarkMode ? 'text-zinc-400' : 'text-zinc-500']">
            {{ t('manage.settings.backup.configHelp') }}
          </p>
          <div class="flex flex-wrap items-center gap-3">
            <button
              type="button"
              :disabled="isExportingConfig || isImportingConfig"
              class="inline-flex items-center gap-2 rounded-md border px-4 py-2.5 text-sm font-medium transition-colors duration-200 disabled:cursor-not-allowed disabled:opacity-60"
              :class="[
                isDarkMode
                  ? 'border-white/10 bg-white/[0.06] text-zinc-100 hover:bg-white/10'
                  : 'border-zinc-200/80 bg-white/80 text-zinc-800 hover:bg-zinc-50'
              ]"
              @click="exportConfig"
            >
              <DownloadIcon class="h-4 w-4" />
              {{
                isExportingConfig
                  ? t('manage.settings.backup.exportingConfig')
                  : t('manage.settings.backup.exportConfig')
              }}
            </button>
            <button
              type="button"
              :disabled="isImportingConfig || isExportingConfig"
              class="inline-flex items-center gap-2 rounded-md border px-4 py-2.5 text-sm font-medium transition-colors duration-200 disabled:cursor-not-allowed disabled:opacity-60"
              :class="[
                isDarkMode
                  ? 'border-white/10 bg-white/[0.06] text-zinc-100 hover:bg-white/10'
                  : 'border-zinc-200/80 bg-white/80 text-zinc-800 hover:bg-zinc-50'
              ]"
              @click="configFileInput?.click()"
            >
              <UploadIcon class="h-4 w-4" />
              {{
                isImportingConfig
                  ? t('manage.settings.backup.importingConfig')
                  : t('manage.settings.backup.importConfig')
              }}
            </button>
            <input
              ref="configFileInput"
              type="file"
              accept=".json,application/json"
              class="hidden"
              @change="handleConfigFileChange"
            />
          </div>
        </div>

        <!-- 文件数据备份与恢复 -->
        <div class="mt-8">
          <h3
            class="text-lg font-medium mb-2"
            :class="[isDarkMode ? 'text-white' : 'text-zinc-800']"
          >
            {{ t('manage.settings.backup.dataTitle') }}
          </h3>
          <p class="mb-2 text-sm" :class="[isDarkMode ? 'text-zinc-400' : 'text-zinc-500']">
            {{ t('manage.settings.backup.dataHelp') }}
          </p>
          <p class="mb-4 text-xs" :class="[isDarkMode ? 'text-zinc-400' : 'text-zinc-500']">
            {{
              isLoadingStats
                ? t('common.loading')
                : dataStatsText || t('manage.settings.backup.dataStatsUnavailable')
            }}
          </p>
          <div class="flex flex-wrap items-center gap-3">
            <button
              type="button"
              :disabled="isExportingData || isRestoringData"
              class="inline-flex items-center gap-2 rounded-md border px-4 py-2.5 text-sm font-medium transition-colors duration-200 disabled:cursor-not-allowed disabled:opacity-60"
              :class="[
                isDarkMode
                  ? 'border-white/10 bg-white/[0.06] text-zinc-100 hover:bg-white/10'
                  : 'border-zinc-200/80 bg-white/80 text-zinc-800 hover:bg-zinc-50'
              ]"
              @click="exportData"
            >
              <DownloadIcon class="h-4 w-4" />
              {{
                isExportingData
                  ? t('manage.settings.backup.exportingData')
                  : t('manage.settings.backup.exportData')
              }}
            </button>
            <button
              type="button"
              :disabled="isRestoringData || isExportingData"
              class="inline-flex items-center gap-2 rounded-md border px-4 py-2.5 text-sm font-medium transition-colors duration-200 disabled:cursor-not-allowed disabled:opacity-60"
              :class="[
                isDarkMode
                  ? 'border-amber-400/30 bg-amber-400/10 text-amber-200 hover:bg-amber-400/20'
                  : 'border-amber-300 bg-amber-50 text-amber-800 hover:bg-amber-100'
              ]"
              @click="dataFileInput?.click()"
            >
              <UploadIcon class="h-4 w-4" />
              {{
                isRestoringData
                  ? t('manage.settings.backup.restoringData')
                  : t('manage.settings.backup.importData')
              }}
            </button>
            <input
              ref="dataFileInput"
              type="file"
              accept=".zip,application/zip"
              class="hidden"
              @change="handleDataFileChange"
            />
          </div>
        </div>
      </section>
    </div>
  </div>
</template>
<style scoped>
.settings-page :deep(input:not([type='checkbox'])),
.settings-page :deep(select),
.settings-page :deep(textarea) {
  background-color: rgb(var(--color-surface-input) / 0.8) !important;
  border-color: rgb(var(--color-border)) !important;
  color: rgb(var(--color-text-strong)) !important;
}

.settings-page :deep(input::placeholder),
.settings-page :deep(textarea::placeholder) {
  color: rgb(var(--color-text-subtle)) !important;
}

.settings-page :deep(input:hover),
.settings-page :deep(select:hover),
.settings-page :deep(textarea:hover) {
  border-color: rgb(var(--color-border-strong)) !important;
}

.settings-page :deep(label),
.settings-page :deep(h3) {
  color: rgb(var(--color-text)) !important;
}
</style>
