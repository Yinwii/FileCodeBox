<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { CheckIcon, MonitorIcon, MoonIcon, PaletteIcon, SunIcon } from 'lucide-vue-next'
import { THEME_MODES, THEME_SKINS } from '@/constants'
import type { ThemeMode, ThemeSkin } from '@/types'

const { t } = useI18n()
const props = defineProps<{
  isDarkMode: boolean
  themeMode: ThemeMode
  themeSkin: ThemeSkin
}>()
const emit = defineEmits<{
  'update:themeMode': [value: ThemeMode]
  'update:themeSkin': [value: ThemeSkin]
}>()

const open = ref(false)
const root = ref<HTMLElement | null>(null)
const skinLabel = computed(() =>
  props.themeSkin === THEME_SKINS.CLONE ? t('theme.skinClone') : t('theme.skinDefault')
)

const colorModes = computed(() => [
  { value: THEME_MODES.LIGHT, label: t('theme.modes.light'), icon: SunIcon },
  { value: THEME_MODES.DARK, label: t('theme.modes.dark'), icon: MoonIcon },
  { value: THEME_MODES.SYSTEM, label: t('theme.modes.system'), icon: MonitorIcon }
])

const skins = computed(() => [
  {
    value: THEME_SKINS.DEFAULT,
    label: t('theme.skins.defaultLabel'),
    hint: t('theme.skins.defaultHint')
  },
  {
    value: THEME_SKINS.CLONE,
    label: t('theme.skins.cloneLabel'),
    hint: t('theme.skins.cloneHint')
  }
])

const closeOnOutside = (event: MouseEvent) => {
  if (open.value && !root.value?.contains(event.target as Node)) open.value = false
}
const closeOnEscape = (event: KeyboardEvent) => {
  if (event.key === 'Escape') open.value = false
}

onMounted(() => {
  document.addEventListener('mousedown', closeOnOutside)
  document.addEventListener('keydown', closeOnEscape)
})
onBeforeUnmount(() => {
  document.removeEventListener('mousedown', closeOnOutside)
  document.removeEventListener('keydown', closeOnEscape)
})
</script>

<template>
  <div ref="root" class="relative" data-theme-control>
    <button
      type="button"
      class="theme-switcher-trigger flex items-center gap-2 rounded-full border p-2.5 shadow-sm backdrop-blur-xl transition-all duration-300 hover:scale-105 active:scale-95 sm:p-3"
      :class="
        isDarkMode
          ? 'border-white/10 bg-zinc-800/80 text-zinc-100 hover:bg-zinc-700'
          : 'border-slate-200/50 bg-white/80 text-slate-600 hover:text-slate-900'
      "
      :aria-label="t('theme.triggerAria', { skin: skinLabel })"
      :aria-expanded="open"
      @click="open = !open"
    >
      <PaletteIcon class="h-5 w-5" />
      <span class="hidden text-xs font-semibold sm:inline">{{ skinLabel }}</span>
    </button>

    <Transition name="theme-menu">
      <div
        v-if="open"
        class="theme-switcher-menu absolute right-0 top-[calc(100%+10px)] w-64 rounded-2xl border p-2 shadow-xl"
        :class="
          isDarkMode
            ? 'border-white/10 bg-zinc-900/95 text-zinc-100'
            : 'border-slate-200 bg-white/95 text-slate-900'
        "
        role="dialog"
        :aria-label="t('theme.settingsAria')"
      >
        <p class="px-3 pb-2 pt-2 text-[11px] font-semibold uppercase tracking-[0.16em] opacity-50">{{ t('theme.skinGroup') }}</p>
        <button
          v-for="skin in skins"
          :key="skin.value"
          type="button"
          class="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left transition-colors"
          :class="themeSkin === skin.value ? 'bg-black/5 dark:bg-white/10' : 'hover:bg-black/5 dark:hover:bg-white/10'"
          @click="emit('update:themeSkin', skin.value)"
        >
          <span
            class="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border text-xs font-black"
            :class="skin.value === THEME_SKINS.CLONE ? 'border-black bg-[#ffd9e5] text-black' : 'border-current bg-white text-black'"
          >
            {{ skin.value === THEME_SKINS.CLONE ? t('theme.cloneBadge') : 'F' }}
          </span>
          <span class="min-w-0 flex-1">
            <span class="block text-sm font-semibold">{{ skin.label }}</span>
            <span class="block text-[11px] opacity-50">{{ skin.hint }}</span>
          </span>
          <CheckIcon v-if="themeSkin === skin.value" class="h-4 w-4 shrink-0" />
        </button>

        <div class="my-2 h-px bg-current opacity-10" />
        <p class="px-3 pb-2 pt-1 text-[11px] font-semibold uppercase tracking-[0.16em] opacity-50">{{ t('theme.modeGroup') }}</p>
        <div class="grid grid-cols-3 gap-1 px-1 pb-1">
          <button
            v-for="mode in colorModes"
            :key="mode.value"
            type="button"
            class="flex flex-col items-center gap-1 rounded-xl px-2 py-2 text-[11px] font-medium transition-colors"
            :class="themeMode === mode.value ? 'bg-black/5 dark:bg-white/10' : 'opacity-60 hover:bg-black/5 hover:opacity-100 dark:hover:bg-white/10'"
            @click="emit('update:themeMode', mode.value)"
          >
            <component :is="mode.icon" class="h-4 w-4" />
            {{ mode.label }}
          </button>
        </div>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.theme-menu-enter-active,
.theme-menu-leave-active {
  transition:
    opacity 160ms ease,
    transform 160ms ease;
}
.theme-menu-enter-from,
.theme-menu-leave-to {
  opacity: 0;
  transform: translateY(-4px) scale(0.98);
}
</style>
