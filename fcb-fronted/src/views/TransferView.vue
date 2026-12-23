<template>
  <CloneTransferView v-if="isCloneSkin" />
  <RetrievewFileView v-else-if="isRetrieve" />
  <SendFileView v-else />
</template>

<script setup lang="ts">
import { computed, inject } from 'vue'
import type { Ref } from 'vue'
import { useRoute } from 'vue-router'
import CloneTransferView from './CloneTransferView.vue'
import RetrievewFileView from './RetrievewFileView.vue'
import SendFileView from './SendFileView.vue'
import { ROUTES } from '@/constants'
import { THEME_SKINS } from '@/constants'
import type { ThemeSkin } from '@/types'

const route = useRoute()
const themeSkin = inject<Ref<ThemeSkin>>('themeSkin')
const isCloneSkin = computed(() => themeSkin?.value === THEME_SKINS.CLONE)
const isRetrieve = computed(() => route.path === ROUTES.HOME)
</script>
