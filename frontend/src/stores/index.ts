import { createPinia } from 'pinia'

/** 应用级 Pinia 实例；main.ts 注册它，测试中可用 setActivePinia 覆盖。 */
export const pinia = createPinia()
