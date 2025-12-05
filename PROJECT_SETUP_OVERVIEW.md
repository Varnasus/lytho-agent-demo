# Project Setup & Architecture Decisions

This document explains the architecture decisions and design philosophy behind the Agent Orchestration Demo. It focuses on **why** we made certain choices, not just **what** we built.

## Purpose

This is a **teaching example** demonstrating agent orchestration patterns. The focus is on:
- **Clarity**: Code should be easy to understand
- **Patterns**: Demonstrate core agent patterns
- **Education**: Help others learn agent architecture

This is **not** a production system. It prioritizes clarity over optimization.

## Architecture Overview

```
┌─────────────────────────────────────────────────┐
│                 CLI Interface                   │
│            (User Interaction Layer)             │
└─────────────────┬───────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────┐
│              PM Agent (Droid)                   │
│         (Task Processing & Routing)             │
└─────────────────┬───────────────────────────────┘
                  │
        ┌─────────┴─────────┐
        │                   │
┌───────▼────────┐  ┌───────▼────────┐
│  Tool Manager  │  │  LLM Provider  │
│ (Tool Calling) │  │  (Anthropic/   │
│                │  │     Groq)      │
└───────┬────────┘  └────────────────┘
        │
┌───────▼────────┐
│ Linear Client  │
│ (API Integration)
└────────────────┘
```

## Design Philosophy

### 1. Separation of Concerns

**Decision**: Separate agents, tools, and providers into distinct layers.

**Why**:
- **Testability**: Each layer can be tested independently
- **Extensibility**: Easy to add new agents, tools, or providers
- **Clarity**: Clear boundaries make code easier to understand

**Example**: The PM Agent doesn't know how Linear API works - it just calls tools. The Linear client doesn't know about agents - it just handles API calls.

### 2. Provider Abstraction

**Decision**: Abstract LLM providers behind a common interface.

**Why**:
- **Flexibility**: Swap providers without changing agent code
- **Testing**: Mock providers for testing
- **Cost Optimization**: Use cheaper providers for development

**Implementation**: `LLMProvider` interface ensures all providers implement the same methods. Agents work with the interface, not specific providers.

### 3. Tool-Based Architecture

**Decision**: Use a tool calling pattern where agents request tools, not direct API calls.

**Why**:
- **LLM Integration**: LLMs understand tool schemas and can decide when to use them
- **Validation**: Tool schemas validate inputs before execution
- **Error Handling**: Standardized error handling across tools

**Implementation**: `ToolManager` registers tools with schemas. Agents provide schemas to LLMs. LLMs request tools when needed.

### 4. Simple Data Models

**Decision**: Use in-memory data structures, no database.

**Why**:
- **Simplicity**: Focus on agent patterns, not persistence
- **Clarity**: Easier to understand without database complexity
- **Teaching**: Demonstrates core patterns without infrastructure overhead

**Trade-off**: No persistence means conversations don't survive restarts. This is acceptable for a teaching example.

## Technology Choices

### Python 3.11+

**Why**: Modern type hints, better error messages, performance improvements.

### Pydantic

**Why**: Type validation, clear data structures, good error messages.

### Rich

**Why**: Beautiful CLI output improves user experience and makes the demo more engaging.

### Pytest

**Why**: Industry standard, great fixtures, clear test structure.

### Ruff

**Why**: Fast, modern, combines linting and formatting.

### MyPy

**Why**: Static type checking catches errors early and improves code quality.

## Key Patterns Demonstrated

### 1. Agent Loop Pattern

**What**: Agent receives message → LLM processes → Tools execute → LLM responds → Repeat until done.

**Why**: This is the core pattern of LLM agents. The loop continues until the LLM provides a final answer without requesting more tools.

**Code**: See `AgentBase._run_agent_loop()` for implementation.

### 2. Tool Registration Pattern

**What**: Tools register with schemas. Agents provide schemas to LLMs. LLMs request tools when needed.

**Why**: This pattern allows LLMs to understand available tools and decide when to use them. It's the standard pattern for function calling.

**Code**: See `PMAgent._register_linear_tools()` for example.

### 3. Provider Abstraction Pattern

**What**: Common interface for all LLM providers. Agents work with interface, not specific providers.

**Why**: Allows swapping providers without changing agent code. Essential for flexibility and testing.

**Code**: See `src/core/providers/base.py` for interface definition.

## What We Don't Include

### Advanced Retry Logic

**Why Not**: This is IP/proprietary optimization. We demonstrate basic error handling, not advanced retry strategies.

### Prompt Optimization

**Why Not**: This is IP. We use clear, simple prompts focused on teaching, not optimization.

### Database Persistence

**Why Not**: Adds complexity without teaching value. Focus is on agent patterns, not infrastructure.

### Advanced Monitoring

**Why Not**: Adds complexity. Basic logging is sufficient for teaching.

## How to Extend This Demo

### Add a New Tool

1. Create tool function in integration module
2. Register with `ToolManager` in agent
3. Provide schema describing tool
4. Test tool execution

**Example**: See `PMAgent._register_linear_tools()`.

### Add a New Agent

1. Extend `AgentBase`
2. Register domain-specific tools
3. Set system prompt
4. Implement domain logic

**Example**: See `PMAgent` implementation.

### Add a New Provider

1. Implement `LLMProvider` interface
2. Convert messages to provider format
3. Handle tool calling format
4. Return standardized response

**Example**: See `AnthropicProvider` and `GroqProvider`.

## Testing Philosophy

### Focus on Integration Tests

**Why**: Integration tests demonstrate the full workflow and show how components interact.

**Example**: `test_pm_agent.py` shows complete agent workflow.

### Use Mocks for External APIs

**Why**: Makes tests fast, reliable, and predictable. No dependency on external services.

**Example**: `conftest.py` provides mock providers and clients.

### Test Error Handling

**Why**: Error handling is critical for agent reliability. Tests verify graceful failure.

**Example**: `test_pm_agent_handles_linear_error()` demonstrates error handling.

## Code Quality Standards

### Type Hints

**Why**: Improve code clarity and catch errors early.

**Requirement**: All functions should have type hints.

### Docstrings

**Why**: Explain **why** code exists, not just **what** it does.

**Requirement**: All public functions and classes should have docstrings.

### Comments

**Why**: Explain patterns and decisions, not obvious code.

**Requirement**: Comments should explain **why**, not **what**.

## Questions?

- **Why this architecture?** Focus on teaching patterns, not optimization.
- **Why no database?** Simplicity - focus on agent patterns.
- **Why these tools?** Balance of functionality and clarity.
- **How to extend?** See examples in code and this document.
