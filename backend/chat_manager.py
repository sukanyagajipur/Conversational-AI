import uuid
import time
from typing import List, Dict, Any, Optional

from config import Config


class Message:
    """Class representing an individual chat message in a conversation turn."""

    def __init__(
        self,
        role: str,
        content: str,
        image_data: Optional[str] = None,
        timestamp: Optional[float] = None
    ):
        self.role = "user" if role in ("user", "human") else "model"
        self.content = content
        self.image_data = image_data
        self.timestamp = timestamp or time.time()

    def to_dict(self) -> Dict[str, Any]:
        """Serialize message to dictionary."""
        data: Dict[str, Any] = {
            "role": self.role,
            "content": self.content,
            "timestamp": self.timestamp
        }
        if self.image_data:
            data["image_data"] = self.image_data
        return data


class ChatSession:
    """Class managing a single user chat session with history limits and metadata."""

    def __init__(
        self,
        session_id: Optional[str] = None,
        system_instruction: Optional[str] = None,
        max_history: int = 20
    ):
        self.session_id = session_id or str(uuid.uuid4())
        self.messages: List[Message] = []
        self.system_instruction = system_instruction or "You are Gemini, a helpful and intelligent AI assistant."
        self.max_history = max_history
        self.created_at = time.time()
        self.last_accessed = time.time()

    def add_message(
        self,
        role: str,
        content: str,
        image_data: Optional[str] = None
    ) -> Message:
        """Add a new message and maintain bounded history."""
        self.last_accessed = time.time()
        msg = Message(role=role, content=content, image_data=image_data)
        self.messages.append(msg)

        # Enforce memory bounds (keep most recent turns)
        if len(self.messages) > self.max_history * 2:
            self.messages = self.messages[-(self.max_history * 2):]

        return msg

    def get_history(self) -> List[Dict[str, Any]]:
        """Return history formatted as a list of dictionaries."""
        self.last_accessed = time.time()
        return [msg.to_dict() for msg in self.messages]

    def clear(self):
        """Clear all messages in the session."""
        self.messages = []
        self.last_accessed = time.time()

    def is_expired(self, expiry_seconds: float) -> bool:
        """Check if the session has expired due to inactivity."""
        return (time.time() - self.last_accessed) > expiry_seconds


class ChatManager:
    """
    Manager class responsible for active chat session pooling,
    lifecycle management, and state storage.
    """

    def __init__(self, expiry_hours: int = 24, max_history: int = 20):
        self.sessions: Dict[str, ChatSession] = {}
        self.expiry_seconds = expiry_hours * 3600
        self.max_history = max_history

    def get_or_create_session(
        self,
        session_id: Optional[str] = None,
        system_instruction: Optional[str] = None
    ) -> ChatSession:
        """Retrieve an existing session or create a new one."""
        self.cleanup_expired()

        if not session_id or session_id not in self.sessions:
            session = ChatSession(
                session_id=session_id,
                system_instruction=system_instruction,
                max_history=self.max_history
            )
            self.sessions[session.session_id] = session
            return session

        session = self.sessions[session_id]
        if system_instruction:
            session.system_instruction = system_instruction
        session.last_accessed = time.time()
        return session

    def delete_session(self, session_id: str) -> bool:
        """Delete a session by its ID."""
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False

    def cleanup_expired(self):
        """Purge sessions that have exceeded the inactivity expiry threshold."""
        expired_keys = [
            sid for sid, s in self.sessions.items()
            if s.is_expired(self.expiry_seconds)
        ]
        for sid in expired_keys:
            del self.sessions[sid]