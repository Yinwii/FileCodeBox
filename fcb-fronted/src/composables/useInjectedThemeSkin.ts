import { computed, inject, unref } from 'vue'
import type { Ref } from 'vue'
import type { ThemeSkin } from '@/types'

export function useInjectedThemeSkin() {
  const injectedSkin = inject<Ref<ThemeSkin> | ThemeSkin>('themeSkin', 'default')
  return computed(() => unref(injectedSkin))
}
