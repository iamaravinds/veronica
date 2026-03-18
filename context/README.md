# Context & rules (Cursor-style)

Context files in this directory are merged into the system prompt. Use **subdirectories** to organize (e.g. `context/coding/`, `context/research/`). All `.md` and `.mdc` files are loaded.

## File format

Same idea as [Cursor rules](https://cursor.com/help/customization/rules): optional **YAML frontmatter** at the top, then the rule/context body.

```yaml
---
description: One-line purpose of this rule (for logging/filtering).
alwaysApply: true
globs: "**/*.py, **/tools/*.py"
tags: coding, python
---
Your context or rules in markdown...
```

### Frontmatter fields

| Field | When the rule is applied |
|-------|---------------------------|
| **alwaysApply: true** | Always included in every chat. |
| **globs** | Comma-separated file patterns. Used when the conversation is “about” paths matching these (e.g. “edit my Python code”). Optional. |
| **tags** | Comma-separated tags (e.g. `coding`, `research`). Include only rules whose tags match `CONTEXT_TAGS` in `.env`. If `CONTEXT_TAGS` is unset, all non‑always rules are skipped unless you pass tags at runtime. |
| **description** | Optional; used for debugging and in the UI. |

### Loading behavior

1. **alwaysApply: true** → always merged into the system prompt.
2. **Tags:** If `.env` has `CONTEXT_TAGS=coding,research`, any file with a matching tag is also included.
3. **Order:** Files are sorted by path; then “always” rules first, then tag‑matched rules. Each file’s body is appended under a small header (e.g. from `description` or filename).

**No frontmatter** = whole file is always included (same as `alwaysApply: true`).

## Examples

- **context/global.mdc** – `alwaysApply: true` for site‑wide rules.
- **context/coding/python.mdc** – `tags: coding, python` for Python work.
- **context/research.mdc** – `tags: research` for research tasks.

You can add more subdirs and files; the loader will discover them.

---

See [README.md](../README.md) for project overview.
