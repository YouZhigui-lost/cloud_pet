import { defineStore } from 'pinia'
import { ref } from 'vue'

import { createGuest, logout as logoutApi } from '@/api/modules/auth'
import { getMe } from '@/api/modules/users'
import { setUnauthorizedHandler } from '@/api/request'
import { CLIENT_ID } from '@/config/constants'
import { getToken, removeToken, setToken } from '@/utils/storage'

import type { User } from '@/types/models'

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string>(getToken())
  const user = ref<User | null>(null)
  const loading = ref(false)

  function clearLocal(): void {
    token.value = ''
    user.value = null
    removeToken()
  }

  /** 启动链路：有令牌则读取用户；令牌失效或不存在时创建游客。 */
  async function ensureGuest(): Promise<User> {
    if (user.value) {
      return user.value
    }
    loading.value = true
    try {
      if (token.value) {
        try {
          user.value = await getMe()
          return user.value
        } catch {
          clearLocal()
        }
      }
      const result = await createGuest({ client: CLIENT_ID })
      token.value = result.token
      setToken(result.token)
      user.value = result.user
      return result.user
    } finally {
      loading.value = false
    }
  }

  /** 刷新当前用户；未登录时返回 null。 */
  async function fetchMe(): Promise<User | null> {
    if (!token.value) {
      return null
    }
    try {
      user.value = await getMe()
      return user.value
    } catch {
      clearLocal()
      return null
    }
  }

  /** 退出登录：服务端撤销令牌后清除本地状态。 */
  async function logout(): Promise<void> {
    if (!token.value) {
      clearLocal()
      return
    }
    try {
      await logoutApi()
    } finally {
      clearLocal()
    }
  }

  // 请求层识别到 401 后清除用户态；不在此处自动重建游客，避免递归请求
  setUnauthorizedHandler(clearLocal)

  return { token, user, loading, ensureGuest, fetchMe, logout, clearLocal }
})
