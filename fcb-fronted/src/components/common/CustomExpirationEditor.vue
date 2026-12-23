<template>
  <div
    class="custom-exp-editor"
    :class="variant === 'clone' ? 'is-clone' : isDarkMode ? 'is-dark' : 'is-light'"
  >
    <div class="custom-exp-row">
      <input
        v-model="amountText"
        class="custom-exp-amount"
        :class="amountInputClass"
        type="number"
        min="0"
        step="any"
        inputmode="decimal"
        :placeholder="t('send.expiration.customEditor.amount')"
        :aria-label="t('send.expiration.customEditor.amountAria')"
        @input="onComboInput"
      />
      <ModernSelect
        v-if="variant === 'clone'"
        class="custom-exp-unit"
        :model-value="unit"
        :options="unitOptions"
        variant="clone"
        :aria-label="t('send.expiration.customEditor.unitAria')"
        @update:model-value="onUnitChange"
      />
      <div v-else class="relative h-12 w-32 shrink-0">
        <ModernSelect
          class="h-full"
          :model-value="unit"
          :options="unitOptions"
          variant="bare"
          :aria-label="t('send.expiration.customEditor.unitAria')"
          :trigger-class="unitTriggerClass"
          @update:model-value="onUnitChange"
        />
      </div>
    </div>
    <input
      v-model="manualText"
      class="custom-exp-manual"
      :class="manualInputClass"
      type="text"
      :placeholder="t('send.expiration.customEditor.manualPlaceholder')"
      :aria-label="t('send.expiration.customEditor.manualAria')"
      @input="onManualInput"
    />
    <p v-if="invalid" class="custom-exp-error">{{ t('send.expiration.customEditor.invalid') }}</p>
  </div>
</template>

