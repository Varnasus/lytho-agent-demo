"""Tool management system for agent tool calling.

This module implements the tool calling pattern. Tools are callable functions
that agents can invoke. The ToolManager:
- Registers tools with schemas (for LLM to understand what tools do)
- Validates tool schemas
- Executes tools when agents request them
- Handles errors gracefully
"""

from __future__ import annotations

import json
from typing import Any, Callable

from typing_extensions import TypedDict


class ToolSchema(TypedDict):
    """Schema describing a tool for the LLM.

    This format is compatible with OpenAI function calling and
    can be converted to other provider formats as needed.
    """

    function: dict[str, Any]  # Contains name, description, parameters
    type: str  # Always "function" for function calling


class ToolManager:
    """Manages tool registration and execution for agents.

    Agents register tools with schemas, and the ToolManager:
    1. Validates tool schemas
    2. Provides schemas to LLM (so LLM knows what tools are available)
    3. Executes tools when LLM requests them
    4. Returns results in standardized format
    """

    def __init__(self):
        """Initialize tool manager with empty tool registry."""
        # Registry: tool_name -> (function, schema)
        self._tools: dict[str, tuple[Callable[..., Any], ToolSchema]] = {}

    def register_tool(
        self, name: str, function: Callable[..., Any], schema: dict[str, Any]
    ) -> None:
        """Register a tool for agent use.

        Tools must have a schema that describes:
        - name: Tool identifier
        - description: What the tool does (for LLM)
        - parameters: JSON schema for tool arguments

        Args:
            name: Unique tool name (must match schema function name).
            function: Callable function to execute.
            schema: Tool schema dict with function name, description, parameters.

        Raises:
            ValueError: If schema is invalid or name mismatch.
        """
        # Validate schema structure
        if "function" not in schema:
            raise ValueError(f"Tool schema for '{name}' must have 'function' key")

        func_info = schema["function"]
        schema_name = func_info.get("name")
        if schema_name != name:
            raise ValueError(
                f"Tool name '{name}' doesn't match schema name '{schema_name}'"
            )

        if "description" not in func_info:
            raise ValueError(f"Tool '{name}' schema must have 'description'")

        if "parameters" not in func_info:
            raise ValueError(f"Tool '{name}' schema must have 'parameters'")

        # Store tool with schema
        tool_schema: ToolSchema = {
            "type": "function",
            "function": func_info,
        }
        self._tools[name] = (function, tool_schema)

    def execute_tool(self, name: str, arguments: dict[str, Any] | str) -> dict[str, Any]:
        """Execute a registered tool.

        Args:
            name: Tool name to execute.
            arguments: Tool arguments as dict or JSON string.

        Returns:
            Dict with tool execution result:
                - tool_call_id: ID of the tool call (if provided)
                - content: Result content (string or dict)
                - error: Error message if execution failed

        Raises:
            KeyError: If tool is not registered.
        """
        if name not in self._tools:
            raise KeyError(f"Tool '{name}' is not registered")

        function, _ = self._tools[name]

        # Parse arguments if string
        if isinstance(arguments, str):
            try:
                arguments = json.loads(arguments)
            except json.JSONDecodeError as e:
                return {
                    "tool_call_id": "",
                    "content": "",
                    "error": f"Invalid JSON arguments: {e}",
                }

        # Execute tool with error handling
        try:
            result = function(**arguments)
            # Convert result to string if needed (for LLM consumption)
            if isinstance(result, dict):
                content = json.dumps(result)
            elif isinstance(result, str):
                content = result
            else:
                content = str(result)

            return {
                "tool_call_id": "",  # Will be set by caller if needed
                "content": content,
            }
        except Exception as e:
            # Return error in standardized format (don't raise - let agent handle)
            return {
                "tool_call_id": "",
                "content": "",
                "error": f"Tool execution error: {e}",
            }

    def get_tool_schemas(self) -> list[ToolSchema]:
        """Get all registered tool schemas for LLM.

        Returns:
            List of tool schemas in OpenAI-compatible format.
        """
        return [schema for _, schema in self._tools.values()]

    def has_tool(self, name: str) -> bool:
        """Check if a tool is registered.

        Args:
            name: Tool name to check.

        Returns:
            True if tool is registered, False otherwise.
        """
        return name in self._tools

