/** 时间工具：服务端统一 UTC，客户端只做展示格式化。 */

export function toIsoZ(value: Date | string | number): string {
  const date = value instanceof Date ? value : new Date(value)
  return date.toISOString().replace(/\.\d{3}Z$/, 'Z')
}

export function formatDate(value: Date | string): string {
  const date = typeof value === 'string' ? new Date(value) : value
  // 统一用 UTC 取日期，避免不同设备的本地时区影响服务端下发的时间
  const year = date.getUTCFullYear()
  const month = String(date.getUTCMonth() + 1).padStart(2, '0')
  const day = String(date.getUTCDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

/** UTC 时间对应的北京自然日（北京时间 = UTC+8，无夏令时）。 */
export function beijingDateKey(iso: string): string {
  const shifted = new Date(new Date(iso).getTime() + 8 * 60 * 60 * 1000)
  return formatDate(shifted)
}

/** 相对时间文案，用于列表展示。 */
export function fromNow(iso: string, now: Date = new Date()): string {
  const diffMinutes = Math.max(0, Math.floor((now.getTime() - new Date(iso).getTime()) / 60000))
  if (diffMinutes < 1) {
    return '刚刚'
  }
  if (diffMinutes < 60) {
    return `${diffMinutes} 分钟前`
  }
  const hours = Math.floor(diffMinutes / 60)
  if (hours < 24) {
    return `${hours} 小时前`
  }
  return `${Math.floor(hours / 24)} 天前`
}
