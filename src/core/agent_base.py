"""Abstract base class for LLM agents.

This module implements the core agent orchestration pattern:
1. Agent receives user message
2. Agent sends messages to LLM (with available tools)
3. LLM responds (possibly requesting tool calls)
4. Agent executes tools if needed
5. Agent sends tool results back to LLM
6. Loop until LLM provides final answer

This is the heart of the agent pattern - the orchestration loop that
coordinates LLM reasoning with tool execution.
"""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from typing import Any

from src.core.providers.base import LLMProvider
from src.core.tool_manager import ToolManager


class AgentBase(ABC):
    """Abstract base class for all agents.

    This class implements the core agent loop pattern. Subclasses should:
    - Initialize with LLM provider and tool manager
    - Optionally register tools in __init__
    - Implement any domain-specific logic

    The agent maintains conversation history and orchestrates the
    LLM-tool interaction loop automatically.
    """

    def __init__(self, provider: LLMProvider, tool_manager: ToolManager | None = None):
        """Initialize agent with LLM provider and tool manager.

        Args:
            provider: LLM provider instance (Anthropic, Groq, etc.).
            tool_manager: Tool manager instance. If None, creates new one.
        """
        self.provider = provider
        self.tool_manager = tool_manager or ToolManager()
        # Conversation history: list of message dicts
        # Format: {"role": "user|assistant|system|tool", "content": "..."}
        self.conversation_history: list[dict[str, Any]] = []

    def execute(self, user_message: str) -> str:
        """Execute agent with user message.

        This is the main entry point. It runs the agent loop:
        1. Add user message to history
        2. Loop: LLM → tools → LLM → tools → ... until done
        3. Return final response

        Args:
            user_message: User's input message.

        Returns:
            Final agent response as string.
        """
        return self._run_agent_loop(user_message)

    def _run_agent_loop(self, user_message: str) -> str:
        """Core agent orchestration loop.

        This is the heart of the agent pattern:
        1. Send messages to LLM
        2. Check if LLM wants to call tools
        3. Execute tools if needed
        4. Loop back to LLM with tool results
        5. Return final response when done

        The loop continues until the LLM provides a final answer
        without requesting more tools.

        Args:
            user_message: Initial user message.

        Returns:
            Final agent response.
        """
        # Add user message to conversation history
        self._add_message("user", user_message)

        # Main agent loop
        while True:
            # Get available tool schemas (if any)
            tool_schemas = self.tool_manager.get_tool_schemas()
            
            # Get LLM response with available tools
            response = self.provider.generate(
                messages=self.conversation_history,
                tools=tool_schemas if tool_schemas else None,
            )

            # Check if LLM wants to use tools
            tool_calls = response.get("tool_calls")
            if tool_calls:
                # LLM wants to call tools - execute them and loop back
                tool_results = self._execute_tool_calls(tool_calls)

                # Add assistant message with tool calls to history
                self._add_message("assistant", response["content"], tool_calls=tool_calls)

                # Add tool results to history (for next LLM call)
                # Format: content is the list of tool results
                self._add_message("tool_results", "", tool_results=tool_results)

                # Continue loop - LLM will process tool results
                continue

            # No tools needed - we're done!
            # Add final assistant response to history
            self._add_message("assistant", response["content"])
            return response["content"]

    def _execute_tool_calls(self, tool_calls: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Execute tool calls requested by LLM.

        This method:
        1. Extracts tool name and arguments from each tool call
        2. Executes tools via ToolManager
        3. Returns results in format LLM expects

        Args:
            tool_calls: List of tool call dicts from LLM response.

        Returns:
            List of tool result dicts for LLM.
        """
        tool_results = []

        for tool_call in tool_calls:
            # Extract tool information
            tool_id = tool_call.get("id", "")
            function_info = tool_call.get("function", {})
            tool_name = function_info.get("name", "")
            arguments_str = function_info.get("arguments", "{}")

            # Parse arguments (may be string or dict)
            if isinstance(arguments_str, str):
                try:
                    arguments = json.loads(arguments_str)
                except json.JSONDecodeError:
                    arguments = {}
            else:
                arguments = arguments_str

            # Execute tool
            result = self.tool_manager.execute_tool(tool_name, arguments)

            # Add tool call ID to result (LLM needs this to match results to calls)
            result["tool_call_id"] = tool_id
            result["tool_name"] = tool_name

            tool_results.append(result)

        return tool_results

    def _add_message(
        self,
        role: str,
        content: str,
        tool_calls: list[dict[str, Any]] | None = None,
        tool_results: list[dict[str, Any]] | None = None,
    ) -> None:
        """Add message to conversation history.

        This maintains the conversation context that the LLM uses
        to understand the conversation flow and tool usage.

        Args:
            role: Message role (user, assistant, system, tool_results).
            content: Message content.
            tool_calls: Optional tool calls (for assistant messages).
            tool_results: Optional tool results (for tool_results messages).
        """
        message: dict[str, Any] = {"role": role, "content": content}

        if tool_calls:
            message["tool_calls"] = tool_calls

        if tool_results:
            message["tool_results"] = tool_results

        self.conversation_history.append(message)

    def reset_conversation(self) -> None:
        """Reset conversation history.

        Useful for starting fresh conversations or testing.
        """
        self.conversation_history = []

