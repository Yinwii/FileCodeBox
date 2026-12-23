import { gcm } from '@noble/ciphers/aes'
import { buildRetrieveUrl } from '@/utils/share-url'

export const ENCRYPTED_FILE_SUFFIX = '.fcbenc'
export const ENCRYPTED_TEXT_PREFIX = '~FCBENC1:'
const MAGIC = new Uint8Array([0x46, 0x43, 0x42, 0x45, 0x4e, 0x43, 0x31, 0x00])
const IV_LENGTH = 12
const KEY_STORAGE = 'fcbEncryptKeys'

const toBase64Url = (bytes: Uint8Array): string => {
  let binary = ''
  const chunk = 0x8000
  for (let offset = 0; offset < bytes.length; offset += chunk) {
    binary += String.fromCharCode(...bytes.subarray(offset, offset + chunk))
  }
  return btoa(binary).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '')
}

const fromBase64Url = (value: string): Uint8Array => {
  const normalized = value.replace(/-/g, '+').replace(/_/g, '/')
  const padded = normalized + '='.repeat((4 - (normalized.length % 4)) % 4)
  const binary = atob(padded)
  const bytes = new Uint8Array(binary.length)
  for (let index = 0; index < binary.length; index++) {
    bytes[index] = binary.charCodeAt(index)
  }
  return bytes
}

const decodeKey = (key: string): Uint8Array => {
  const raw = fromBase64Url(key)
  if (raw.length !== 32) throw new Error('invalid encryption key')
  return raw
}

export const generateEncryptKey = (): string =>
  toBase64Url(crypto.getRandomValues(new Uint8Array(32)))

export const encryptBytes = (data: Uint8Array, key: string): Uint8Array => {
  const iv = crypto.getRandomValues(new Uint8Array(IV_LENGTH))
  const cipher = gcm(decodeKey(key), iv).encrypt(data)
  const output = new Uint8Array(MAGIC.length + IV_LENGTH + cipher.length)
  output.set(MAGIC, 0)
  output.set(iv, MAGIC.length)
  output.set(cipher, MAGIC.length + IV_LENGTH)
  return output
}

export const isEncryptedBytes = (payload: Uint8Array): boolean => {
  if (payload.length < MAGIC.length + IV_LENGTH + 16) return false
  return MAGIC.every((byte, index) => payload[index] === byte)
}

export const decryptBytes = (payload: Uint8Array, key: string): Uint8Array => {
  if (!isEncryptedBytes(payload)) throw new Error('payload is not encrypted')
  const iv = payload.slice(MAGIC.length, MAGIC.length + IV_LENGTH)
  const cipher = payload.slice(MAGIC.length + IV_LENGTH)
  return gcm(decodeKey(key), iv).decrypt(cipher)
}

export const encryptText = (text: string, key: string): string =>
  ENCRYPTED_TEXT_PREFIX + toBase64Url(encryptBytes(new TextEncoder().encode(text), key))

export const isEncryptedText = (value?: string | null): boolean =>
  typeof value === 'string' && value.startsWith(ENCRYPTED_TEXT_PREFIX)

export const decryptText = (payload: string, key: string): string => {
  if (!isEncryptedText(payload)) throw new Error('content is not encrypted')
  const bytes = decryptBytes(
    fromBase64Url(payload.slice(ENCRYPTED_TEXT_PREFIX.length)),
    key
  )
  return new TextDecoder().decode(bytes)
}

export const isEncryptedFileName = (name: string): boolean =>
  name.endsWith(ENCRYPTED_FILE_SUFFIX)

export const stripEncryptedFileSuffix = (name: string): string =>
  isEncryptedFileName(name) ? name.slice(0, -ENCRYPTED_FILE_SUFFIX.length) : name

export const rememberEncryptKey = (code: string, key: string): void => {
  try {
    const raw = localStorage.getItem(KEY_STORAGE)
    const map = raw ? (JSON.parse(raw) as Record<string, string>) : {}
    map[code] = key
    localStorage.setItem(KEY_STORAGE, JSON.stringify(map))
  } catch {
    // 本地存储不可用时只保留当前页面结果
  }
}

export const readEncryptKey = (code: string): string => {
  try {
    const raw = localStorage.getItem(KEY_STORAGE)
    if (!raw) return ''
    const map = JSON.parse(raw) as Record<string, string>
    return map[code] || ''
  } catch {
    return ''
  }
}

export const buildEncryptedShareLink = (code: string, key: string): string => {
  const base = buildRetrieveUrl(code)
  return key ? `${base}&key=${encodeURIComponent(key)}` : base
}

export const readKeyFromHashQuery = (): string => {
  try {
    const hash = window.location.hash || ''
    const queryIndex = hash.indexOf('?')
    if (queryIndex === -1) return ''
    const params = new URLSearchParams(hash.slice(queryIndex + 1))
    return params.get('key') || ''
  } catch {
    return ''
  }
}
