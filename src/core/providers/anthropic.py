"""Anthropic (Claude) provider implementation.

This module implements the LLMProvider interface for Anthropic's Claude API.
It handles Anthropic-specific message formatting and tool calling.
"""

from __future__ import annotations

import os
from typing import Any

from anthropic import Anthropic

from src.core.providers.base import LLMProvider, ProviderResponse


class AnthropicProvider(LLMProvider):
    """Anthropic Claude provider implementation.

    This provider uses Anthropic's SDK and formats messages according to
    Anthropic's API requirements. Anthropic uses a different message format
    than OpenAI (system messages are separate, tool_use blocks are different).
    """

    def __init__(self, api_key: str | None = None, model: str = "claude-3-5-sonnet-20241022"):
        """Initialize Anthropic provider.

        Args:
            api_key: Anthropic API key. If None, reads from ANTHROPIC_API_KEY env var.
            model: Model name to use. Defaults to Claude 3.5 Sonnet.
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("Anthropic API key required. Set ANTHROPIC_API_KEY env var.")
        self.model = model
        self.client = Anthropic(api_key=self.api_key)

    def generate(
        self, messages: list[dict[str, Any]], tools: list[dict[str, Any]] | None = None
    ) -> ProviderResponse:
        """Generate response using Anthropic API.

        Anthropic uses a different message format:
        - System messages are passed separately (not in messages array)
        - Tool results are included as messages with role="user" and tool_use_id
        - Tool calls come back as tool_use blocks in assistant messages

        Args:
            messages: Conversation history. System messages should be extracted.
            tools: Tool schemas in Anthropic format.

        Returns:
            Standardized ProviderResponse dict.
        """
        # Separate system messages (Anthropic requires them separately)
        system_messages = [msg["content"] for msg in messages if msg.get("role") == "system"]
        system_content = "\n".join(system_messages) if system_messages else None

        # Filter out system messages from main messages array
        conversation_messages = [
            msg for msg in messages if msg.get("role") != "system"
        ]

        # Convert messages to Anthropic format
        # Anthropic expects: role (user/assistant), content (string or list)
        anthropic_messages: list[dict[str, Any]] = []
        for msg in conversation_messages:
            role = msg["role"]
            content = msg["content"]

            # Handle tool results (Anthropic format: role="user", content with tool_use_id)
            if role == "tool_results":
                # Convert tool results to Anthropic format
                tool_results = msg.get("tool_results", [])
                anthropic_content = []
                for result in tool_results:
                    anthropic_content.append({
                        "type": "tool_result",
                        "tool_use_id": result.get("tool_call_id") or result.get("id", ""),
                        "content": result.get("content") or str(result.get("result", "")),
                    })
                anthropic_messages.append({"role": "user", "content": anthropic_content})
            elif role == "assistant":
                # Assistant messages may contain tool_use blocks
                # If we have tool_calls, convert them to Anthropic format
                if "tool_calls" in msg:
                    content_list = [{"type": "text", "text": content}]
                    for tool_call in msg["tool_calls"]:
                        content_list.append({
                            "type": "tool_use",
                            "id": tool_call.get("id", ""),
                            "name": tool_call.get("function", {}).get("name", ""),
                            "input": tool_call.get("function", {}).get("arguments", {}),
                        })
                    anthropic_messages.append({"role": "assistant", "content": content_list})
                else:
                    anthropic_messages.append({"role": "assistant", "content": content})
            else:
                # User messages
                anthropic_messages.append({"role": "user", "content": content})

        # Convert tools to Anthropic format
        anthropic_tools = None
        if tools:
            anthropic_tools = []
            for tool in tools:
                anthropic_tools.append({
                    "name": tool["function"]["name"],
                    "description": tool["function"].get("description", ""),
                    "input_schema": tool["function"]["parameters"],
                })

        try:
            # Call Anthropic API
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=system_content,
                messages=anthropic_messages,
                tools=anthropic_tools,
            )

            # Extract content and tool calls from response
            content_parts = []
            tool_calls = []

            # Anthropic returns content as a list of blocks
            for block in response.content:
                if block.type == "text":
                    content_parts.append(block.text)
                elif block.type == "tool_use":
                    # Convert Anthropic tool_use to standardized format
                    tool_calls.append({
                        "id": block.id,
                        "function": {
                            "name": block.name,
                            "arguments": block.input,
                        },
                    })

            content = "".join(content_parts)

            # Build standardized response
            result: ProviderResponse = {
                "content": content,
                "finish_reason": response.stop_reason or "stop",
            }

            if tool_calls:
                result["tool_calls"] = tool_calls

            return result

        except Exception as e:
            # Re-raise with context for better error messages
            raise RuntimeError(f"Anthropic API error: {e}") from e

    def stream_generate(
        self, messages: list[dict[str, Any]], tools: list[dict[str, Any]] | None = None
    ) -> Any:
        """Stream responses (placeholder - not implemented in teaching example)."""
        raise NotImplementedError("Streaming not implemented in this teaching example")

