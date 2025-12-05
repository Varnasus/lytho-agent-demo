"""Data models for agent conversations.

This module provides simple data structures for managing conversations
and messages. These are in-memory models - no database persistence.
"""

from src.models.conversation import Conversation, Message

__all__ = ["Message", "Conversation"]
