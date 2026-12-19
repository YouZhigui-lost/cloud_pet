import { createSSRApp } from 'vue'

import { pinia } from '@/stores'
import App from './App.vue'

import './styles/global.scss'

export function createApp() {
  const app = createSSRApp(App)
  app.use(pinia)
  return { app }
}
