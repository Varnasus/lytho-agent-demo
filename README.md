# Agent Orchestration Demo

A teaching example demonstrating LLM agent orchestration patterns with Linear project management integration.

**Author**: Zach Varney  
**Purpose**: Educational demonstration of agent architecture and tool calling patterns

---

## What This Is

This repository demonstrates core patterns for building LLM-powered agents that can:
- Call external tools (APIs) reliably
- Handle structured workflows (create Linear tickets)
- Integrate with multiple LLM providers (Anthropic, Groq)
- Maintain conversation context
- Implement basic retry logic

**This is a teaching example**, not a production system. The focus is on clarity of patterns rather than optimization or scale.

---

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

### Key Components

1. **Agent Base** (`src/core/agent_base.py`)
   - Foundation for all agents
   - Handles LLM interaction loop
   - Manages tool execution

2. **Tool Manager** (`src/core/tool_manager.py`)
   - Registers and executes tools
   - Validates tool schemas
   - Handles tool results

3. **Provider Abstraction** (`src/core/providers/`)
   - Unified interface for LLM providers
   - Supports Anthropic (Claude) and Groq
   - Easy to extend for other providers

4. **PM Agent** (`src/agents/pm_agent.py`)
   - Specialized agent for project management tasks
   - Integrates with Linear API
   - Example of domain-specific agent implementation

---

## Quick Start

### Prerequisites

- Python 3.11+
- Linear account with API access
- API keys for Anthropic and/or Groq

### Installation
```bash
# Clone repository
git clone https://github.com/Varnasus/lytho-agent-demo.git
cd lytho-agent-demo

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Windows CMD:
.venv\Scripts\activate.bat
# Linux/Mac:
source .venv/bin/activate

# Install dependencies
pip install -e ".[dev]"

# Copy environment template and configure
cp .env.example .env
# Edit .env with your API keys
```

### Configuration

Edit `.env` with your credentials:
```bash
# Required: At least one LLM provider
ANTHROPIC_API_KEY=sk-ant-...
# OR
GROQ_API_KEY=gsk_...

# Required: Linear integration
LINEAR_API_KEY=lin_api_...
LINEAR_TEAM_KEY=ENG

# Choose provider
LLM_PROVIDER=anthropic  # or "groq"
```

### Running the Demo
```bash
# Using Python module
python -m src.cli.interface

# Or using installed script
agent-demo
```

---

## Project Structure
```
lytho-agent-demo/
├── src/
│   ├── agents/           # Domain-specific agents
│   │   └── pm_agent.py   # Project management agent
│   ├── core/             # Core orchestration patterns
│   │   ├── agent_base.py
│   │   ├── tool_manager.py
│   │   └── providers/    # LLM provider implementations
│   ├── integrations/     # External API integrations
│   │   └── linear_client.py
│   ├── models/           # Data models
│   │   └── conversation.py
│   ├── cli/              # Command-line interface
│   │   └── interface.py
│   └── utils/            # Utilities
│       └── logging.py
├── tests/                # Test suite
│   └── agents/
│       └── test_pm_agent.py
├── .cursorrules/         # Development guidelines
│   ├── core.md
│   └── agents.md
└── docs/
    ├── TODO.md           # Development roadmap
    └── PROJECT_SETUP.md  # Architecture decisions
```

---

## Learning Resources

### Key Patterns Demonstrated

1. **Agent-Tool Separation**
   - Agents orchestrate, tools execute
   - Clean separation of concerns
   - Easy to test and extend

2. **Provider Abstraction**
   - Swap LLM providers without changing agent code
   - Consistent interface across providers
   - Cost optimization flexibility

3. **Structured Tool Calling**
   - Type-safe tool definitions
   - Validation before execution
   - Clear error handling

4. **Conversation Management**
   - Maintain context across interactions
   - Track tool usage
   - Support for multi-turn workflows

### Next Steps for Learning

1. **Extend the PM Agent**
   - Add more Linear operations (update, close tickets)
   - Implement ticket search and retrieval
   - Add support for ticket relationships

2. **Build Additional Agents**
   - Research agent (web search + summarization)
   - Code review agent (GitHub integration)
   - Meeting assistant (calendar + notes)

3. **Advanced Patterns**
   - Multi-agent coordination
   - Agent planning and reflection
   - Long-term memory systems

---

## Development

### Running Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test
pytest tests/agents/test_pm_agent.py -v
```

### Code Quality
```bash
# Format code
ruff format .

# Lint code
ruff check .

# Type check
mypy src/
```

### Using Make Commands (Linux/Mac/WSL)
```bash
make install    # Install dependencies
make test       # Run tests
make lint       # Run linters
make format     # Format code
make clean      # Remove cache files
```

### Using PowerShell Scripts (Windows)
```powershell
.\scripts\install.ps1    # Install dependencies
.\scripts\test.ps1       # Run tests
.\scripts\lint.ps1       # Run linters
.\scripts\format.ps1     # Format code
```

---

## Attribution

Built by Zach Varnell as a teaching example of agent orchestration patterns.

If you find these patterns useful in your work, attribution is appreciated but not required:
```
Agent orchestration patterns adapted from lytho-agent-demo by Zach Varnell
https://github.com/Varnasus/lytho-agent-demo
```

---

## License

MIT License - see [LICENSE](LICENSE) file for details.

---

## FAQ

**Q: Can I use this in production?**  
A: This is a teaching example. For production, you'd want to add: robust error handling, rate limiting, authentication, logging infrastructure, monitoring, etc.

**Q: Why both Anthropic and Groq?**  
A: Demonstrates provider abstraction. Anthropic (Claude) offers higher quality, Groq offers speed and lower cost for development.

**Q: How do I add my own tools?**  
A: See `src/integrations/linear_client.py` as an example. Define functions, register them with the tool manager, and the agent can call them.

**Q: Can I add more agents?**  
A: Yes! Extend `AgentBase` and implement your domain logic. See `pm_agent.py` as a template.

**Q: Where's the database?**  
A: This demo uses in-memory state. For persistence, you'd add SQLite or PostgreSQL integration in `src/models/`.

---

## Support

This is an educational project. For questions or issues:
- Open a GitHub issue
- Review the code comments
- Check TODO.md for known limitations

For professional agent development inquiries, contact the author at z.varney.business@ gmail dot com.
