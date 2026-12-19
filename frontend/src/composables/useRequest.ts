import { ref } from 'vue'

/** 统一的 loading / error 状态封装，供页面调用 store 时复用。 */
export function useRequest() {
  const loading = ref(false)
  const error = ref('')

  async function run<T>(action: () => Promise<T>): Promise<T | null> {
    loading.value = true
    error.value = ''
    try {
      return await action()
    } catch (cause) {
      error.value = cause instanceof Error ? cause.message : '连接失败'
      return null
    } finally {
      loading.value = false
    }
  }

  return { loading, error, run }
}
