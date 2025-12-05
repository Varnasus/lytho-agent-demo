# Core Development Guidelines

This document outlines code style, quality standards, and development practices for the Agent Orchestration Demo.

## Code Style

### Type Hints

- **Required**: All functions must have type hints
- **Use**: `from __future__ import annotations` for forward references
- **Example**:
  ```python
  def create_issue(title: str, description: str | None = None) -> dict[str, Any]:
      ...
  ```

### Docstrings

- **Required**: All public functions and classes
- **Format**: Google-style docstrings
- **Focus**: Explain **why**, not just **what**
- **Example**:
  ```python
  def execute(self, user_message: str) -> str:
      """Execute agent with user message.

      This method runs the agent loop, coordinating LLM reasoning
      with tool execution until a final response is generated.

      Args:
          user_message: User's input message.

      Returns:
          Final agent response as string.
      """
  ```

### Comments

- **Purpose**: Explain patterns and decisions
- **Avoid**: Comments that just restate code
- **Focus**: Explain **why** code exists, not **what** it does

### Formatting

- **Tool**: Ruff formatter
- **Line Length**: 100 characters
- **Quote Style**: Double quotes
- **Run**: `ruff format .`

## Code Quality

### Linting

- **Tool**: Ruff
- **Run**: `ruff check .`
- **Fix**: `ruff check . --fix`

### Type Checking

- **Tool**: MyPy
- **Run**: `mypy src/`
- **Strict**: Enabled (disallow_untyped_defs)

### Testing

- **Framework**: Pytest
- **Coverage**: Aim for comprehensive integration tests
- **Fixtures**: Use fixtures for common test setup
- **Mocks**: Mock external APIs and providers

## Architecture Principles

### Separation of Concerns

- Agents orchestrate, tools execute
- Providers abstract LLM differences
- Clear boundaries between layers

### Simplicity Over Optimization

- Focus on clarity, not performance
- Use simple patterns, not advanced techniques
- Prioritize teaching value

### Type Safety

- Use type hints throughout
- Validate inputs with Pydantic where appropriate
- Catch type errors early with MyPy

## File Organization

### Module Structure

```
src/
├── agents/          # Domain-specific agents
├── core/            # Core orchestration patterns
├── integrations/    # External API integrations
├── models/          # Data models
├── cli/             # Command-line interface
└── utils/           # Utilities
```

### Import Style

- **Absolute imports**: Use `from src.core import AgentBase`
- **Group imports**: Standard library, third-party, local
- **Order**: Alphabetical within groups

## Error Handling

### Basic Error Handling

- Use try/except for expected errors
- Return errors in standardized format
- Don't hide errors - let agents handle them

### Example

```python
try:
    result = self.linear_client.create_issue(title)
    return result
except Exception as e:
    return {"success": False, "error": str(e)}
```

## Testing Standards

### Test Structure

- One test file per module
- Descriptive test names
- Clear setup/execute/verify pattern

### Fixtures

- Use fixtures for common setup
- Mock external dependencies
- Keep fixtures focused

### Integration Tests

- Test full workflows
- Use `@pytest.mark.integration`
- Demonstrate patterns, not just functionality

## Documentation Standards

### Code Comments

- Explain **why**, not **what**
- Document patterns and decisions
- Keep comments up to date

### Docstrings

- Google-style format
- Include Args and Returns
- Explain purpose and usage

### README

- Clear installation instructions
- Usage examples
- Architecture overview

## Quality Gates

Before committing:

1. ✅ `ruff check .` - No linting errors
2. ✅ `ruff format . --check` - Code formatted
3. ✅ `mypy src/` - Type checking passes
4. ✅ `pytest` - All tests pass
5. ✅ Manual review - Code is clear and well-documented

## Questions?

- Follow existing code patterns
- Prioritize clarity over cleverness
- Focus on teaching value
