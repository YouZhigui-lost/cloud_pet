import { fileURLToPath, URL } from 'node:url'

import uni from '@dcloudio/vite-plugin-uni'
import { defineConfig } from 'vitest/config'

export default defineConfig({
  // Vitest 只跑纯逻辑测试，不需要 uni 编译插件
  plugins: process.env.VITEST ? [] : [uni()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  test: {
    environment: 'node',
    globals: true,
    include: ['tests/**/*.test.ts'],
    clearMocks: true,
  },
})
