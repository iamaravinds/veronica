"""Generic storage interface for chat data. Implement this to add a new backend (PostgreSQL, etc.)."""

from abc import ABC, abstractmethod


class ChatStorage(ABC):
    """Abstract storage backend for chat sessions and messages."""

    @abstractmethod
    def upsert_chat(self, chat_id: str, name: str, topic: str = '', model: str = '') -> dict:
        """Create or update a chat session. Returns {success: bool, error?: str}."""

    @abstractmethod
    def list_chats(self) -> dict:
        """List all chats ordered by updated_at DESC (backend is source of truth). Returns {success: bool, chats: list, error?: str}."""

    @abstractmethod
    def update_chat_meta(self, chat_id: str, name: str | None = None, topic: str | None = None) -> dict:
        """Update chat name/topic only. Does NOT bump updated_at (use save_messages for that). Returns {success: bool, error?: str}."""

    @abstractmethod
    def get_messages(self, chat_id: str) -> dict:
        """Get all messages for a chat. Returns {success: bool, messages: list, error?: str}."""

    @abstractmethod
    def save_messages(self, chat_id: str, messages: list[dict]) -> dict:
        """Replace all messages for a chat. Must bump chat.updated_at. Returns {success: bool, error?: str}."""

    @abstractmethod
    def delete_chat(self, chat_id: str) -> dict:
        """Delete a chat and its messages. Returns {success: bool, error?: str}."""
