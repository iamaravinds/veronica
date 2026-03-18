# Architecture

Veronica is a full-stack application with a FastAPI backend, React frontend, and pluggable tool and storage layers.

---

## High-Level Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         React Web App (Vite)                      │
│  Layout │ Sidebar │ Chat │ Header │ TaskCards │ FormatToolbar     │
└───────────────────────────┬─────────────────────────────────────┘
                            │ REST API (fetch)
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FastAPI Backend (api/server.py)              │
│  /api/chat │ /api/chats │ /api/model │ /api/health │ /api/tools  │
└───────────────────────────┬─────────────────────────────────────┘
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
        ┌──────────┐  ┌──────────┐  ┌──────────┐
        │  Ollama  │  │  Tools   │  │ Storage  │
        │ (chat)   │  │ Registry │  │ (SQLite) │
        └──────────┘  └──────────┘  └──────────┘
```

---

## Components

### 1. React Frontend (`webapp/`)

| Component | Purpose |
|----------|---------|
| **Layout** | App shell, sidebar collapse, chat/session state |
| **Sidebar** | Chat list, new chat, delete, rename, tooltip on hover |
| **Chat** | Messages, input, quote popup, resources modal, format toolbar, voice |
| **Header** | Chat title, rename, context, tools list |
| **TaskCards** | Inline CRUD for tasks from `list_tasks` tool results |
| **FormatToolbar** | Bold, italic, code, lists, link (markdown shortcuts) |

**State & API:**
- Chats persisted via `GET/POST /api/chats`, `PATCH /api/chats/:id`, `DELETE /api/chats/:id`
- Messages via `GET/POST /api/chat` (streaming-style flow with tool calls)

### 2. FastAPI Backend (`api/server.py`)

- **Chat endpoint:** Accepts message + history, calls Ollama with tools, handles tool execution loop (up to 5 iterations), returns response + tool results
- **Storage endpoints:** CRUD for chats and messages
- **Context:** Injects system prompt (date, guardrails) + rules from `context/`
- **CORS:** Configured for local dev origins (5173, 3000)

### 3. Tool Registry (`utils/tool_registry.py`)

- Central mapping of tool name → Python function
- Aggregates tool definitions from modules in `tools/`
- Executes tools with `execute_tool(name, args)` and returns JSON-serializable dicts

### 4. Tools (`tools/`)

Each tool module exposes:
- One or more functions
- A `TOOLS` list of Ollama function-call schemas

| Module | Tools |
|--------|-------|
| `web_search` | `search_web`, `fetch_webpage` |
| `news_aggregator` | `get_top_news`, `search_news`, `get_rss_feeds` |
| `calculator` | `calculate`, `solve_equation`, `differentiate`, `integrate`, `statistics` |
| `database` | `query_database`, `list_tables`, `describe_table` |
| `task_manager` | `create_task`, `list_tasks`, `update_task`, `delete_task` |
| `weather` | `get_weather`, `get_forecast` |
| `wikipedia` | `search_wikipedia`, `get_wikipedia_full` |
| `file_operations` | `read_file`, `write_file`, `list_files`, `search_in_files` |
| `code_executor` | `execute_python_code` |

### 5. Chat Storage (`utils/chat_store.py` + `utils/storage/`)

- **Interface:** `ChatStorage` ABC in `utils/storage/base.py`
- **SQLite backend:** Default; swap via `STORAGE_BACKEND` in `.env`
- **Model:** Chat (id, name, topic, model, updated_at) + Message (id, chat_id, role, content, toolCalls, toolResults)
- **Sorting:** Chats by `updated_at DESC`; updated only on `save_messages`

See [utils/storage/README.md](../utils/storage/README.md) for adding backends.

### 6. Context Loader (`utils/context_loader.py`)

- Loads `.md`/`.mdc` files from `context/`
- YAML frontmatter: `alwaysApply`, `tags`, `globs`, `description`
- `CONTEXT_TAGS` in `.env` filters which tag-based rules apply

See [context/README.md](../context/README.md) for the format.

---

## Data Flow

### Chat Message Flow

1. User sends message (with optional quoted text) → `POST /api/chat`
2. Server builds messages: system + history + user message
3. Ollama responds; may include `tool_calls`
4. For each tool call: `execute_tool` → append tool result as `role: tool`
5. Repeat until model returns text (no more tool calls) or max iterations
6. Response + `tool_calls`/`tool_results` returned to frontend
7. Frontend appends user and assistant messages; persists via `save_messages`

### Quote & Follow-Up

- User selects text in a message → popup "Quote and ask follow-up"
- On click: quote stored as pill element; user types question
- On send: message content = `> quoted lines\n\nuser text` (blockquote format)

### Web Search Sources

- When `search_web` is used, `tool_results` contain `results: [{title, url, snippet}]`
- Frontend shows "Resources (N)" button
- Click → modal with source links (open in new tab)

---

## Key Design Decisions

- **Generic storage:** Swappable backends for chats; SQLite by default
- **Tool-first prompts:** System prompt instructs model to call tools for factual queries before saying "I don't know"
- **Fallback for tool calls:** If model emits JSON tool call in content, server parses and executes
- **Task cards:** Fetched from `list_tasks` when tool results are missing or empty

---

## Related Docs

- [Deployment](DEPLOYMENT.md) — Production setup
- [Advanced](../ADVANCED.md) — Custom tools, security
