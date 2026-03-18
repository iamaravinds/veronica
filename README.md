# Veronica

A local LLM toolkit that gives Ollama models **26+ tools**—web search, news, calculator, PostgreSQL, tasks, weather, files, Wikipedia, code execution—with built-in context, guardrails, and a production-ready React web app.

---

## Features

| Category      | Tools |
|---------------|-------|
| **Web & Search** | DuckDuckGo search, fetch webpage, Wikipedia |
| **News & RSS**   | Headlines, search, feeds |
| **Math**         | Calculator, equations, calculus, statistics |
| **Database**     | PostgreSQL query, list/describe tables |
| **Tasks**        | Create, list, update, delete |
| **Weather**      | Current conditions, forecast |
| **Files**        | Read, write, list, search (configurable dirs) |
| **Code**         | Run Python in sandbox |

**Web app (Veronica):** Chat UI with sidebar, persistent chats, quote-and-follow-up, search sources modal, format toolbar, voice input, and task cards.

---

## Requirements

- **Python** 3.10+
- **Node.js** 20+ (for web app)
- **Ollama** running locally with a model (e.g. `qwen3.5:latest`)

---

## Quick Start

```bash
# Clone
git clone https://github.com/your-org/veronica.git
cd veronica

# Backend
./setup.sh
source venv/bin/activate
cp .env.example .env   # optional: add API keys for news/weather

# Run
./run_api.sh           # Terminal 1: API on port 8765
cd webapp && npm install && npm run dev   # Terminal 2: UI on port 5173
```

Open **http://localhost:5173**.

---

## Documentation

| Doc | Description |
|-----|-------------|
| [**Architecture**](docs/ARCHITECTURE.md) | System design, components, data flow |
| [**Deployment**](docs/DEPLOYMENT.md) | Production setup, reverse proxy, env vars |
| [**Advanced**](ADVANCED.md) | Custom tools, security, configuration |
| [**Context & Rules**](context/README.md) | Cursor-style context files (`context/`) |
| [**Storage**](utils/storage/README.md) | Chat storage backends (SQLite, extensible) |
| [**Web App**](webapp/README.md) | React UI details |

[→ Full docs index](docs/README.md)

---

## Configuration

Copy `.env.example` to `.env` and customize:

```env
OLLAMA_MODEL=qwen3.5:latest
OLLAMA_BASE_URL=http://localhost:11434
STORAGE_BACKEND=sqlite
CHAT_DB_PATH=./data/chats.db
```

See [.env.example](.env.example) for all options. Most tools work without API keys; add `NEWSAPI_KEY` and `OPENWEATHER_API_KEY` for news/weather.

---

## Usage

### Web App

- **Chat:** Send messages; assistant uses tools automatically.
- **Quote & follow-up:** Select text in a message → "Quote and ask follow-up" → type your question.
- **Resources:** For web search results, click "Resources (N)" to open a modal with source links.
- **Tasks:** Ask to create, list, update, or delete tasks; task cards appear inline.

### Terminal

```bash
python main.py              # Interactive chat
python main.py --list-tools # List all tools
python main_voice.py --voice # Voice input (type `voice` or `v`)
```

---

## Project Structure

```
veronica/
├── api/           # FastAPI server (chat, tools, storage)
├── tools/         # Tool implementations (web_search, calculator, etc.)
├── utils/         # Tool registry, context loader, chat store, storage backends
├── context/       # Cursor-style rules (.mdc files)
├── webapp/        # React + Vite frontend
├── docs/          # Architecture, deployment
├── .env.example   # Configuration template
└── requirements.txt
```

---

## License

MIT
