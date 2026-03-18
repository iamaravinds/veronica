# Advanced

Custom tools, security, and configuration. See also [Architecture](docs/ARCHITECTURE.md) and [Deployment](docs/DEPLOYMENT.md).

---

## Adding a Custom Tool

1. **Create** `tools/my_tool.py`:

```python
def my_tool(arg1: str, arg2: int = 10) -> dict:
    return {"success": True, "result": f"Got {arg1} and {arg2}"}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "my_tool",
            "description": "Does something useful.",
            "parameters": {
                "type": "object",
                "properties": {
                    "arg1": {"type": "string", "description": "First arg"},
                    "arg2": {"type": "integer", "description": "Second arg", "default": 10},
                },
                "required": ["arg1"],
            },
        },
    },
]
```

2. **Register** in `utils/tool_registry.py`:
   - Import the module
   - Add the function to `TOOL_FUNCTIONS`
   - Append the module to `tool_modules`
   - Optionally add a category in `get_tool_categories()`

---

## Security

| Area | Notes |
|------|-------|
| **Files** | Only paths under `ALLOWED_DIRECTORIES` (.env) are allowed. Restrict to safe dirs. |
| **Database** | Use `.env` for credentials. All queries are parameterized. |
| **Code execution** | `CODE_TIMEOUT` (default 30s) limits Python runs. Sandboxed. |
| **Ollama** | Runs locally. Don’t expose directly to the internet. |
| **CORS** | Update `allow_origins` in `api/server.py` for production. |

---

## Configuration (.env)

| Variable | Description |
|----------|-------------|
| `OLLAMA_MODEL` | Model name (e.g. `qwen3.5:latest`) |
| `OLLAMA_BASE_URL` | Ollama API URL (default `http://localhost:11434`) |
| `STORAGE_BACKEND` | `sqlite` (default) or custom backend name |
| `CHAT_DB_PATH` | SQLite path for chats |
| `TASK_DB_PATH` | SQLite path for tasks |
| `NEWSAPI_KEY` | Optional; for news tools |
| `OPENWEATHER_API_KEY` | Optional; for weather tools |
| `POSTGRES_*` | For database tools |
| `ALLOWED_DIRECTORIES` | Comma-separated paths for file tools |
| `CODE_TIMEOUT` | Seconds for code execution (default 30) |
| `CONTEXT_DIR` | Directory for context rules (default `context`) |
| `CONTEXT_TAGS` | Comma-separated tags to include (e.g. `coding,research`) |

See [.env.example](../.env.example) for all options.

---

## Chat Storage Backends

Storage is pluggable. To add a backend:

1. Implement `ChatStorage` in `utils/storage/<name>_backend.py`
2. Register in `utils/storage/__init__.py` via `get_chat_storage()`
3. Set `STORAGE_BACKEND=<name>` in `.env`

See [utils/storage/README.md](utils/storage/README.md).

---

## Context & Rules

Add rules in `context/` using Cursor-style `.mdc` files. Use `alwaysApply`, `tags`, `globs` in YAML frontmatter. See [context/README.md](context/README.md).

---

## Related Docs

- [README](README.md) — Quick start
- [Architecture](docs/ARCHITECTURE.md) — System design
- [Deployment](docs/DEPLOYMENT.md) — Production setup
