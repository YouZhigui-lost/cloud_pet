import { STORAGE_KEYS } from '@/config/constants'

/** uni 本地存储的 JSON 封装；同步 API 在 H5 与小程序的用法一致。 */
export function readString(key: string): string {
  try {
    return String(uni.getStorageSync(key) || '')
  } catch {
    return ''
  }
}

export function writeString(key: string, value: string): void {
  uni.setStorageSync(key, value)
}

export function removeKey(key: string): void {
  uni.removeStorageSync(key)
}

export function readJson<T>(key: string, fallback: T): T {
  const raw = readString(key)
  if (!raw) {
    return fallback
  }
  try {
    return JSON.parse(raw) as T
  } catch {
    return fallback
  }
}

export function writeJson<T>(key: string, value: T): void {
  writeString(key, JSON.stringify(value))
}

export function getToken(): string {
  return readString(STORAGE_KEYS.token)
}

export function setToken(token: string): void {
  writeString(STORAGE_KEYS.token, token)
}

export function removeToken(): void {
  removeKey(STORAGE_KEYS.token)
}
