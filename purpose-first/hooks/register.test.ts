import { expect, test } from 'claude-code/testing'

import { WORD } from './text'

test('一言は 4 行以内', () => {
  expect(WORD.split('\n').length).toBeLessThanOrEqual(4)
})

test('人が送った依頼に一言を添え、slash command には添えない', async ($, on) => {
  let seen: readonly string[] = []
  on('prompt.submit', (_, e) => {
    seen = e.context ?? []

    return { text: e.text }
  })

  await $.prompt.submit({ text: 'これを直して', wait: false, origin: { kind: 'composer' } })
  expect(seen).toEqual([WORD])

  await $.prompt.submit({
    text: '/clear',
    command: { name: 'clear', args: '' },
    wait: false,
    origin: { kind: 'composer' },
  })
  expect(seen).toEqual([])
})
