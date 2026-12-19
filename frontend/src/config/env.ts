/** 环境变量：只放本地地址与来源参数，不含任何密钥。 */
export const API_BASE_URL: string =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1'

export const SHARE_SOURCE_PARAM: string = import.meta.env.VITE_SHARE_SOURCE_PARAM || 'src'

export const APP_NAME = '萌界 Mengora'
