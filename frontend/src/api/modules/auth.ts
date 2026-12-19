import { post } from '@/api/request'

import type { AuthResult } from '@/types/models'

export interface GuestPayload {
  signup_channel?: string | null
  client?: string | null
}

/** 创建游客账号；请求体可为空。 */
export function createGuest(payload: GuestPayload = {}): Promise<AuthResult> {
  return post<AuthResult>('/auth/guest', payload, { auth: false })
}

/** 退出登录：服务端撤销当前令牌。 */
export function logout(): Promise<{ revoked: boolean }> {
  return post<{ revoked: boolean }>('/auth/logout', {})
}
