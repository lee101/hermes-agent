import { describe, expect, it } from 'vitest'

import { evictWidthCache, stringWidth, widthCacheSize } from './stringWidth.js'

describe('terminal cell measurement', () => {
  it('counts printable ASCII without caching short lines, including control boundaries', () => {
    evictWidthCache()

    for (let code = 32; code < 127; code++) {
      expect(stringWidth(String.fromCharCode(code))).toBe(1)
    }

    expect(stringWidth('a'.repeat(64))).toBe(64)
    expect(stringWidth('\x00 \tX\n\x1f')).toBe(2)
    expect(widthCacheSize()).toBe(0)
    expect(stringWidth('a'.repeat(65))).toBe(65)
    expect(widthCacheSize()).toBe(1)
  })

  it('retains styled, wide and composed widths on both sides of the cache threshold', () => {
    for (const n of [0, 1, 48, 63, 64, 65]) {
      const line = 'a'.repeat(n)

      expect(stringWidth('\x1b[31m' + line + '\x1b[0m')).toBe(n)
      expect(stringWidth(line + '\x7f')).toBe(n)
      expect(stringWidth(line + '中👩‍💻')).toBe(n + 4)
    }
  })
})