<script setup lang="ts">
import { computed, inject, isRef, onMounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import ModernSelect from '@/components/common/ModernSelect.vue'
import { parseDurationToSeconds, secondsToSaveTimeForm } from '@/utils/config-form'

type DurationUnit = 'second' | 'minute' | 'hour' | 'day' | 'week' | 'month' | 'year'

const UNIT_KEYS: DurationUnit[] = ['second', 'minute', 'hour', 'day', 'week', 'month', 'year']

const FORM_UNIT_TO_UNIT: Record<string, DurationUnit> = {
  秒: 'second',
  分: 'minute',
  时: 'hour',
  天: 'day',
  周: 'week',
  月: 'month',
  年: 'year'
}

const DEFAULT_SAVE_TIME_UNIT_MAP = {
  second: '秒',
  minute: '分钟',
  hour: '小时',
  day: '天',
  week: '周',
  month: '个月',
  year: '年'
} as const

const EN_SUFFIX: Record<DurationUnit, string> = {
  second: 's',
  minute: 'min',
  hour: 'h',
  day: 'd',
  week: 'w',
  month: 'mo',
  year: 'y'
}

const props = withDefaults(
  defineProps<{
    modelValue: string
    variant?: 'default' | 'clone'
  }>(),
  {
    variant: 'default'
  }
)

const emit = defineEmits<{
  'update:modelValue': [value: string]
}>()

const { t, locale } = useI18n()
const injectedDarkMode = inject<unknown>('isDarkMode', false)
const isDarkMode = computed(() =>
  isRef(injectedDarkMode) ? Boolean(injectedDarkMode.value) : Boolean(injectedDarkMode)
)

const amountText = ref('1')
const unit = ref<DurationUnit>('day')
const manualText = ref('')

const unitOptions = computed(() =>
  UNIT_KEYS.map((key) => ({
    value: key,
    label: t(`send.expiration.customEditor.units.${key}`)
  }))
)

const isZh = computed(() => String(locale.value).toLowerCase().startsWith('zh'))

const suffixMap = computed(() =>
  isZh.value ? DEFAULT_SAVE_TIME_UNIT_MAP : EN_SUFFIX
)

const buildText = (): string => {
  const raw = String(amountText.value ?? '').trim()
  const amount = Number(raw)
  if (!raw || !Number.isFinite(amount) || amount <= 0) return ''
  return `${raw}${suffixMap.value[unit.value]}`
}

const emitUpdate = (value: string) => {
  emit('update:modelValue', value)
}

const syncComboFromSeconds = (seconds: number) => {
  const form = secondsToSaveTimeForm(seconds)
  amountText.value = String(form.value)
  unit.value = FORM_UNIT_TO_UNIT[form.unit] ?? 'second'
}

const onComboInput = () => {
  const text = buildText()
  manualText.value = text
  emitUpdate(text)
}

const onUnitChange = (value: string | number) => {
  unit.value = String(value) as DurationUnit
  onComboInput()
}

const onManualInput = () => {
  emitUpdate(manualText.value)
  const seconds = parseDurationToSeconds(manualText.value)
  if (seconds !== null) {
    syncComboFromSeconds(seconds)
  }
}

const invalid = computed(() => {
  const text = manualText.value.trim()
  return text.length > 0 && parseDurationToSeconds(text) === null
})

watch(
  () => props.modelValue,
  (value) => {
    const next = String(value ?? '')
    if (next === manualText.value) return
    manualText.value = next
    const seconds = parseDurationToSeconds(next)
    if (seconds !== null) {
      syncComboFromSeconds(seconds)
    }
  },
  { immediate: true }
)

onMounted(() => {
  if (!manualText.value.trim()) {
    amountText.value = '1'
    unit.value = 'day'
    const text = buildText()
    manualText.value = text
    emitUpdate(text)
  }
})

const amountInputClass = computed(() => {
  if (props.variant === 'clone') return ''
  return [
    'h-12 w-28 shrink-0 rounded-2xl border px-4 text-center text-sm outline-none transition-colors',
    '[appearance:textfield] [&::-webkit-outer-spin-button]:appearance-none [&::-webkit-inner-spin-button]:appearance-none',
    isDarkMode.value
      ? 'border-zinc-800 bg-zinc-950/50 text-zinc-100 placeholder-zinc-500 focus:border-zinc-600'
      : 'border-slate-200/80 bg-white text-slate-900 placeholder-slate-400 focus:border-slate-400'
  ]
})

const manualInputClass = computed(() => {
  if (props.variant === 'clone') return ''
  return [
    'h-12 w-full rounded-2xl border px-5 text-sm outline-none transition-colors',
    isDarkMode.value
      ? 'border-zinc-800 bg-zinc-950/50 text-zinc-100 placeholder-zinc-500 focus:border-zinc-600'
      : 'border-slate-200/80 bg-white text-slate-900 placeholder-slate-400 focus:border-slate-400'
  ]
})

const unitTriggerClass = computed(() => [
  'h-full w-full rounded-2xl border px-4 text-sm font-medium outline-none transition-colors',
  isDarkMode.value
    ? 'border-zinc-800 bg-zinc-950/50 text-zinc-100 focus-visible:border-zinc-600'
    : 'border-slate-200/80 bg-white text-slate-900 focus-visible:border-slate-400'
])
</script>

<style scoped>
.custom-exp-editor {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.custom-exp-row {
  display: flex;
  align-items: center;
  gap: 10px;
}

.custom-exp-editor.is-clone .custom-exp-amount,
.custom-exp-editor.is-clone .custom-exp-manual {
  font-family: inherit;
  min-height: 46px;
  padding: 0 16px;
  border: 2.5px solid var(--clone-shadow);
  border-radius: 999px;
  background: var(--clone-bg);
  color: var(--clone-ink);
  font-size: 15px;
  font-weight: 800;
  box-shadow: 3px 3px 0 var(--clone-shadow);
  outline: none;
}

.custom-exp-editor.is-clone .custom-exp-amount::placeholder,
.custom-exp-editor.is-clone .custom-exp-manual::placeholder {
  color: var(--clone-subtle);
  font-weight: 600;
}

.custom-exp-editor.is-clone .custom-exp-amount {
  width: 96px;
  flex: none;
  text-align: center;
  -moz-appearance: textfield;
  appearance: textfield;
}

.custom-exp-editor.is-clone .custom-exp-amount::-webkit-outer-spin-button,
.custom-exp-editor.is-clone .custom-exp-amount::-webkit-inner-spin-button {
  -webkit-appearance: none;
  margin: 0;
}

.custom-exp-editor.is-clone .custom-exp-manual {
  width: 100%;
}

.custom-exp-editor.is-clone .custom-exp-unit {
  width: 112px;
}

.custom-exp-editor.is-clone .custom-exp-unit :deep(button) {
  width: 100%;
  padding-left: 14px;
  padding-right: 14px;
}

.custom-exp-error {
  margin: 0;
  font-size: 12px;
  line-height: 1.4;
}

.custom-exp-editor.is-light .custom-exp-error {
  color: #dc2626;
}

.custom-exp-editor.is-dark .custom-exp-error {
  color: #fca5a5;
}

.custom-exp-editor.is-clone .custom-exp-error {
  color: #c9184a;
  font-weight: 800;
}
</style>
