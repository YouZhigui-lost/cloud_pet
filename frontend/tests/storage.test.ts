import { beforeEach, describe, expect, it, vi } from 'vitest'

import { STORAGE_KEYS } from '@/config/constants'
import {
  getToken,
  readJson,
  readString,
  removeToken,
  setToken,
  writeJson,
  writeString,
} from '@/utils/storage'

let store: Record<string, string>
let getStorageSync: ReturnType<typeof vi.fn>
let setStorageSync: ReturnType<typeof vi.fn>
let removeStorageSync: ReturnType<typeof vi.fn>

beforeEach(() => {
  store = {}
  getStorageSync = vi.fn((key: string) => store[key] ?? '')
  setStorageSync = vi.fn((key: string, value: string) => {
    store[key] = value
  })
  removeStorageSync = vi.fn((key: string) => {
    delete store[key]
  })
  vi.stubGlobal('uni', { getStorageSync, setStorageSync, removeStorageSync })
})

describe('storage', () => {
  it('读写并删除令牌', () => {
    expect(getToken()).toBe('')
    setToken('abc.def')
    expect(getToken()).toBe('abc.def')
    expect(setStorageSync).toHaveBeenCalledWith(STORAGE_KEYS.token, 'abc.def')
    removeToken()
    expect(getToken()).toBe('')
    expect(removeStorageSync).toHaveBeenCalledWith(STORAGE_KEYS.token)
  })

  it('JSON 数据可往返读写', () => {
    writeJson('profile', { nickname: '豆豆', level: 2 })
    expect(readJson('profile', { nickname: '', level: 0 })).toEqual({
      nickname: '豆豆',
      level: 2,
    })
  })

  it('损坏的 JSON 返回默认值', () => {
    writeString('broken', '{not-json')
    expect(readJson('broken', ['fallback'])).toEqual(['fallback'])
  })

  it('读取异常时返回空字符串', () => {
    getStorageSync.mockImplementationOnce(() => {
      throw new Error('denied')
    })
    expect(readString('any')).toBe('')
  })
})
