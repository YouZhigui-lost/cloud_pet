/** 本地存储键名：统一在这里定义，避免散落字符串。 */
export const STORAGE_KEYS = {
  token: 'mengora.token',
  guestArchive: 'mengora.guestArchive',
} as const

/** 客户端标识：随创建游客请求上报。 */
export const CLIENT_ID = 'h5'

/** 后端业务错误码（与 backend/app/core/errors.py 一致）。 */
export const ERROR_CODES = {
  unauthorized: 40100,
  forbidden: 40300,
  guestNotAllowed: 40301,
  notFound: 40400,
  noCurrentPet: 40401,
  petLimitReached: 40901,
} as const
