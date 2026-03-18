# Chat Storage Backends

Storage is generic and swappable. Add a new backend by:

1. Create `utils/storage/<name>_backend.py` implementing `ChatStorage` from `base.py`
2. Register it in `utils/storage/__init__.py` in `get_chat_storage()`
3. Set `STORAGE_BACKEND=<name>` in `.env`

## Data Model

| Entity | Fields |
|--------|--------|
| **Chat** | id, name, topic, model, updated_at |
| **Message** | id, chat_id, role, content, toolCalls (JSON), toolResults (JSON) |

## Sorting

`list_chats` returns `ORDER BY updated_at DESC`. Only `save_messages` bumps `updated_at` (when the user sends). `update_chat_meta` (rename) does not bump, so renaming a chat does not change its position.

---

See [ADVANCED.md](../../ADVANCED.md) for configuration.
