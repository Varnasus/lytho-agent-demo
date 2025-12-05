"""Groq provider implementation.

This module implements the LLMProvider interface for Groq's API.
Groq uses OpenAI-compatible format, making it easier to implement than
Anthropic (which has a different message structure).
"""

from __future__ import annotations

import os
from typing import Any

from groq import Groq

from src.core.providers.base import LLMProvider, ProviderResponse


class GroqProvider(LLMProvider):
    """Groq provider implementation.

    Groq uses OpenAI-compatible API format, which is simpler than Anthropic:
    - Messages use standard OpenAI format (role, content)
    - Tool calls use OpenAI function calling format
    - Tool results are added as messages with role="tool"
    """

    def __init__(self, api_key: str | None = None, model: str = "llama-3.1-70b-versatile"):
        """Initialize Groq provider.

        Args:
            api_key: Groq API key. If None, reads from GROQ_API_KEY env var.
            model: Model name to use. Defaults to Llama 3.1 70B.
        """
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("Groq API key required. Set GROQ_API_KEY env var.")
        self.model = model
        self.client = Groq(api_key=self.api_key)

    def generate(
        self, messages: list[dict[str, Any]], tools: list[dict[str, Any]] | None = None
    ) -> ProviderResponse:
        """Generate response using Groq API.

        Groq uses OpenAI-compatible format, so message conversion is simpler:
        - Messages are already in the right format
        - Tools use OpenAI function calling format
        - Tool calls come back as function_call objects

        Args:
            messages: Conversation history in OpenAI format.
            tools: Tool schemas in OpenAI function calling format.

        Returns:
            Standardized ProviderResponse dict.
        """
        # Convert messages to OpenAI format
        # OpenAI/Groq expects tool results as separate messages with role="tool"
        groq_messages: list[dict[str, Any]] = []
        for msg in messages:
            role = msg.get("role")
            
            # Convert tool_results to OpenAI tool message format
            if role == "tool_results":
                # OpenAI format: each tool result is a separate message with role="tool"
                tool_results = msg.get("tool_results", [])
                for result in tool_results:
                    groq_messages.append({
                        "role": "tool",
                        "tool_call_id": result.get("tool_call_id", ""),
                        "content": result.get("content", ""),
                    })
            else:
                # Other messages are already in correct format
                groq_messages.append(msg)

        # Convert tools to OpenAI format (Groq uses OpenAI format)
        groq_tools = None
        if tools:
            # Tools are already in OpenAI format, but we need to ensure structure
            groq_tools = []
            for tool in tools:
                groq_tools.append({
                    "type": "function",
                    "function": {
                        "name": tool["function"]["name"],
                        "description": tool["function"].get("description", ""),
                        "parameters": tool["function"].get("parameters", {}),
                    },
                })

        try:
            # Call Groq API (OpenAI-compatible)
            response = self.client.chat.completions.create(
                model=self.model,
                messages=groq_messages,  # Use converted messages
                tools=groq_tools,
                tool_choice="auto",  # Let model decide when to use tools
            )

            # Extract response from OpenAI-compatible format
            message = response.choices[0].message
            content = message.content or ""

            # Extract tool calls if present
            tool_calls = []
            if message.tool_calls:
                for tool_call in message.tool_calls:
                    # Convert OpenAI tool_call to standardized format
                    tool_calls.append({
                        "id": tool_call.id,
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": tool_call.function.arguments,
                        },
                    })

            # Build standardized response
            result: ProviderResponse = {
                "content": content,
                "finish_reason": response.choices[0].finish_reason or "stop",
            }

            if tool_calls:
                result["tool_calls"] = tool_calls

            return result

        except Exception as e:
            # Re-raise with context for better error messages
            raise RuntimeError(f"Groq API error: {e}") from e

    def stream_generate(
        self, messages: list[dict[str, Any]], tools: list[dict[str, Any]] | None = None
    ) -> Any:
        """Stream responses (placeholder - not implemented in teaching example)."""
        raise NotImplementedError("Streaming not implemented in this teaching example")

