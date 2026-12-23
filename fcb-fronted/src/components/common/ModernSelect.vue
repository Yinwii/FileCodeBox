<template>
  <div :class="rootClass">
    <button
      ref="triggerRef"
      type="button"
      role="combobox"
      aria-haspopup="listbox"
      :aria-expanded="isOpen"
      :aria-label="ariaLabel"
      :disabled="disabled"
      :class="triggerClasses"
      :style="triggerStyle"
      @click="toggle"
      @keydown="onTriggerKeydown"
    >
      <span class="min-w-0 flex-1 truncate" :class="[!selectedOption ? 'opacity-60' : '']">
        {{ selectedLabel }}
      </span>
      <ChevronDownIcon
        class="h-4 w-4 shrink-0 opacity-60 transition-transform duration-200"
        :class="{ 'rotate-180': isOpen }"
      />
    </button>

    <Teleport to="body">
      <Transition name="modern-select-pop">
        <div
          v-if="isOpen"
          ref="menuRef"
          role="listbox"
          tabindex="-1"
          class="modern-select-menu fixed z-[9999] overflow-y-auto rounded-xl border p-1.5 outline-none"
          :class="[
            isDarkMode
              ? 'border-white/10 bg-zinc-900/95 text-zinc-100 shadow-2xl shadow-black/50 backdrop-blur-xl'
              : 'border-zinc-200/80 bg-white/95 text-zinc-900 shadow-xl shadow-zinc-900/15 backdrop-blur-xl'
          ]"
          :style="menuStyle"
          @keydown="onMenuKeydown"
        >
          <button
            v-for="(option, index) in options"
            :key="String(option.value)"
            type="button"
            role="option"
            :aria-selected="isSelected(option)"
            :disabled="option.disabled"
            class="flex w-full items-center justify-between gap-2 rounded-lg px-3 py-2 text-left text-sm transition-colors duration-100 disabled:cursor-not-allowed disabled:opacity-40"
            :class="optionClass(option, index)"
            @mouseenter="activeIndex = index"
            @click="selectOption(option)"
          >
            <span class="min-w-0 flex-1 truncate">{{ option.label }}</span>
            <CheckIcon
              v-if="isSelected(option)"
              class="h-4 w-4 shrink-0"
              :class="optionCheckClass(option)"
            />
          </button>
          <div
            v-if="options.length === 0"
            class="px-3 py-2 text-sm"
            :class="isDarkMode ? 'text-zinc-500' : 'text-zinc-400'"
          >
            {{ placeholder }}
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { computed, inject, isRef, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { CheckIcon, ChevronDownIcon } from 'lucide-vue-next'

interface ModernSelectOption {
  label: string
  value: string | number
  disabled?: boolean
}

const props = withDefaults(
  defineProps<{
    modelValue: string | number | null | undefined
    options: ModernSelectOption[]
    placeholder?: string
    disabled?: boolean
    ariaLabel?: string
    variant?: 'default' | 'clone' | 'bare'
    triggerClass?: string | string[] | Record<string, boolean>
  }>(),
  {
    placeholder: '',
    disabled: false,
    ariaLabel: '',
    variant: 'default',
    triggerClass: ''
  }
)

const emit = defineEmits<{
  'update:modelValue': [value: string | number]
  change: [value: string | number]
}>()

const injectedDarkMode = inject<unknown>('isDarkMode', false)
const isDarkMode = computed(() =>
  isRef(injectedDarkMode) ? Boolean(injectedDarkMode.value) : Boolean(injectedDarkMode)
)

const triggerRef = ref<HTMLButtonElement | null>(null)
const menuRef = ref<HTMLDivElement | null>(null)
const isOpen = ref(false)
const activeIndex = ref(-1)
const menuStyle = ref<Record<string, string>>({})

const selectedOption = computed(
  () => props.options.find((option) => option.value === props.modelValue) ?? null
)
const selectedLabel = computed(() => selectedOption.value?.label ?? props.placeholder)

const rootClass = computed(() => {
  if (props.variant === 'clone') return 'modern-select-root inline-block'
  if (props.variant === 'bare') return 'modern-select-root'
  return 'modern-select-root relative'
})

const triggerClasses = computed(() => {
  if (props.variant === 'bare') {
    return [
      'flex w-full cursor-pointer items-center justify-between gap-1.5 text-left outline-none transition-all duration-200 disabled:cursor-not-allowed disabled:opacity-60',
      props.triggerClass
    ]
  }

  if (props.variant === 'clone') {
    return [
      'inline-flex min-h-[46px] cursor-pointer items-center justify-between gap-2 rounded-full border-[2.5px] px-4 py-2 text-base font-extrabold transition-transform active:translate-y-[1px] disabled:cursor-not-allowed disabled:opacity-60',
      props.triggerClass
    ]
  }

  return [
    'flex min-h-[42px] w-full items-center justify-between gap-2 rounded-xl border px-3.5 py-2 text-left text-sm shadow-sm outline-none transition-all duration-200 focus-visible:ring-2 disabled:cursor-not-allowed disabled:opacity-60',
    isDarkMode.value
      ? 'border-white/10 bg-zinc-950/45 text-zinc-100 hover:border-white/20 hover:bg-zinc-900/60 focus-visible:border-zinc-500 focus-visible:ring-zinc-500/30'
      : 'border-zinc-200/80 bg-white/80 text-zinc-950 hover:border-zinc-300 hover:bg-white focus-visible:border-zinc-400 focus-visible:ring-zinc-500/20',
    isOpen.value
      ? isDarkMode.value
        ? 'border-zinc-500 ring-2 ring-zinc-500/30'
        : 'border-zinc-400 ring-2 ring-zinc-500/20'
      : '',
    props.triggerClass
  ]
})

const triggerStyle = computed(() => {
  if (props.variant !== 'clone') return undefined
  return {
    borderColor: 'var(--clone-shadow, #22252d)',
    color: 'var(--clone-shadow, #22252d)',
    backgroundColor: 'var(--clone-mint, #c9f2df)',
    boxShadow: '3px 3px 0 var(--clone-shadow, #22252d)'
  }
})

const isSelected = (option: ModernSelectOption) => option.value === props.modelValue

const isCloneVariant = computed(() => props.variant === 'clone')

const optionClass = (option: ModernSelectOption, index: number) => {
  if (isSelected(option)) {
    if (isCloneVariant.value) return 'bg-[#2ec4b6] font-medium text-[#22252d]'
    return isDarkMode.value
      ? 'bg-zinc-700/80 font-medium text-white'
      : 'bg-zinc-100 font-medium text-zinc-950'
  }
  if (activeIndex.value === index) {
    if (isCloneVariant.value) {
      return isDarkMode.value
        ? 'bg-[#2ec4b6]/25 text-zinc-50'
        : 'bg-[#2ec4b6]/20 text-[#22252d]'
    }
    return isDarkMode.value ? 'bg-zinc-600/70 text-zinc-50' : 'bg-zinc-200/80 text-zinc-950'
  }
  return isDarkMode.value ? 'text-zinc-300' : 'text-zinc-700'
}

const optionCheckClass = (option: ModernSelectOption) => {
  if (isCloneVariant.value && isSelected(option)) return 'text-[#22252d]'
  return isDarkMode.value ? 'text-zinc-100' : 'text-zinc-900'
}

const updatePosition = () => {
  const trigger = triggerRef.value
  if (!trigger) return
  const rect = trigger.getBoundingClientRect()
  const gap = 6
  const width = Math.min(Math.max(rect.width, 160), window.innerWidth - 16)
  const left = Math.min(Math.max(8, rect.left), window.innerWidth - width - 8)
  const estimatedHeight = Math.min(props.options.length * 38 + 14, 300)
  const spaceBelow = window.innerHeight - rect.bottom - gap - 8
  const spaceAbove = rect.top - gap - 8
  const openUp = spaceBelow < estimatedHeight && spaceAbove > spaceBelow
  const maxHeight = Math.max(120, Math.min(300, openUp ? spaceAbove : spaceBelow))

  const style: Record<string, string> = {
    left: `${left}px`,
    width: `${width}px`,
    maxHeight: `${maxHeight}px`
  }
  if (openUp) {
    style.bottom = `${window.innerHeight - rect.top + gap}px`
  } else {
    style.top = `${rect.bottom + gap}px`
  }
  menuStyle.value = style
}

const focusActiveOption = () => {
  const menu = menuRef.value
  if (!menu) return
  const buttons = menu.querySelectorAll<HTMLButtonElement>('button[role="option"]:not(:disabled)')
  buttons[activeIndex.value]?.scrollIntoView({ block: 'nearest' })
}

const openMenu = async () => {
  if (props.disabled || isOpen.value) return
  const selectedIndex = props.options.findIndex((option) => option.value === props.modelValue)
  activeIndex.value = selectedIndex >= 0 ? selectedIndex : props.options.findIndex((o) => !o.disabled)
  isOpen.value = true
  await nextTick()
  updatePosition()
  menuRef.value?.focus()
}

const closeMenu = (restoreFocus = false) => {
  if (!isOpen.value) return
  isOpen.value = false
  if (restoreFocus) {
    triggerRef.value?.focus()
  }
}

const toggle = () => {
  if (isOpen.value) {
    closeMenu(false)
    return
  }
  void openMenu()
}

const selectOption = (option: ModernSelectOption) => {
  if (option.disabled) return
  emit('update:modelValue', option.value)
  emit('change', option.value)
  closeMenu(true)
}

const moveActive = (step: number) => {
  if (props.options.length === 0) return
  let next = activeIndex.value
  for (let i = 0; i < props.options.length; i += 1) {
    next = (next + step + props.options.length) % props.options.length
    if (!props.options[next]?.disabled) {
      activeIndex.value = next
      return
    }
  }
}

const onTriggerKeydown = (event: KeyboardEvent) => {
  if (props.disabled) return
  if (event.key === 'ArrowDown' || event.key === 'ArrowUp' || event.key === 'Enter' || event.key === ' ') {
    event.preventDefault()
    if (!isOpen.value) {
      void openMenu()
    }
  }
}

const onMenuKeydown = (event: KeyboardEvent) => {
  switch (event.key) {
    case 'ArrowDown':
      event.preventDefault()
      moveActive(1)
      focusActiveOption()
      break
    case 'ArrowUp':
      event.preventDefault()
      moveActive(-1)
      focusActiveOption()
      break
    case 'Home':
      event.preventDefault()
      activeIndex.value = 0
      moveActive(0)
      focusActiveOption()
      break
    case 'End':
      event.preventDefault()
      activeIndex.value = props.options.length - 1
      moveActive(0)
      focusActiveOption()
      break
    case 'Enter':
    case ' ':
      event.preventDefault()
      if (activeIndex.value >= 0 && props.options[activeIndex.value]) {
        selectOption(props.options[activeIndex.value])
      }
      break
    case 'Escape':
      event.preventDefault()
      closeMenu(true)
      break
    case 'Tab':
      closeMenu(false)
      break
    default:
      break
  }
}

const onDocumentPointerDown = (event: PointerEvent) => {
  if (!isOpen.value) return
  const target = event.target as Node | null
  if (target && (triggerRef.value?.contains(target) || menuRef.value?.contains(target))) {
    return
  }
  closeMenu(false)
}

const onWindowChange = () => {
  if (isOpen.value) updatePosition()
}

watch(
  () => props.modelValue,
  () => {
    if (isOpen.value && activeIndex.value < 0) {
      activeIndex.value = props.options.findIndex((option) => option.value === props.modelValue)
    }
  }
)

onMounted(() => {
  document.addEventListener('pointerdown', onDocumentPointerDown, true)
  window.addEventListener('resize', onWindowChange)
  window.addEventListener('scroll', onWindowChange, true)
})

onBeforeUnmount(() => {
  document.removeEventListener('pointerdown', onDocumentPointerDown, true)
  window.removeEventListener('resize', onWindowChange)
  window.removeEventListener('scroll', onWindowChange, true)
})
</script>

<style scoped>
.modern-select-pop-enter-active,
.modern-select-pop-leave-active {
  transition:
    opacity 0.14s ease,
    transform 0.14s ease;
}

.modern-select-pop-enter-from,
.modern-select-pop-leave-to {
  opacity: 0;
  transform: translateY(-4px) scale(0.985);
}
</style>
