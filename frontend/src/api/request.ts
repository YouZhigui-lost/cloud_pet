import { API_BASE_URL } from '@/config/env'
import { getToken, removeToken } from '@/utils/storage'

import type { ApiResponse } from '@/types/api'

/** 业务错误：携带后端错误码、HTTP 状态码与错误数据。 */
export class ApiError extends Error {
  readonly code: number
  readonly status: number
  readonly data: unknown

  constructor(code: number, message: string, data: unknown = null, status = 0) {
    super(message)
    this.name = 'ApiError'
    this.code = code
    this.data = data
    this.status = status
  }
}

export interface RequestOptions {
  url: string
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE'
  data?: unknown
  /** 默认附带令牌；健康检查等接口传 false。 */
  auth?: boolean
}

type UnauthorizedHandler = () => void

let unauthorizedHandler: UnauthorizedHandler | null = null

/** 注册 401 处理回调（由 auth store 清除用户态，避免请求层依赖 store）。 */
export function setUnauthorizedHandler(handler: UnauthorizedHandler | null): void {
  unauthorizedHandler = handler
}

/** 统一请求封装：前缀、令牌、响应解包与错误码映射。 */
export function request<T>(options: RequestOptions): Promise<T> {
  return new Promise<T>((resolve, reject) => {
    const header: Record<string, string> = { 'Content-Type': 'application/json' }
    if (options.auth !== false) {
      const token = getToken()
      if (token) {
        header.Authorization = `Bearer ${token}`
      }
    }

    uni.request({
      url: `${API_BASE_URL}${options.url}`,
      method: options.method ?? 'GET',
      data: options.data as UniApp.RequestOptions['data'],
      header,
      success: (result) => {
        const body = result.data as ApiResponse<T> | undefined
        if (!body || typeof body !== 'object' || !('code' in body)) {
          reject(new ApiError(-1, '响应格式不正确', result.data, result.statusCode))
          return
        }
        if (body.code === 0) {
          resolve(body.data as T)
          return
        }
        if (body.code === 40100) {
          removeToken()
          unauthorizedHandler?.()
        }
        reject(new ApiError(body.code, body.message, body.data, result.statusCode))
      },
      fail: (error) => {
        reject(new ApiError(-1, '连接失败', error))
      },
    })
  })
}

export function get<T>(url: string, options: Partial<RequestOptions> = {}): Promise<T> {
  return request<T>({ ...options, url, method: 'GET' })
}

export function post<T>(
  url: string,
  data?: unknown,
  options: Partial<RequestOptions> = {},
): Promise<T> {
  return request<T>({ ...options, url, data, method: 'POST' })
}

export function put<T>(
  url: string,
  data?: unknown,
  options: Partial<RequestOptions> = {},
): Promise<T> {
  return request<T>({ ...options, url, data, method: 'PUT' })
}
