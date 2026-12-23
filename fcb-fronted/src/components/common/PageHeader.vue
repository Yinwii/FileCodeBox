<template>
  <div v-if="themeSkin === 'clone'" class="clone-page-header">
    <div class="clone-brand-mark" :aria-label="title">
      <component :is="headerIcon" :stroke-width="2.2" />
    </div>
    <div class="clone-badges" :aria-label="t('clone.features.ariaLabel')">
      <span>{{ t('clone.hero.badgePickup') }}</span>
      <span>{{ t('clone.hero.badgeNoSignup') }}</span>
      <span>{{ t('clone.hero.badgeExpire') }}</span>
    </div>
    <h1>
      {{ mode === 'send' ? t('clone.hero.titleA') : t('clone.hero.titlePick') }}
      <em>{{ t('clone.hero.titleB') }}</em>
    </h1>
    <p>{{ mode === 'send' ? t('clone.hero.subtitle') : t('clone.hero.subtitlePick') }}</p>
    <nav class="clone-route-switch" :aria-label="t('clone.tabs.ariaLabel')">
      <RouterLink to="/send" :class="{ active: mode === 'send' }">{{ t('clone.tabs.send') }}</RouterLink>
      <RouterLink to="/" :class="{ active: mode === 'retrieve' }">{{ t('clone.tabs.pick') }}</RouterLink>
    </nav>
  </div>

  <div v-else class="mb-7 flex flex-col items-center text-center sm:mb-10">
    <button
      type="button"
      @click="$emit('title-click')"
      class="group relative mb-4 flex h-14 w-14 items-center justify-center rounded-[1rem] border transition-transform duration-300 hover:scale-105 sm:mb-6 sm:h-16 sm:w-16 sm:rounded-[1.25rem]"
      :class="
        isDarkMode
          ? 'border-white/10 bg-white/10 text-zinc-100 shadow-[inset_0_1px_1px_rgba(255,255,255,0.08)]'
          : 'border-white/80 bg-zinc-100 text-zinc-900 shadow-[inset_0_1px_1px_rgba(255,255,255,1),0_4px_10px_rgba(24,24,27,0.04)]'
      "
      :aria-label="title"
    >
      <div
        class="absolute inset-0 rounded-[1rem] opacity-0 blur-md transition-opacity duration-300 group-hover:opacity-100 sm:rounded-[1.25rem]"
        :class="isDarkMode ? 'bg-white/10' : 'bg-zinc-300/40'"
      ></div>
      <component :is="headerIcon" class="relative z-10 h-7 w-7 sm:h-8 sm:w-8" :stroke-width="1.5" />
    </button>
    <h1
      @click="$emit('title-click')"
      class="mb-2 cursor-pointer text-xl font-semibold tracking-tight sm:text-2xl"
      :class="isDarkMode ? 'text-zinc-100' : 'text-slate-800'"
    >
      {{ title }}
    </h1>
    <p
      v-if="subtitle"
      class="text-xs font-medium sm:text-sm"
      :class="isDarkMode ? 'text-zinc-400' : 'text-slate-500'"
    >
      {{ subtitle }}
    </p>
  </div>
</template>

<script setup lang="ts">
import { computed, inject } from 'vue'
import { useI18n } from 'vue-i18n'
import { RouterLink } from 'vue-router'
import { CloudDownloadIcon, SendIcon } from 'lucide-vue-next'
import { useInjectedThemeSkin } from '@/composables'

interface Props {
  title: string
  subtitle?: string
  mode?: 'retrieve' | 'send'
}

interface Emits {
  'title-click': []
}

const props = withDefaults(defineProps<Props>(), {
  subtitle: '',
  mode: 'retrieve'
})
defineEmits<Emits>()

const { t } = useI18n()
const isDarkMode = inject('isDarkMode')
const themeSkin = useInjectedThemeSkin()
const headerIcon = computed(() => (props.mode === 'send' ? SendIcon : CloudDownloadIcon))
</script>

<style scoped>
.clone-page-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 1.75rem;
  text-align: center;
}

.clone-brand-mark {
  display: grid;
  width: 4.25rem;
  height: 4.25rem;
  place-items: center;
  margin-bottom: 1rem;
  border: 2.5px solid #181818;
  border-radius: 1.1rem;
  background: #ffd966;
  box-shadow: 4px 4px 0 #181818;
  transform: rotate(-3deg);
}

.clone-brand-mark :deep(svg) {
  width: 2rem;
  height: 2rem;
}

.clone-badges {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 0.45rem;
  margin-bottom: 0.9rem;
}

.clone-badges span {
  padding: 0.2rem 0.65rem;
  border: 1.5px solid #181818;
  border-radius: 999px;
  background: #fffdf7;
  color: #181818;
  font-size: 0.68rem;
  font-weight: 800;
  letter-spacing: 0.04em;
}

.clone-badges span:nth-child(2) {
  background: #d8f3dc;
}

.clone-badges span:nth-child(3) {
  background: #ffe8a3;
}

.clone-page-header h1 {
  margin: 0;
  color: #181818;
  font-size: clamp(2rem, 6vw, 3.25rem);
  font-weight: 950;
  letter-spacing: -0.065em;
  line-height: 1.08;
}

.clone-page-header h1 em {
  position: relative;
  z-index: 0;
  display: inline-block;
  margin-left: 0.28em;
  font-style: normal;
  white-space: nowrap;
}

.clone-page-header h1 em::after {
  position: absolute;
  right: -0.08em;
  bottom: 0.02em;
  left: -0.08em;
  z-index: -1;
  height: 0.34em;
  border-radius: 999px;
  background: #ff9fbd;
  content: '';
  transform: rotate(-1.5deg);
}

.clone-page-header > p {
  margin: 0.85rem 0 0;
  color: #5f584d;
  font-size: 0.86rem;
  font-weight: 600;
  letter-spacing: 0.02em;
}

.clone-route-switch {
  display: grid;
  grid-template-columns: 1fr 1fr;
  width: min(100%, 22rem);
  margin-top: 1.35rem;
  padding: 0.3rem;
  border: 2.5px solid #181818;
  border-radius: 999px;
  background: #fff3cf;
  box-shadow: 3px 3px 0 #181818;
}

.clone-route-switch a {
  padding: 0.58rem 1rem;
  border-radius: 999px;
  color: #181818;
  font-size: 0.88rem;
  font-weight: 850;
  transition:
    background-color 160ms ease,
    transform 160ms ease;
}

.clone-route-switch a.active {
  background: #ff8fb1;
}

.clone-route-switch a:active {
  transform: scale(0.97);
}

@media (max-width: 420px) {
  .clone-page-header h1 em {
    display: block;
    margin: 0.12em 0 0;
  }
}
</style>
