import { describe, expect, it } from 'vitest'

import { beijingDateKey, formatDate, fromNow, toIsoZ } from '@/utils/datetime'

describe('datetime', () => {
  it('输出以 Z 结尾的 UTC 时间', () => {
    expect(toIsoZ(new Date('2026-12-19T12:00:00.123Z'))).toBe('2026-12-19T12:00:00Z')
  })

  it('格式化日期为 YYYY-MM-DD', () => {
    expect(formatDate(new Date('2026-01-05T02:03:04Z'))).toBe('2026-01-05')
  })

  it('UTC 时间换算为北京自然日', () => {
    expect(beijingDateKey('2026-12-19T16:30:00Z')).toBe('2026-12-20')
    expect(beijingDateKey('2026-12-19T15:30:00Z')).toBe('2026-12-19')
  })

  it('相对时间文案', () => {
    const now = new Date('2026-12-19T12:00:00Z')
    expect(fromNow('2026-12-19T11:59:30Z', now)).toBe('刚刚')
    expect(fromNow('2026-12-19T11:30:00Z', now)).toBe('30 分钟前')
    expect(fromNow('2026-12-19T09:00:00Z', now)).toBe('3 小时前')
    expect(fromNow('2026-12-16T12:00:00Z', now)).toBe('3 天前')
  })
})
