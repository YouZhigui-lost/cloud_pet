/** 统一日志出口：开发环境输出到控制台，后续可替换为埋点上报。 */
function isDev(): boolean {
  return typeof import.meta !== 'undefined' && Boolean(import.meta.env?.DEV)
}

export const logger = {
  debug(...args: unknown[]): void {
    if (isDev()) {
      console.debug('[mengora]', ...args)
    }
  },
  info(...args: unknown[]): void {
    if (isDev()) {
      console.info('[mengora]', ...args)
    }
  },
  warn(...args: unknown[]): void {
    console.warn('[mengora]', ...args)
  },
  error(...args: unknown[]): void {
    console.error('[mengora]', ...args)
  },
}
