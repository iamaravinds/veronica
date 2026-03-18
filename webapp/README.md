# Web App (Veronica)

React + Vite frontend for Veronica. Chat UI with tools, persistent conversations, and task management.

---

## Stack

- **React 18** + TypeScript
- **Vite** for dev and build
- **react-markdown** + remark-gfm for message rendering

---

## Development

From project root:

```bash
# Terminal 1: API
./run_api.sh

# Terminal 2: UI
cd webapp && npm install && npm run dev
```

Open http://localhost:5173. The dev server proxies `/api` to `http://localhost:8765`.

---

## Scripts

| Command | Description |
|---------|-------------|
| `npm run dev` | Start Vite dev server (port 5173) |
| `npm run build` | TypeScript check + production build |
| `npm run preview` | Serve production build locally |

---

## Features

| Feature | Description |
|---------|-------------|
| **Chat** | Send messages; assistant uses tools (search, tasks, etc.) |
| **Sidebar** | Chat list, new chat, delete, rename, collapse |
| **Quote & follow-up** | Select text → "Quote and ask follow-up" → quote appears as pill; type question |
| **Resources modal** | For web search: click "Resources (N)" to view source links |
| **Task cards** | Inline create/edit/delete for tasks from `list_tasks` |
| **Format toolbar** | Bold, italic, code, lists, link (Ctrl+B, Ctrl+I, etc.) |
| **Voice input** | Microphone button for browser speech-to-text |
| **Context** | Set per-chat custom context via header |
| **Tools list** | View available tools via header |

---

## Project Structure

```
webapp/
├── src/
│   ├── App.tsx
│   ├── main.tsx
│   ├── api.ts           # API client
│   ├── components/
│   │   ├── Chat.tsx     # Main chat UI
│   │   ├── Header.tsx
│   │   ├── Layout.tsx
│   │   ├── Sidebar.tsx
│   │   ├── TaskCards.tsx
│   │   ├── FormatToolbar.tsx
│   │   ├── ToolsModal.tsx
│   │   └── Icons.tsx
│   └── utils/
├── index.html
├── package.json
├── vite.config.ts
└── .nvmrc               # Node 20+
```

---

## Related Docs

- [Main README](../README.md)
- [Architecture](../docs/ARCHITECTURE.md)
