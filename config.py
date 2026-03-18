import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Keys
    NEWSAPI_KEY = os.getenv('NEWSAPI_KEY', '')
    OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY', '')
    
    # Database
    POSTGRES_HOST = os.getenv('POSTGRES_HOST', 'localhost')
    POSTGRES_PORT = os.getenv('POSTGRES_PORT', '5432')
    POSTGRES_DB = os.getenv('POSTGRES_DB', 'mydb')
    POSTGRES_USER = os.getenv('POSTGRES_USER', 'postgres')
    POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD', '')
    
    # Email
    EMAIL_ADDRESS = os.getenv('EMAIL_ADDRESS', '')
    EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD', '')
    EMAIL_IMAP_SERVER = os.getenv('EMAIL_IMAP_SERVER', 'imap.gmail.com')
    EMAIL_IMAP_PORT = int(os.getenv('EMAIL_IMAP_PORT', '993'))
    
    # RSS
    RSS_FEEDS = os.getenv('RSS_FEEDS', '').split(',') if os.getenv('RSS_FEEDS') else []
    
    # Ollama
    OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'qwen3.5:latest')
    OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
    
    # Paths (resolve to absolute so task DB persists regardless of CWD)
    _project_root = Path(__file__).resolve().parent
    _task_db_env = os.getenv('TASK_DB_PATH')
    if _task_db_env:
        _p = Path(_task_db_env)
        TASK_DB_PATH = str((_project_root / _p).resolve() if not _p.is_absolute() else _p.resolve())
    else:
        TASK_DB_PATH = str(_project_root / 'data' / 'tasks.db')
    _chat_db_env = os.getenv('CHAT_DB_PATH')
    if _chat_db_env:
        _cp = Path(_chat_db_env)
        CHAT_DB_PATH = str((_project_root / _cp).resolve() if not _cp.is_absolute() else _cp.resolve())
    else:
        CHAT_DB_PATH = str(_project_root / 'data' / 'chats.db')
    STORAGE_BACKEND = os.getenv('STORAGE_BACKEND', 'sqlite')
    ALLOWED_DIRECTORIES = os.getenv('ALLOWED_DIRECTORIES', './data,./documents').split(',')
    
    # Security
    CODE_TIMEOUT = int(os.getenv('CODE_TIMEOUT', '30'))

    # Context / rules (context/ directory, Cursor-style)
    CONTEXT_DIR = os.getenv('CONTEXT_DIR', 'context')
    CONTEXT_TAGS = [t.strip() for t in os.getenv('CONTEXT_TAGS', '').split(',') if t.strip()]
