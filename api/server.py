"""
Veronica - FastAPI backend for the React web app.
Exposes chat, tools, and context APIs.
"""

import json
import logging
import re
import uuid
from datetime import datetime
from contextlib import asynccontextmanager

import ollama

# Configure logging - show timestamps and clear activity
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger(__name__)
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

# Add parent to path for imports
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.tool_registry import get_all_tools, execute_tool, get_tool_categories, TOOL_FUNCTIONS
from utils.context_loader import load_context_rules, get_context_dir
from utils.chat_store import (
    upsert_chat,
    update_chat_meta,
    list_chats,
    get_messages,
    save_messages,
    delete_chat,
)
from config import Config


def _extract_tool_call_from_content(content: str) -> Optional[tuple[str, dict]]:
    """When model leaks tool call as JSON in text, extract (name, args). Returns None if not found."""
    if not content or not isinstance(content, str):
        return None

    def try_parse(data: dict) -> Optional[tuple[str, dict]]:
        if not isinstance(data, dict) or 'name' not in data:
            return None
        name = str(data['name'])
        args = data.get('arguments') or {}
        if isinstance(args, str):
            try:
                args = json.loads(args) if args else {}
            except json.JSONDecodeError:
                args = {}
        return (name, args) if name in TOOL_FUNCTIONS else None

    # Try JSON in code blocks first (```json ... ``` or ``` ... ```)
    for block in re.finditer(r'```(?:json)?\s*\n?([\s\S]*?)```', content):
        try:
            out = try_parse(json.loads(block.group(1).strip()))
            if out:
                return out
        except (json.JSONDecodeError, TypeError):
            pass

    # Try finding {...} with "name" and "arguments" via brace matching
    for m in re.finditer(r'\{\s*"name"\s*:\s*"([a-z0-9_]+)"', content):
        start = m.start()
        depth, i = 0, start
        while i < len(content):
            if content[i] == '{':
                depth += 1
            elif content[i] == '}':
                depth -= 1
                if depth == 0:
                    try:
                        out = try_parse(json.loads(content[start : i + 1]))
                        if out:
                            return out
                    except (json.JSONDecodeError, TypeError):
                        pass
                    break
            i += 1
    return None


def get_system_context(custom_context: str = ""):
    """Generate system context with current date and guardrails."""
    current_date = datetime.now()
    context = f"""You are a helpful AI assistant with access to various tools. Here is important context:

CURRENT DATE AND TIME:
- Today is: {current_date.strftime('%A, %B %d, %Y')}
- Current time: {current_date.strftime('%I:%M %p %Z')}
- Current year: {current_date.year}

IMPORTANT GUARDRAILS:
1. NEVER make up information. If a tool fails or returns empty results, clearly state this to the user.
2. ALWAYS use the current date/time provided above. Do NOT assume dates.
3. When tools return no results, DO NOT hallucinate or invent information.
4. Be honest about limitations - say "I don't know" rather than guessing.
5. For news/current events, if tools fail, tell the user to check news websites directly.
6. When the user has spelling mistakes or typos: infer intent. If it's clearly accidental (e.g. "teh" for "the", "recieve" for "receive"), treat it as the correct word. Only use literal text when it might be intentional (names, codes, jargon).
7. When using search_web or fetch_webpage results: ALWAYS cite the source. Include the reference URL for each piece of information. Format as [Title](url) or "Source: [title](url)". Never present search results without attribution.
8. When the user asks for specific facts you don't know (release dates, current events, product info, etc.): ALWAYS call search_web FIRST. Do NOT say "I couldn't find" or "I don't have information" without attempting a web search. If unsure, search.

TOOL USAGE: Use tools for factual information. When asked about anything you're uncertain about (dates, releases, news, people, places, products), call search_web before responding. Only say "no results found" after the tool returns empty. Do not invent data. After 2-3 failed search attempts, acknowledge limitations.
TASKS: When the user asks about their tasks (e.g. "what are my tasks", "list my tasks", "pending tasks", "show my tasks"), call list_tasks with NO status or priority filter to show ALL their tasks. Do not use status='pending' unless they explicitly ask for "only pending" or "only incomplete". Most users want to see all their tasks.
"""
    rules = load_context_rules(
        context_dir=get_context_dir(),
        include_tags=Config.CONTEXT_TAGS or None,
        include_always=True,
    )
    if rules:
        context = context.rstrip() + "\n\n--- RULES FROM context/ ---\n\n" + rules
    if custom_context:
        context += f"\n\nADDITIONAL USER CONTEXT:\n{custom_context}"
    return context


# In-memory conversation store (session_id -> messages)
conversations: dict = {}
# Session custom context
session_context: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    conversations.clear()
    session_context.clear()


