import type { FormatAction } from '../components/FormatToolbar'

function wrapSelection(
  text: string,
  start: number,
  end: number,
  before: string,
  after: string
): { newText: string; newCursor: number } {
  const selected = text.slice(start, end)
  const newText = text.slice(0, start) + before + selected + after + text.slice(end)
  const newCursor = start + before.length + selected.length + after.length
  return { newText, newCursor }
}

function getLineStart(text: string, pos: number): number {
  let i = pos - 1
  while (i >= 0 && text[i] !== '\n') i--
  return i + 1
}

export function applyFormat(
  text: string,
  start: number,
  end: number,
  action: FormatAction
): { newText: string; newCursor: number } {
  switch (action) {
    case 'bold':
      return wrapSelection(text, start, end, '**', '**')
    case 'italic':
      return wrapSelection(text, start, end, '*', '*')
    case 'code':
      return wrapSelection(text, start, end, '`', '`')
    case 'bullet': {
      const lineStart = getLineStart(text, start)
      const insert = '- '
      const newText = text.slice(0, lineStart) + insert + text.slice(lineStart)
      return { newText, newCursor: lineStart + insert.length }
    }
    case 'numbered': {
      const lineStart = getLineStart(text, start)
      const insert = '1. '
      const newText = text.slice(0, lineStart) + insert + text.slice(lineStart)
      return { newText, newCursor: lineStart + insert.length }
    }
    case 'link': {
      const selected = text.slice(start, end)
      const url = selected.startsWith('http') ? selected : 'https://'
      return wrapSelection(text, start, end, '[', `](${url})`)
    }
    default:
      return { newText: text, newCursor: start }
  }
}
