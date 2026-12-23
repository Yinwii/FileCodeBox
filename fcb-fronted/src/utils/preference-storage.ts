import { STORAGE_KEYS } from '@/constants'
import type { ThemeMode, ThemeSkin } from '@/types'

const LOCALE_STORAGE_KEY = 'locale'

export function readStoredThemeMode(): string | null {
  return localStorage.getItem(STORAGE_KEYS.COLOR_MODE)
}

export function writeStoredThemeMode(mode: ThemeMode) {
  localStorage.setItem(STORAGE_KEYS.COLOR_MODE, mode)
}

export function readStoredThemeSkin(): ThemeSkin | null {
  const value = localStorage.getItem(STORAGE_KEYS.THEME_SKIN)
  return value === 'default' || value === 'clone' ? value : null
}

export function writeStoredThemeSkin(skin: ThemeSkin) {
  localStorage.setItem(STORAGE_KEYS.THEME_SKIN, skin)
}

export function readStoredThemeDefaultStamp(): string | null {
  return localStorage.getItem(STORAGE_KEYS.THEME_DEFAULT_STAMP)
}

export function writeStoredThemeDefaultStamp(stamp: string) {
  localStorage.setItem(STORAGE_KEYS.THEME_DEFAULT_STAMP, stamp)
}

export function readStoredLocale(): string | null {
  return localStorage.getItem(LOCALE_STORAGE_KEY)
}

export function writeStoredLocale(locale: string) {
  localStorage.setItem(LOCALE_STORAGE_KEY, locale)
}
