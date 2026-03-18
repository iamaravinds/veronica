#!/bin/bash
# Start the Veronica API (for the React web app)
cd "$(dirname "$0")"
source venv/bin/activate
echo "Starting API on http://localhost:8765"
echo "Start the web app with: cd webapp && npm install && npm run dev"
exec uvicorn api.server:app --reload --port 8765
