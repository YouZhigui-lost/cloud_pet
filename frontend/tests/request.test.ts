import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ApiError, request, setUnauthorizedHandler } from '@/api/request'
import { STORAGE_KEYS } from '@/config/constants'

type RequestOptions = {
  url: string
  method?: string
  header: Record<string, string>
  data?: unknown
  success: (result: { data: unknown; statusCode: number }) => void
  fail: (error: Error) => void
}

let responder: (options: RequestOptions) => void
let removeStorageSync: ReturnType<typeof vi.fn>

beforeEach(() => {
  responder = () => undefined
  removeStorageSync = vi.fn()
  vi.stubGlobal('uni', {
    getStorageSync: () => 'stored-token',
    setStorageSync: vi.fn(),
    removeStorageSync,
    request: (options: RequestOptions) => responder(options),
  })
  setUnauthorizedHandler(null)
})

describe('request', () => {
  it('解包成功响应并附带令牌', async () => {
    responder = (options) => {
      expect(options.url).toMatch(/\/api\/v1\/pets$/)
      expect(options.method).toBe('GET')
      expect(options.header.Authorization).toBe('Bearer stored-token')
      options.success({
        statusCode: 200,
        data: { code: 0, message: 'ok', data: { id: 7 }, request_id: 'r-1' },
      })
    }

    const data = await request<{ id: number }>({ url: '/pets' })
    expect(data.id).toBe(7)
  })

  it('业务错误抛出带错误码的 ApiError', async () => {
    responder = (options) => {
      options.success({
        statusCode: 409,
        data: { code: 40901, message: '已经有一只宠物了', data: null, request_id: 'r-2' },
      })
    }

    await expect(request({ url: '/pets', method: 'POST' })).rejects.toMatchObject({
      name: 'ApiError',
      code: 40901,
      message: '已经有一只宠物了',
      status: 409,
    })
  })

  it('401 清除本地令牌并触发回调', async () => {
    const handler = vi.fn()
    setUnauthorizedHandler(handler)
    responder = (options) => {
      options.success({
        statusCode: 401,
        data: { code: 40100, message: '未登录或登录已失效', data: null, request_id: 'r-3' },
      })
    }

    await expect(request({ url: '/users/me' })).rejects.toBeInstanceOf(ApiError)
    expect(removeStorageSync).toHaveBeenCalledWith(STORAGE_KEYS.token)
    expect(handler).toHaveBeenCalledTimes(1)
  })

  it('不鉴权的请求不附带令牌', async () => {
    responder = (options) => {
      expect(options.header.Authorization).toBeUndefined()
      options.success({
        statusCode: 200,
        data: { code: 0, message: 'ok', data: { status: 'ok' }, request_id: 'r-4' },
      })
    }

    const data = await request<{ status: string }>({ url: '/health', auth: false })
    expect(data.status).toBe('ok')
  })

  it('网络失败时抛出连接失败错误', async () => {
    responder = (options) => {
      options.fail(new Error('offline'))
    }

    await expect(request({ url: '/health' })).rejects.toMatchObject({
      name: 'ApiError',
      code: -1,
      message: '连接失败',
    })
  })
})