app = FastAPI(title="Veronica API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log every incoming request."""
    log.info("%s %s", request.method, request.url.path)
    response = await call_next(request)
    return response


# --- Pydantic models ---

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    custom_context: Optional[str] = None
    history: Optional[list[dict]] = None


class ChatResponse(BaseModel):
    response: str
    session_id: str
    tool_calls: Optional[list] = None
    tool_results: Optional[list] = None


class ToolExecuteRequest(BaseModel):
    name: str
    arguments: dict = {}


class ContextResponse(BaseModel):
    current_date: str
    current_year: int
    custom_context: Optional[str] = None


# --- API routes ---

@app.get("/api/health")
def health():
    log.info("GET /api/health")
    return {"status": "ok", "timestamp": datetime.now().isoformat()}


@app.get("/api/context")
def get_context(session_id: Optional[str] = None):
    """Return current date and optional custom context for the session."""
    log.info("GET /api/context session_id=%s", session_id or "(new)")
    custom = session_context.get(session_id, "") if session_id else ""
    return ContextResponse(
        current_date=datetime.now().strftime("%A, %B %d, %Y"),
        current_year=datetime.now().year,
        custom_context=custom or None,
    )


class SetContextRequest(BaseModel):
    session_id: str
    custom_context: str = ""


@app.post("/api/context")
def set_context_body(req: SetContextRequest):
    """Set custom context for a session."""
    log.info("POST /api/context session_id=%s", req.session_id)
    session_context[req.session_id] = req.custom_context
    return {"ok": True}


@app.get("/api/model")
def get_model():
    """Return the configured model name."""
    return {"model": Config.OLLAMA_MODEL}


class SummarizeRequest(BaseModel):
    message: str
    response: str = ""


@app.post("/api/chat/summarize")
def summarize_chat(req: SummarizeRequest):
    """Generate a short title and topic for a chat from first exchange."""
    try:
        prompt = f"""Generate a brief title (3-6 words) and a one-line topic description for this chat.
User: {req.message[:200]}
Assistant: {req.response[:300] if req.response else "(no response yet)"}

Reply in this exact format, one per line:
TITLE: <title>
TOPIC: <one-line description>"""
        r = ollama.generate(model=Config.OLLAMA_MODEL, prompt=prompt)
        text = r.get("response", "").strip()
        title, topic = "New Chat", ""
        for line in text.split("\n"):
            if line.startswith("TITLE:"):
                title = line.replace("TITLE:", "").strip()[:50]
            elif line.startswith("TOPIC:"):
                topic = line.replace("TOPIC:", "").strip()[:80]
        return {"title": title or "New Chat", "topic": topic}
    except Exception as e:
        log.warning("Summarize failed: %s", e)
        title = (req.message[:40] + "…") if len(req.message) > 40 else req.message or "New Chat"
        return {"title": title, "topic": ""}


@app.get("/api/tools")
def list_tools():
    """Return all tool definitions and categories."""
    log.info("GET /api/tools")
    tools = get_all_tools()
    categories = get_tool_categories()
    return {"tools": tools, "categories": categories}


class ChatUpsertRequest(BaseModel):
    id: str
    name: str
    topic: str = ""
    model: str = ""


@app.get("/api/chats")
def api_list_chats():
    """List all chat sessions, ordered by updated_at DESC (backend is source of truth for sort)."""
    log.info("GET /api/chats")
    result = list_chats()
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error", "Failed to list chats"))
    return result


@app.post("/api/chats")
def api_upsert_chat(req: ChatUpsertRequest):
    """Create or update a chat session."""
    log.info("POST /api/chats id=%s", req.id[:8])
    result = upsert_chat(req.id, req.name, req.topic, req.model)
    if not result.get("success"):
        err = result.get("error", "Failed to save chat")
        log.error("POST /api/chats failed: %s", err)
        raise HTTPException(status_code=500, detail=err)
    return result


@app.get("/api/chats/{chat_id}/messages")
def api_get_messages(chat_id: str):
    """Get all messages for a chat."""
    log.info("GET /api/chats/%s/messages", chat_id[:8])
    result = get_messages(chat_id)
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error", "Failed to get messages"))
    return result


class SaveMessagesRequest(BaseModel):
    messages: list[dict]


class PatchChatRequest(BaseModel):
    name: Optional[str] = None
    topic: Optional[str] = None


@app.patch("/api/chats/{chat_id}")
def api_patch_chat(chat_id: str, req: PatchChatRequest):
    """Update chat name/topic only. Does not bump updated_at (sort order unchanged)."""
    log.info("PATCH /api/chats/%s", chat_id[:8])
    result = update_chat_meta(chat_id, name=req.name, topic=req.topic)
    if not result.get("success"):
        err = result.get("error", "Failed to update chat")
        log.error("PATCH /api/chats/%s failed: %s", chat_id[:8], err)
        raise HTTPException(status_code=500, detail=err)
    return result


@app.delete("/api/chats/{chat_id}")
def api_delete_chat(chat_id: str):
    """Delete a chat and its messages."""
    log.info("DELETE /api/chats/%s", chat_id[:8])
    result = delete_chat(chat_id)
    if not result.get("success"):
        err = result.get("error", "Failed to delete chat")
        log.error("DELETE /api/chats/%s failed: %s", chat_id[:8], err)
        raise HTTPException(status_code=500, detail=err)
    return result


@app.put("/api/chats/{chat_id}/messages")
def api_save_messages(chat_id: str, req: SaveMessagesRequest):
    """Replace all messages for a chat."""
    log.info("PUT /api/chats/%s/messages count=%d", chat_id[:8], len(req.messages))
    result = save_messages(chat_id, req.messages)
    if not result.get("success"):
        err = result.get("error", "Failed to save messages")
        log.error("PUT /api/chats/%s/messages failed: %s", chat_id[:8], err)
        raise HTTPException(status_code=500, detail=err)
    return result


@app.post("/api/tools/execute")
def run_tool(req: ToolExecuteRequest):
    """Execute a single tool by name with given arguments."""
    log.info("POST /api/tools/execute tool=%s args=%s", req.name, req.arguments)
    result = execute_tool(req.name, req.arguments)
    ok = result.get("success", False)
    log.info("  -> %s %s", "OK" if ok else "FAIL", result.get("error", "")[:80] if not ok else "")
    return result


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    """Send a message and get AI response, with tool calling."""
    session_id = req.session_id or str(uuid.uuid4())
    msg_preview = (req.message[:60] + "…") if len(req.message) > 60 else req.message
    log.info("POST /api/chat session=%s msg=%r", session_id[:8] if session_id else "new", msg_preview)

    custom_context = req.custom_context or session_context.get(session_id, "")
    tools = get_all_tools()
    model = Config.OLLAMA_MODEL

    if req.history and len(req.history) > 0:
        system_content = get_system_context(custom_context)
        restored = []
        for h in req.history:
            role = h.get("role")
            content = h.get("content", "")
            if role == "user":
                restored.append({"role": "user", "content": content})
            elif role == "assistant" and content:
                restored.append({"role": "assistant", "content": content})
        conversations[session_id] = [{"role": "system", "content": system_content}] + restored

    if session_id not in conversations:
        system_content = get_system_context(custom_context)
        conversations[session_id] = [
            {"role": "system", "content": system_content},
        ]

    messages = conversations[session_id]
    messages.append({"role": "user", "content": req.message})

    tool_results_for_response = []
    max_iterations = 5
    iteration = 0
    final_response = ""

    try:
        while iteration < max_iterations:
            response = ollama.chat(model=model, messages=messages, tools=tools)
            msg = response.get("message")
            if not msg:
                break

            messages.append(msg)

            if msg.get("tool_calls"):
                for tc in msg["tool_calls"]:
                    name = tc["function"]["name"]
                    raw_args = tc["function"].get("arguments", "{}")
                    if isinstance(raw_args, dict):
                        args = raw_args
                    else:
                        try:
                            args = json.loads(raw_args or "{}")
                        except json.JSONDecodeError:
                            args = {}
                    log.info("  -> tool_call %s %s", name, args)
                    result = execute_tool(name, args)
                    ok = result.get("success", False)
                    log.info("  <- tool_result %s %s", name, "OK" if ok else result.get("error", "fail")[:60])
                    tool_results_for_response.append({"tool": name, "result": result})
                    messages.append({"role": "tool", "content": json.dumps(result)})
                iteration += 1
                continue

            # Fallback: model sometimes outputs tool call as JSON in text instead of tool_calls
            content = msg.get("content") or ""
            extracted = _extract_tool_call_from_content(content)
            if extracted:
                name, args = extracted
                log.info("  -> tool_call (from text) %s %s", name, args)
                messages.pop()  # Remove the message with leaked JSON
                messages.append({
                    "role": "assistant",
                    "content": None,
                    "tool_calls": [{"function": {"name": name, "arguments": args}}],
                })
                result = execute_tool(name, args)
                ok = result.get("success", False)
                log.info("  <- tool_result %s %s", name, "OK" if ok else result.get("error", "fail")[:60])
                tool_results_for_response.append({"tool": name, "result": result})
                messages.append({"role": "tool", "content": json.dumps(result)})
                iteration += 1
                continue

            if content:
                final_response = content
                log.info("  -> response (%d chars)", len(final_response))
            break
    except Exception as e:
        log.exception("Chat error: %s", e)
        raise HTTPException(status_code=500, detail=str(e))

    log.info("POST /api/chat done session=%s", session_id[:8])
    return ChatResponse(
        response=final_response,
        session_id=session_id,
        tool_calls=[t["tool"] for t in tool_results_for_response] if tool_results_for_response else None,
        tool_results=tool_results_for_response if tool_results_for_response else None,
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8765)
