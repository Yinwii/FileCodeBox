<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { ClockIcon, ShieldCheckIcon, UserRoundIcon } from 'lucide-vue-next'
import { useInjectedThemeSkin } from '@/composables'

const { t } = useI18n()
const themeSkin = useInjectedThemeSkin()
const features = computed(() => [
  {
    key: 'code',
    title: t('clone.features.codeTitle'),
    text: t('clone.features.codeText'),
    icon: ShieldCheckIcon,
    color: '#ffd9e5'
  },
  {
    key: 'limit',
    title: t('clone.features.expireTitle'),
    text: t('clone.features.expireText'),
    icon: ClockIcon,
    color: '#d8f3dc'
  },
  {
    key: 'guest',
    title: t('clone.features.noSignupTitle'),
    text: t('clone.features.noSignupText'),
    icon: UserRoundIcon,
    color: '#ffe8a3'
  }
])
</script>

<template>
  <section v-if="themeSkin === 'clone'" class="clone-feature-strip" :aria-label="t('clone.features.ariaLabel')">
    <article v-for="feature in features" :key="feature.key" :style="{ background: feature.color }">
      <component :is="feature.icon" :stroke-width="2.2" />
      <h2>{{ feature.title }}</h2>
      <p>{{ feature.text }}</p>
    </article>
  </section>
</template>

<style scoped>
.clone-feature-strip {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.85rem;
  width: min(100%, 44rem);
  margin: 1.5rem auto 0;
}

.clone-feature-strip article {
  min-width: 0;
  padding: 1rem 0.75rem;
  border: 2.5px solid #181818;
  border-radius: 1.1rem;
  box-shadow: 4px 4px 0 #181818;
  color: #181818;
  text-align: center;
  transform: rotate(-1deg);
  transition: transform 180ms ease;
}

.clone-feature-strip article:nth-child(2) {
  transform: translateY(-0.3rem) rotate(1deg);
}

.clone-feature-strip article:nth-child(3) {
  transform: rotate(-0.5deg);
}

.clone-feature-strip article:hover {
  transform: translateY(-0.35rem) rotate(0deg);
}

.clone-feature-strip :deep(svg) {
  width: 1.45rem;
  height: 1.45rem;
  margin: 0 auto 0.35rem;
}

.clone-feature-strip h2 {
  margin: 0;
  color: #181818;
  font-size: 0.92rem;
  font-weight: 900;
}

.clone-feature-strip p {
  margin: 0.15rem 0 0;
  color: #5f584d;
  font-size: 0.68rem;
  font-weight: 650;
  line-height: 1.45;
}

@media (max-width: 560px) {
  .clone-feature-strip {
    gap: 0.55rem;
  }

  .clone-feature-strip article {
    padding: 0.8rem 0.4rem;
    border-width: 2px;
    box-shadow: 3px 3px 0 #181818;
  }

  .clone-feature-strip p {
    display: none;
  }
}
</style>
