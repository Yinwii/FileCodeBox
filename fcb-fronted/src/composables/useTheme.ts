import { ref, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { THEME_MODES, THEME_SKINS } from '@/constants'
import type { ThemeMode, ThemeSkin } from '@/types'
import { useConfigStore } from '@/stores/configStore'
import {
  readStoredThemeDefaultStamp,
  readStoredThemeMode,
  readStoredThemeSkin,
  writeStoredThemeDefaultStamp,
  writeStoredThemeMode,
  writeStoredThemeSkin
} from '@/utils/preference-storage'

export function useTheme() {
  const { t } = useI18n()
  const isDarkMode = ref(false)
  const themeMode = ref<ThemeMode>(THEME_MODES.SYSTEM)
  const themeSkin = ref<ThemeSkin>(THEME_SKINS.DEFAULT)

  const checkSystemColorScheme = (): boolean => {
    return Boolean(window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches)
  }

  const updateHtmlClass = () => {
    const html = document.documentElement
    html.classList.toggle('dark', isDarkMode.value)
    html.classList.toggle('theme-clone', themeSkin.value === THEME_SKINS.CLONE)
  }

  const setThemeMode = (mode: ThemeMode) => {
    themeMode.value = mode
    writeStoredThemeMode(mode)
    isDarkMode.value = mode === THEME_MODES.SYSTEM ? checkSystemColorScheme() : mode === THEME_MODES.DARK
    updateHtmlClass()
  }

  const setThemeSkin = (skin: ThemeSkin) => {
    themeSkin.value = skin
    writeStoredThemeSkin(skin)
    updateHtmlClass()
  }

  const toggleTheme = () => {
    if (themeMode.value === THEME_MODES.LIGHT) setThemeMode(THEME_MODES.DARK)
    else if (themeMode.value === THEME_MODES.DARK) setThemeMode(THEME_MODES.SYSTEM)
    else setThemeMode(THEME_MODES.LIGHT)
  }

  const setupSystemThemeListener = () => {
    if (!window.matchMedia) return () => {}
    const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)')
    const handleChange = (event: MediaQueryListEvent) => {
      if (themeMode.value === THEME_MODES.SYSTEM) {
        isDarkMode.value = event.matches
        updateHtmlClass()
      }
    }
    mediaQuery.addEventListener('change', handleChange)
    return () => mediaQuery.removeEventListener('change', handleChange)
  }

  const resolveDefaultMode = (value?: string): ThemeMode =>
    value === THEME_MODES.LIGHT || value === THEME_MODES.DARK || value === THEME_MODES.SYSTEM
      ? value
      : THEME_MODES.SYSTEM

  const resolveDefaultSkin = (value?: string): ThemeSkin =>
    value === THEME_SKINS.CLONE || value === THEME_SKINS.DEFAULT ? value : THEME_SKINS.DEFAULT

  const applyDefaultTheme = () => {
    const publicConfig = useConfigStore().config
    const defaultMode = resolveDefaultMode(publicConfig.default_theme_mode)
    const defaultSkin = resolveDefaultSkin(publicConfig.default_theme_skin)
    writeStoredThemeDefaultStamp(`${defaultMode}|${defaultSkin}`)
    setThemeMode(defaultMode)
    setThemeSkin(defaultSkin)
  }

  const initTheme = () => {
    const publicConfig = useConfigStore().config
    const forceDefault = publicConfig.force_default_theme === 1
    const defaultMode = resolveDefaultMode(publicConfig.default_theme_mode)
    const defaultSkin = resolveDefaultSkin(publicConfig.default_theme_skin)
    const defaultStamp = `${defaultMode}|${defaultSkin}`
    const storedStamp = readStoredThemeDefaultStamp()
    // 后台默认外观变化后（或旧版本升级后的首次访问），用新的后台默认值覆盖浏览器里
    // 缓存的旧皮肤；默认值未变化时才沿用用户手动切换过的主题。
    const shouldApplyDefault = forceDefault || storedStamp !== defaultStamp

    if (shouldApplyDefault) {
      writeStoredThemeDefaultStamp(defaultStamp)
      setThemeMode(defaultMode)
      setThemeSkin(defaultSkin)
    } else {
      const storedMode = readStoredThemeMode()
      setThemeMode(
        storedMode && Object.values(THEME_MODES).includes(storedMode as ThemeMode)
          ? (storedMode as ThemeMode)
          : defaultMode
      )
      setThemeSkin(readStoredThemeSkin() ?? defaultSkin)
    }
    return setupSystemThemeListener()
  }

  const themeIcon = computed(() => {
    if (themeMode.value === THEME_MODES.LIGHT) return 'sun'
    if (themeMode.value === THEME_MODES.DARK) return 'moon'
    return 'monitor'
  })

  const themeLabel = computed(() => {
    if (themeMode.value === THEME_MODES.LIGHT) return t('theme.labels.light')
    if (themeMode.value === THEME_MODES.DARK) return t('theme.labels.dark')
    return t('theme.labels.system')
  })

  return {
    isDarkMode,
    themeMode,
    themeSkin,
    themeIcon,
    themeLabel,
    setThemeMode,
    setThemeSkin,
    toggleTheme,
    initTheme,
    applyDefaultTheme,
    checkSystemColorScheme
  }
}
