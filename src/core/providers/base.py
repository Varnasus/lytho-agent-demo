"""Abstract base class for LLM providers.

This module defines the provider abstraction pattern. By abstracting
the LLM provider interface, we can:
- Swap providers without changing agent code
- Test agents with mock providers
- Support multiple providers with different APIs
- Standardize tool calling across providers
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from typing_extensions import TypedDict


class ProviderResponse(TypedDict, total=False):
    """Standardized response format from all providers.

    This ensures agents can work with any provider without
    needing provider-specific logic.
    """

    content: str  # The text response from the LLM
    tool_calls: list[dict[str, Any]]  # Tool calls if LLM wants to use tools
    finish_reason: str  # Why the generation stopped (e.g., "stop", "tool_use")


class LLMProvider(ABC):
    """Abstract base class for LLM providers.

    All LLM providers must implement this interface to work with agents.
    This abstraction allows agents to be provider-agnostic.
    """

    @abstractmethod
    def generate(
        self, messages: list[dict[str, Any]], tools: list[dict[str, Any]] | None = None
    ) -> ProviderResponse:
        """Generate a response from the LLM.

        Args:
            messages: Conversation history in provider-agnostic format.
                Each message is a dict with 'role' and 'content' keys.
            tools: Optional list of tool schemas for function calling.
                Format depends on provider but should be standardized.

        Returns:
            ProviderResponse dict with:
                - content: The text response
                - tool_calls: List of tool calls if LLM wants to use tools
                - finish_reason: Why generation stopped

        Raises:
            ProviderError: If the API call fails or returns invalid response.
        """
        pass

    @abstractmethod
    def stream_generate(
        self, messages: list[dict[str, Any]], tools: list[dict[str, Any]] | None = None
    ) -> Any:
        """Stream responses from the LLM (placeholder for future implementation).

        This is a placeholder method for streaming support, which we're
        not implementing in this teaching example.

        Args:
            messages: Conversation history.
            tools: Optional tool schemas.

        Returns:
            Generator or async generator of response chunks.
        """
        pass

