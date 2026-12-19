import type { Register } from 'claude-code'

import { WORD } from './text'

export const register: Register = on => {
  on('prompt.submit', ($, e, next) =>
    e.command !== undefined || e.isMeta === true
      ? next(e)
      : next({ ...e, context: [...(e.context ?? []), WORD] }),
  ).catch(($, e, next) => next(e))
}
