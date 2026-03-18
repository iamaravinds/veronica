# Deployment

Production deployment guide for Veronica.

---

## Prerequisites

- Python 3.10+
- Node.js 20+
- Ollama running (local or remote)
- Reverse proxy (nginx, Caddy) recommended for production

---

## Backend (FastAPI)

### Development

```bash
./run_api.sh
# Or: uvicorn api.server:app --reload --host 0.0.0.0 --port 8765
```

### Production

```bash
uvicorn api.server:app --host 0.0.0.0 --port 8765 --workers 1
```

> **Note:** Use `--workers 1` because the in-memory session store and Ollama chat state are not shared across workers. For multi-worker scaling, you’d need a shared session store (e.g. Redis).

### Environment

Ensure `.env` is set:

```env
OLLAMA_MODEL=qwen3.5:latest
OLLAMA_BASE_URL=http://localhost:11434
STORAGE_BACKEND=sqlite
CHAT_DB_PATH=./data/chats.db
TASK_DB_PATH=./data/tasks.db
```

Create data directories if needed:

```bash
mkdir -p data
```

---

## Frontend (React)

### Build

```bash
cd webapp
npm ci
npm run build
```

Output: `webapp/dist/`

### API Base URL

The app uses `/api` (relative) and expects the API to be proxied from the same origin. With the nginx config below, no change is needed.

For a separate API domain, edit `webapp/src/api.ts` and set `API_BASE` to the full API URL (e.g. `https://api.yourdomain.com`).

---

## Reverse Proxy (nginx)

Example for serving API and static assets from the same origin:

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    # React app
    root /path/to/veronica/webapp/dist;
    index index.html;
    location / {
        try_files $uri $uri/ /index.html;
    }

    # API
    location /api/ {
        proxy_pass http://127.0.0.1:8765;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 300s;
        proxy_send_timeout 300s;
    }
}
```

---

## CORS

The backend allows:

- `http://localhost:5173`
- `http://127.0.0.1:5173`
- `http://localhost:3000`

For production, update `api/server.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://yourdomain.com",
        "https://www.yourdomain.com",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Security Checklist

- [ ] Use HTTPS
- [ ] Restrict `ALLOWED_DIRECTORIES` for file tools
- [ ] Use strong `POSTGRES_*` credentials if using DB tools
- [ ] Set `CODE_TIMEOUT` appropriately for code execution
- [ ] Do not expose Ollama directly to the internet unless intended

See [ADVANCED.md](../ADVANCED.md) for more security notes.

---

## Docker (Optional)

Example Dockerfile for the API:

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

ENV PYTHONUNBUFFERED=1
EXPOSE 8765
CMD ["uvicorn", "api.server:app", "--host", "0.0.0.0", "--port", "8765"]
```

Build and run:

```bash
docker build -t veronica-api .
docker run -p 8765:8765 --env-file .env veronica-api
```

---

## Related Docs

- [Architecture](ARCHITECTURE.md)
- [Advanced](../ADVANCED.md)
