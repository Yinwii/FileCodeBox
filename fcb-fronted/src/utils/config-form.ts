import type { ConfigState } from '@/types'

export type FileSizeUnit = 'KB' | 'MB' | 'GB'
export type SaveTimeUnit = '秒' | '分' | '时' | '天' | '周' | '月' | '年' | '永久' | '自定义'

export type FileSizeForm = {
  value: number
  unit: FileSizeUnit
}

export type SaveTimeForm = {
  value: number
  unit: SaveTimeUnit
  customText?: string
}

const FILE_SIZE_UNITS: Record<FileSizeUnit, number> = {
  KB: 1024,
  MB: 1024 * 1024,
  GB: 1024 * 1024 * 1024
}

// 月按 30 天、年按 365 天计，与后端 get_expire_info 保持一致
const SAVE_TIME_UNITS: Record<Exclude<SaveTimeUnit, '永久' | '自定义'>, number> = {
  秒: 1,
  分: 60,
  时: 3600,
  天: 86400,
  周: 7 * 86400,
  月: 30 * 86400,
  年: 365 * 86400
}

const DURATION_UNIT_PATTERNS: Array<[RegExp, number]> = [
  [/^(?:年|years?|yrs?|y)$/i, 365 * 86400],
  [/^(?:个月|月|months?|mos?|mo)$/i, 30 * 86400],
  [/^(?:周|星期|weeks?|wks?|w)$/i, 7 * 86400],
  [/^(?:天|日|days?|d)$/i, 86400],
  [/^(?:小时|时|hours?|hrs?|h)$/i, 3600],
  [/^(?:分钟|分|minutes?|mins?|m)$/i, 60],
  [/^(?:秒钟?|秒|seconds?|secs?|s)$/i, 1]
]

export function bytesToFileSizeForm(bytes: number): FileSizeForm {
  if (bytes >= FILE_SIZE_UNITS.GB) {
    return {
      value: Math.round(bytes / FILE_SIZE_UNITS.GB),
      unit: 'GB'
    }
  }

  if (bytes >= FILE_SIZE_UNITS.MB) {
    return {
      value: Math.round(bytes / FILE_SIZE_UNITS.MB),
      unit: 'MB'
    }
  }

  return {
    value: Math.round(bytes / FILE_SIZE_UNITS.KB),
    unit: 'KB'
  }
}

export function fileSizeFormToBytes(value: number, unit: FileSizeUnit): number {
  return value * FILE_SIZE_UNITS[unit]
}

export function secondsToSaveTimeForm(seconds: number): SaveTimeForm {
  if (!Number.isFinite(seconds) || seconds <= 0) {
    return {
      value: 0,
      unit: '永久'
    }
  }

  const orderedUnits: Array<[Exclude<SaveTimeUnit, '永久' | '自定义'>, number]> = [
    ['年', SAVE_TIME_UNITS.年],
    ['月', SAVE_TIME_UNITS.月],
    ['周', SAVE_TIME_UNITS.周],
    ['天', SAVE_TIME_UNITS.天],
    ['时', SAVE_TIME_UNITS.时],
    ['分', SAVE_TIME_UNITS.分],
    ['秒', SAVE_TIME_UNITS.秒]
  ]
  for (const [unit, factor] of orderedUnits) {
    if (seconds % factor === 0) {
      return {
        value: seconds / factor,
        unit
      }
    }
  }

  return {
    value: seconds,
    unit: '秒'
  }
}

/**
 * 解析自定义时长文本（如 "3天"、"2周"、"6个月"、"1.5天"、"1天12小时"、"90分钟"），
 * 返回秒数；纯数字按秒处理；格式无法识别时返回 null。
 */
export function parseDurationToSeconds(input: string): number | null {
  const text = String(input ?? '').trim()
  if (!text) return null

  const tokenPattern = /(\d+(?:\.\d+)?)\s*([^\d\s.]+)?/g
  let total = 0
  let consumed = ''
  let matched = false
  let token: RegExpExecArray | null

  while ((token = tokenPattern.exec(text)) !== null) {
    consumed += token[0]
    const amount = Number(token[1])
    if (!Number.isFinite(amount) || amount <= 0) return null

    const rawUnit = (token[2] || '').trim()
    if (!rawUnit) {
      total += amount
      matched = true
      continue
    }

    const unit = DURATION_UNIT_PATTERNS.find(([pattern]) => pattern.test(rawUnit))
    if (!unit) return null
    total += amount * unit[1]
    matched = true
  }

  if (!matched) return null
  if (text.replace(/\s+/g, '') !== consumed.replace(/\s+/g, '')) return null

  const seconds = Math.floor(total)
  return seconds > 0 ? seconds : null
}

export function saveTimeFormToSeconds(
  value: number,
  unit: SaveTimeUnit,
  customText = ''
): number {
  if (unit === '永久') return 0
  if (unit === '自定义') return parseDurationToSeconds(customText) ?? Number.NaN
  if (!Number.isFinite(value) || value < 0) return Number.NaN
  if (value === 0) return 0
  return value * SAVE_TIME_UNITS[unit]
}

export function buildConfigSubmitPayload(
  config: ConfigState,
  fileSize: FileSizeForm,
  saveTime: SaveTimeForm
): ConfigState {
  return {
    ...config,
    upload_size: fileSizeFormToBytes(fileSize.value, fileSize.unit),
    max_save_seconds: saveTimeFormToSeconds(saveTime.value, saveTime.unit, saveTime.customText)
  }
}
