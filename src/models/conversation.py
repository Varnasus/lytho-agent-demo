"""Simple conversation and message models.

This module provides clean data structures for representing conversations
between users and agents. These are in-memory models designed for clarity
and simplicity - no database persistence in this teaching example.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Message:
    """Represents a single message in a conversation.

    Messages can be from users, assistants, or system. They may also
    contain tool calls (when the assistant wants to use tools) or
    tool results (when tools have been executed).

    Attributes:
        role: Message role - "user", "assistant", "system", or "tool_results".
        content: The message content text.
        tool_calls: Optional list of tool calls (for assistant messages).
        tool_results: Optional list of tool results (for tool_results messages).
    """

    role: str
    content: str
    tool_calls: list[dict[str, Any]] | None = None
    tool_results: list[dict[str, Any]] | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert message to dictionary format for LLM providers.

        Returns:
            Dictionary representation of the message.
        """
        result: dict[str, Any] = {
            "role": self.role,
            "content": self.content,
        }
        if self.tool_calls:
            result["tool_calls"] = self.tool_calls
        if self.tool_results:
            result["tool_results"] = self.tool_results
        return result

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Message:
        """Create Message from dictionary.

        Args:
            data: Dictionary with role, content, and optional tool_calls/tool_results.

        Returns:
            Message instance.
        """
        return cls(
            role=data.get("role", "user"),
            content=data.get("content", ""),
            tool_calls=data.get("tool_calls"),
            tool_results=data.get("tool_results"),
        )


@dataclass
class Conversation:
    """Represents a conversation between user and agent.

    A conversation maintains a list of messages and optional metadata.
    This is a simple in-memory structure - no persistence layer.

    Attributes:
        messages: List of messages in the conversation.
        metadata: Optional dictionary for storing conversation metadata.
    """

    messages: list[Message] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def add_message(self, message: Message) -> None:
        """Add a message to the conversation.

        Args:
            message: Message to add.
        """
        self.messages.append(message)

    def to_dict_list(self) -> list[dict[str, Any]]:
        """Convert conversation to list of message dicts.

        This format is compatible with LLM provider APIs.

        Returns:
            List of message dictionaries.
        """
        return [msg.to_dict() for msg in self.messages]

    def clear(self) -> None:
        """Clear all messages from the conversation."""
        self.messages.clear()

    def get_last_message(self) -> Message | None:
        """Get the last message in the conversation.

        Returns:
            Last message or None if conversation is empty.
        """
        return self.messages[-1] if self.messages else None
