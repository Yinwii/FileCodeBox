import { ref, computed } from 'vue'
import { THEME_MODES, THEME_SKINS } from '@/constants'
import type { ThemeMode, ThemeSkin } from '@/types'
import {
  readStoredThemeMode,
  readStoredThemeSkin,
  writeStoredThemeMode,
  writeStoredThemeSkin
} from '@/utils/preference-storage'

export function useTheme() {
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

  const initTheme = () => {
    const storedMode = readStoredThemeMode()
    setThemeMode(
      storedMode && Object.values(THEME_MODES).includes(storedMode as ThemeMode)
        ? (storedMode as ThemeMode)
        : THEME_MODES.SYSTEM
    )
    setThemeSkin(readStoredThemeSkin() ?? THEME_SKINS.DEFAULT)
    return setupSystemThemeListener()
  }

  const themeIcon = computed(() => {
    if (themeMode.value === THEME_MODES.LIGHT) return 'sun'
    if (themeMode.value === THEME_MODES.DARK) return 'moon'
    return 'monitor'
  })

  const themeLabel = computed(() => {
    if (themeMode.value === THEME_MODES.LIGHT) return '浅色模式'
    if (themeMode.value === THEME_MODES.DARK) return '深色模式'
    return '跟随系统'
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
    checkSystemColorScheme
  }
}
