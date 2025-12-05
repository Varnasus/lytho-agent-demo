# Agent Development Guidelines

This document provides guidelines for developing agents in the Agent Orchestration Demo.

## Agent Architecture

### Extending AgentBase

All agents should extend `AgentBase`. This provides:
- Agent loop orchestration
- Tool execution coordination
- Conversation history management

**Example**:
```python
from src.core import AgentBase, LLMProvider

class MyAgent(AgentBase):
    def __init__(self, provider: LLMProvider):
        super().__init__(provider)
        self._register_tools()
        self._set_system_prompt()
```

### Agent Responsibilities

Agents should:
- ✅ Register domain-specific tools
- ✅ Set appropriate system prompts
- ✅ Handle domain-specific logic
- ❌ NOT implement LLM provider logic
- ❌ NOT implement tool execution details

## Tool Registration

### Registering Tools

Tools must be registered with:
1. **Name**: Unique identifier
2. **Function**: Callable to execute
3. **Schema**: Description for LLM

**Example**:
```python
self.tool_manager.register_tool(
    name="create_issue",
    function=self._create_issue_tool,
    schema={
        "function": {
            "name": "create_issue",
            "description": "Create a new issue in Linear",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Issue title"},
                },
                "required": ["title"],
            },
        }
    },
)
```

### Tool Schemas

Schemas should:
- ✅ Clearly describe what the tool does
- ✅ Specify all parameters with types
- ✅ Include parameter descriptions
- ✅ Mark required parameters
- ❌ NOT be overly complex

### Tool Functions

Tool functions should:
- ✅ Handle errors gracefully
- ✅ Return standardized format
- ✅ Validate inputs
- ❌ NOT raise exceptions (return errors instead)

**Example**:
```python
def _create_issue_tool(self, title: str) -> dict[str, Any]:
    try:
        result = self.client.create_issue(title)
        return result
    except Exception as e:
        return {"success": False, "error": str(e)}
```

## System Prompts

### Writing System Prompts

System prompts should:
- ✅ Clearly define agent role
- ✅ Explain available tools
- ✅ Set appropriate personality
- ✅ Provide usage examples
- ❌ NOT be overly verbose
- ❌ NOT include optimization hints

### Personality Guidelines

- **Professional**: Clear, helpful, direct
- **Educational**: Explain what's happening
- **Consistent**: Same personality throughout
- **Not Sarcastic**: Avoid humor that might confuse

**Example (Droid personality)**:
```
You are a helpful project management assistant integrated with Linear.
Your role is to help users create and manage tasks, tickets, and projects.

When users ask you to create tasks:
- Use the create_linear_issue tool
- Provide clear, professional responses
- Include the issue identifier in your response
```

## Testing Agents

### Integration Tests

Test the full agent workflow:
1. User sends message
2. Agent processes with LLM
3. LLM requests tool
4. Tool executes
5. LLM responds

**Example**:
```python
def test_agent_creates_issue(mock_provider, mock_client, agent):
    # Setup mocks
    mock_provider.set_response({"tool_calls": [...]})
    mock_provider.set_response({"content": "Issue created"})
    
    # Execute
    response = agent.execute("Create a ticket")
    
    # Verify
    mock_client.create_issue.assert_called_once()
    assert "created" in response.lower()
```

### Mocking Dependencies

- Mock LLM providers (use `MockLLMProvider`)
- Mock external APIs (use `MagicMock`)
- Keep mocks focused and simple

### Test Coverage

Focus on:
- ✅ Full workflow tests
- ✅ Error handling tests
- ✅ Tool execution tests
- ❌ NOT unit tests for every method

## Common Patterns

### Initialization Pattern

```python
def __init__(self, provider: LLMProvider, client: ExternalClient | None = None):
    super().__init__(provider)
    self.client = client or ExternalClient()
    self._register_tools()
    self._set_system_prompt()
```

### Tool Registration Pattern

```python
def _register_tools(self) -> None:
    self.tool_manager.register_tool(
        name="tool_name",
        function=self._tool_function,
        schema={...},
    )
```

### System Prompt Pattern

```python
def _set_system_prompt(self) -> None:
    prompt = "You are a helpful assistant..."
    self.conversation_history.append({"role": "system", "content": prompt})
```

## Best Practices

### Do

- ✅ Extend `AgentBase` for all agents
- ✅ Register tools in `__init__`
- ✅ Use clear tool names and descriptions
- ✅ Handle errors gracefully
- ✅ Write comprehensive integration tests
- ✅ Keep system prompts focused

### Don't

- ❌ Implement LLM provider logic in agents
- ❌ Hardcode tool execution logic
- ❌ Use advanced retry patterns (keep it simple)
- ❌ Optimize prompts (focus on clarity)
- ❌ Add unnecessary complexity

## Examples

See `src/agents/pm_agent.py` for a complete example of:
- Extending `AgentBase`
- Registering tools
- Setting system prompts
- Handling tool execution

## Questions?

- Follow the PM Agent pattern
- Keep it simple and clear
- Focus on teaching value
