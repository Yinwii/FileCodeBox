<template>
  <div class="flex flex-col space-y-3">
    <label :class="['text-sm font-medium', isDarkMode ? 'text-zinc-300' : 'text-slate-700']">
      {{ t('send.expiration.label') }}
    </label>
    <template v-if="expirationMethod === 'custom'">
      <div class="flex flex-col space-y-3">
        <div
          :class="[
            'relative h-12 rounded-2xl border shadow-sm transition-all duration-300',
            isDarkMode ? 'bg-zinc-950/50 border-zinc-800' : 'bg-white border-slate-200/80'
          ]"
        >
          <ModernSelect
            :model-value="expirationMethod"
            :options="options"
            variant="bare"
            class="h-full w-full"
            :aria-label="t('send.expiration.label')"
            :trigger-class="[
              'h-full w-full px-5 rounded-2xl',
              isDarkMode ? 'text-zinc-100' : 'text-slate-900'
            ]"
            @update:model-value="updateMethod"
          />
        </div>
        <CustomExpirationEditor
          :model-value="expirationValue"
          variant="default"
          @update:model-value="updateValueFromEditor"
        />
      </div>
    </template>
    <div v-else class="relative flex-grow group">
      <div
        :class="[
          'relative h-12 rounded-2xl border transition-all duration-300 shadow-sm',
          isDarkMode
            ? 'bg-zinc-950/50 border-zinc-800 group-hover:border-zinc-700 group-hover:shadow-lg group-hover:shadow-zinc-950/20'
            : 'bg-white border-slate-200/80 group-hover:border-slate-300 group-hover:shadow-md group-hover:shadow-slate-200/50'
        ]"
      >
        <template v-if="expirationMethod !== 'forever'">
          <input
            :value="expirationValue"
            @input="updateValue"
            type="number"
            :placeholder="getPlaceholder()"
            min="1"
            :class="[
              'w-full h-full px-5 pr-32 rounded-2xl placeholder-gray-400 transition-all duration-300',
              'focus:outline-none focus:ring-2 focus:ring-offset-0',
              '[appearance:textfield] [&::-webkit-outer-spin-button]:appearance-none [&::-webkit-inner-spin-button]:appearance-none',
              'bg-transparent',
              isDarkMode
                ? 'text-zinc-100 focus:ring-white/10 placeholder-zinc-500'
                : 'text-slate-900 focus:ring-zinc-950/10 placeholder-slate-400'
            ]"
          />
          <div
            class="absolute right-28 top-0 h-full flex flex-col border-l"
            :class="[isDarkMode ? 'border-zinc-800' : 'border-slate-200']"
          >
            <button
              type="button"
              @click="incrementValue(1)"
              class="flex-1 px-2 flex items-center justify-center transition-all duration-200"
              :class="[
                isDarkMode
                  ? 'hover:bg-zinc-800 text-zinc-400 hover:text-zinc-200'
                  : 'hover:bg-slate-50 text-slate-500 hover:text-slate-700'
              ]"
            >
              <svg class="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  stroke-width="2"
                  d="M5 15l7-7 7 7"
                />
              </svg>
            </button>
            <button
              type="button"
              @click="incrementValue(-1)"
              class="flex-1 px-2 flex items-center justify-center transition-all duration-200"
              :class="[
                isDarkMode
                  ? 'hover:bg-zinc-800 text-zinc-400 hover:text-zinc-200'
                  : 'hover:bg-slate-50 text-slate-500 hover:text-slate-700'
              ]"
            >
              <svg class="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  stroke-width="2"
                  d="M19 9l-7 7-7-7"
                />
              </svg>
            </button>
          </div>
        </template>
        <ModernSelect
          :model-value="expirationMethod"
          :options="options"
          variant="bare"
          :aria-label="t('send.expiration.label')"
          :class="[
            'absolute right-0 top-0 h-full',
            expirationMethod === 'forever' ? 'w-full' : 'w-28'
          ]"
          :trigger-class="[
            'h-full focus:outline-none focus-visible:ring-2 focus-visible:ring-offset-0',
            expirationMethod === 'forever' ? 'px-5 rounded-2xl' : 'pl-4 pr-9 border-l rounded-r-2xl',
            isDarkMode
              ? 'text-zinc-100 border-zinc-800 focus-visible:ring-white/10 bg-zinc-950/50'
              : 'text-slate-900 border-slate-200 focus-visible:ring-zinc-950/10 bg-white'
          ]"
          @update:model-value="updateMethod"
        />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { inject } from 'vue'
import { useI18n } from 'vue-i18n'
import ModernSelect from '@/components/common/ModernSelect.vue'
import CustomExpirationEditor from '@/components/common/CustomExpirationEditor.vue'

const { t } = useI18n()

interface Props {
  expirationMethod: string
  expirationValue: string
  options: Array<{
    label: string
    value: string
  }>
}

interface Emits {
  'update:expirationMethod': [value: string]
  'update:expirationValue': [value: string]
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()
const isDarkMode = inject('isDarkMode')

const updateMethod = (value: string | number) => {
  emit('update:expirationMethod', String(value))
}

const updateValue = (event: Event) => {
  const target = event.target as HTMLInputElement
  emit('update:expirationValue', target.value)
}

const updateValueFromEditor = (value: string) => {
  emit('update:expirationValue', value)
}

const incrementValue = (delta: number) => {
  const currentValue = parseInt(props.expirationValue) || 0
  const newValue = Math.max(1, currentValue + delta)
  emit('update:expirationValue', newValue.toString())
}

const getPlaceholder = () => {
  switch (props.expirationMethod) {
    case 'count':
      return t('send.expiration.placeholders.count')
    case 'minute':
      return t('send.expiration.placeholders.minutes')
    case 'hour':
      return t('send.expiration.placeholders.hours')
    case 'day':
      return t('send.expiration.placeholders.days')
    case 'week':
      return t('send.expiration.placeholders.weeks')
    case 'month':
      return t('send.expiration.placeholders.months')
    case 'year':
      return t('send.expiration.placeholders.years')
    case 'custom':
      return t('send.expiration.placeholders.custom')
    default:
      return t('send.expiration.placeholders.default')
  }
}
</script>
