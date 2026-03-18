/**
 * Slack-style markdown preprocessing.
 * - *text* → bold (Slack uses single asterisk for bold)
 * - **text** → bold (standard, already supported)
 * - `code` → inline code (already supported by GFM)
 * - ```code``` → code block (already supported by GFM)
 * - * space at line start → bullet list (already supported by GFM)
 * - 1. space at line start → numbered list (already supported by GFM)
 *
 * We only need to convert *text* to **text** for Slack-style bold.
 * Must not match **text** or * at line start (bullet).
 */
export function preprocessSlackStyle(md: string): string {
  if (!md) return md
  // Match *content* where content has no asterisks, and we're not inside ** pairs.
  // Negative lookbehind: * not preceded by *
  // Negative lookahead: * not followed by *
  // So *x* matches, **x** doesn't (first * has * after, inner * has * before)
  return md.replace(/(?<!\*)\*([^*\n]+)\*(?!\*)/g, '**$1**')
}
