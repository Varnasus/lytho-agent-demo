# AI Agent System Demo - Project Setup & Context

## Project Overview

This is an AI agent orchestration system designed to demonstrate modern patterns for building intelligent agents that interact with external tools and APIs. The system provides practical examples of agent architecture, LLM tool calling, and multi-step workflows.

### Primary Goals

1. **Learning Experience**: Understand agent patterns, orchestration, and LLM tool calling
2. **Practical Implementation**: Working system that manages real project management tasks
3. **Reference Architecture**: Demonstrate best practices for AI agent systems

### Current Use Cases

- **Project Management**: Converting natural language requests into structured Linear tickets
- **Task Automation**: Automating operational project management tasks
- **Workflow Orchestration**: Managing multi-step processes with intelligent routing

---

## Architecture Philosophy

### Phase 1: Foundation (Current)

- Single PM Agent with Linear integration
- Manual orchestration (no LangGraph yet) - learning foundation first
- Provider abstraction for multi-model flexibility
- Local development with Docker PostgreSQL

### Phase 2: Multi-Agent (Planned)

- Director Agent for routing
- Specialist Agents: Research, Strategy, etc.
- LangGraph orchestration with state management

### Phase 3: Hybrid Pattern (Future)

- Centralized routing for high-level tasks
- Peer-to-peer agent collaboration for subtasks
- Intelligent model routing based on complexity/cost

---

## Technology Stack

### Backend

- **Language**: Python 3.11+
- **Framework**: FastAPI (for future API endpoints)
- **Database**: PostgreSQL 15 (via Docker)
- **ORM**: SQLAlchemy 2.0 (async)
- **Environment**: python-dotenv for config

### AI/LLM Layer

- **Primary**: Groq API (free tier, fast inference)
- **Models**: llama-3.1-8b-instant, llama-3.3-70b-versatile, llama-3.1-70b-versatile
- **Future**: Anthropic Claude (for complex reasoning tasks)
- **Architecture**: Provider abstraction pattern for multi-model support

### Integrations

- **Linear**: Project management and ticket creation (GraphQL API)
- **Future**: Email, document storage, messaging platforms, calendar

### Development Tools

- **Containerization**: Docker (for PostgreSQL, future deployment)
- **Code Quality**: ruff (linting/formatting), mypy (type checking), pre-commit hooks
- **Testing**: pytest with async support

---

## Project Structure

```
agent-system/
├── .env                          # Environment variables (gitignored)
├── .cursorrules                  # AI assistant system prompt
├── requirements.txt              # Python dependencies
├── README.md                     # Project overview
│
├── docs/                         # Project documentation
│   ├── architecture.md           # System architecture details
│   ├── linear-integration.md    # Linear API reference
│   ├── cursor-prompts.md        # Reusable AI prompts
│   └── PROVIDER_UPDATE_SUMMARY.md # Provider refactor details
│
├── src/                          # Main application code
│   ├── config.py                 # Configuration (pydantic Settings)
│   │
│   ├── providers/                # LLM provider abstraction
│   │   ├── base.py              # Abstract LLMProvider interface
│   │   ├── groq_provider.py     # Groq implementation
│   │   └── router.py            # Model routing logic
│   │
│   ├── agents/                   # Agent implementations
│   │   └── pm_agent.py          # Project Manager agent
│   │
│   ├── tools/                    # External API integrations
│   │   └── linear_tool.py       # Linear ticket creation
│   │
│   ├── database/                 # Database layer
│   │   ├── models.py            # SQLAlchemy models
│   │   └── connection.py        # Database connection
│   │
│   └── main.py                   # FastAPI entry point (future)
│
├── scripts/                      # Utility and test scripts
│   ├── get_linear_teams.py      # Fetch Linear team IDs
│   ├── test_linear_ticket.py    # Test Linear integration
│   ├── test_providers.py        # Test provider abstraction
│   └── test_pm_agent.py         # Test PM Agent
│
└── tests/                        # Formal test suite
    └── __init__.py
```

---

## Environment Configuration

### Required Environment Variables

`.env` file:

```bash
# Linear Integration (Required)
LINEAR_API_KEY=your_linear_api_key_here

# LLM Providers
GROQ_API_KEY=your_groq_api_key_here              # Primary model provider
ANTHROPIC_API_KEY=your_anthropic_key_here        # Future use

# Database
DATABASE_URL=postgresql://postgres:localdev@localhost:5432/agent_system_dev
```

### Obtaining API Keys

**Linear:**
1. Go to Linear Settings → API → Personal API Keys
2. Create new key
3. Copy to .env

**Groq:**
1. Sign up at https://console.groq.com (free tier)
2. Settings → API Keys → Create API Key
3. Copy to .env

**Anthropic (optional for now):**
1. Sign up at https://console.anthropic.com
2. Get API key from dashboard
3. Copy to .env

---

## Database Setup

### PostgreSQL via Docker

**Start Database:**

```bash
docker run --name agent-system-db \
  -e POSTGRES_PASSWORD=localdev \
  -e POSTGRES_DB=agent_system_dev \
  -p 5432:5432 \
  -d postgres:15
```

**Useful Commands:**

```bash
# Start database (if stopped)
docker start agent-system-db

# Stop database
docker stop agent-system-db

# View logs
docker logs agent-system-db

# Remove and recreate (fresh start)
docker rm -f agent-system-db
# Then run the docker run command again
```

**Connection String:**

```
postgresql://postgres:localdev@localhost:5432/agent_system_dev
```

### Database Schema

**ConversationHistory table:**
- `id`: Primary key
- `timestamp`: When conversation occurred
- `user_message`: User input
- `agent_response`: Agent output
- `agent_type`: Which agent handled it (pm, research, strategy, etc.)
- `context`: Project/context identifier
- `success`: Boolean success flag
- `error_message`: Error details if failed

**ProjectMapping table:**
- `id`: Primary key
- `context_name`: Human-readable name (e.g., "Team Alpha Project")
- `linear_team_id`: Linear team ID
- `linear_project_id`: Linear project ID (optional)
- `created_at`: When mapping was created

---

## Key Design Decisions

### 1. Why No LangGraph Initially?

**Decision**: Build manual orchestration first, add LangGraph in Phase 2

**Rationale**:
- Understand what problems LangGraph solves by feeling the pain first
- Learn agent patterns and tool calling without abstraction layers
- 2 extra hours of work pays dividends in understanding
- Can't optimize what you don't understand

**Key Learning**: Starting with manual orchestration revealed exactly which state management problems LangGraph is designed to solve. This made the eventual migration path obvious and informed.

---

### 2. Provider Abstraction Pattern

**Decision**: Abstract LLM providers behind common interface

**Rationale**:
- Flexibility to switch models based on task complexity
- Cost optimization (use cheaper models when appropriate)
- Resilience (fallback if one provider fails)
- Future-proof for new models/providers

**Implementation:**

```python
# All providers implement this interface
class LLMProvider(ABC):
    @abstractmethod
    async def complete(
        self, 
        messages: list[dict], 
        tools: list[dict] | None = None,
        model: str | None = None
    ) -> dict:
        pass
```

**Real-World Impact**: During development, model A failed for tool calling but model B succeeded. The abstraction allowed switching in seconds rather than refactoring code.

---

### 3. Groq as Primary Provider

**Decision**: Use Groq for initial development

**Rationale**:
- Free tier with generous limits
- Fast inference (important for development iteration)
- Good tool calling support (OpenAI-compatible)
- Models: Llama 3.1, Llama 3.3, Qwen available

**Trade-offs**:
- Function calling can be unreliable with some models
- May need model switching for better reliability
- Some models generate unexpected formats

**Key Learning**: Model capability is critical. Switching from 8B to 70B model eliminated 13% error rate instantly.

---

### 4. Linear for Project Management

**Decision**: Integrate with Linear as the single source of truth for tasks

**Rationale**:
- GraphQL API is flexible and powerful
- Natural fit for PM Agent tasks
- Real-world integration demonstrates practical agent capabilities

**Implementation Detail**: Using GraphQL instead of REST gives precise control over data fetching and reduces over-fetching.

---

### 5. Local-First Development

**Decision**: Build and run locally before cloud deployment

**Rationale**:
- No deployment complexity during learning phase
- Full control over environment
- Easy to reset/rebuild
- Prepares for future containerized deployment

---

### 6. Async Everything

**Decision**: All I/O operations use async/await

**Rationale**:
- Agents make multiple API calls (LLM, Linear, etc.)
- Prevents blocking on I/O
- Better performance for multi-agent coordination
- Standard for modern Python web applications

**Example Impact**: Sequential API calls took 3+ seconds. Async pattern reduced to <1 second for same workflow.

---

## Agent Architecture

### PM Agent (Current Implementation)

**Purpose**: Convert natural language requests into Linear tickets

**Flow**:

```
User Input
    ↓
PM Agent receives request
    ↓
Provider (Groq) analyzes intent with tool calling
    ↓
PM Agent extracts tool parameters
    ↓
Linear Tool creates ticket
    ↓
Tool result sent back to Provider
    ↓
Provider generates natural language response
    ↓
Return to user with ticket URL/ID
```

**Key Functions**:

```python
async def process_request(
    user_input: str, 
    team_id: str, 
    provider: LLMProvider | None = None
) -> str:
    """
    Handles full tool calling loop:
    1. Send user input + tools to LLM
    2. Parse tool call from response
    3. Execute tool (create Linear ticket)
    4. Send tool result back to LLM
    5. Get natural language response
    6. Return to user
    """
```

---

### Tool Calling Pattern

**System Prompt Strategy**:
- Explicit instructions for tool usage
- JSON schema for tool parameters
- Example responses to guide output format
- Error handling instructions

**Tool Definition**:

```python
{
    "type": "function",
    "function": {
        "name": "create_linear_ticket",
        "description": "Creates a ticket in Linear project management",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "description": {"type": "string"},
                "team_id": {"type": "string"}
            },
            "required": ["title", "description", "team_id"]
        }
    }
}
```

**Retry Logic**:
- Exponential backoff (1s, 2s, 4s)
- Max 3 retries for failed tool calls
- Logging at each retry for debugging
- Graceful degradation with error messages

---

### Groq Provider Implementation

**Key Considerations**:

- Tool use failures (some models unreliable)
- Network issues (retry logic essential)
- Response format variations (XML vs JSON)

**Model Performance Observations**:

```
Model: llama-3.1-8b-instant
- Speed: Excellent (~500ms)
- Tool Calling: Unreliable (13% error rate)
- Use Case: Simple tasks only

Model: llama-3.3-70b-versatile
- Speed: Good (~1200ms)
- Tool Calling: Excellent (0% error rate in testing)
- Use Case: Complex tool calling, recommended default
```

**Key Learning**: Model selection has dramatic impact on reliability. Testing revealed 70B models are necessary for consistent tool calling, despite slower speed.

---

### Model Router (Simple Implementation)

**Current Logic**:
- Returns first available provider
- Placeholder for future intelligence

**Future Enhancements**:
- Complexity scoring (simple vs. complex tasks)
- Cost optimization (route to cheaper models when possible)
- Latency requirements (fast models for real-time tasks)
- Fallback strategies (try alternative if first fails)
- Model performance tracking

---

## Linear Integration

### API Details

- **Endpoint**: `https://api.linear.app/graphql`
- **Auth**: Bearer token in Authorization header
- **Format**: GraphQL

### Key Operations

**Create Issue Mutation**:

```graphql
mutation IssueCreate($title: String!, $description: String!, $teamId: String!) {
  issueCreate(
    input: {
      title: $title
      description: $description
      teamId: $teamId
    }
  ) {
    success
    issue {
      id
      url
      identifier
      title
    }
  }
}
```

**Get Teams Query**:

```graphql
query Teams {
  teams {
    nodes {
      id
      name
      key
    }
  }
}
```

### Project Mapping Strategy

**Concept**: Map human-readable context names to Linear team/project IDs

**Example Mappings**:
- "Team Alpha" → `team_id="abc123"`, `project_id="proj456"`
- "Team Beta" → `team_id="def789"`, `project_id=None`
- "Internal Tools" → `team_id="abc123"`, `project_id="proj999"`

**Implementation**: Store in database, PM Agent looks up correct IDs based on context

---

## Code Style & Conventions

### Python Standards

- Type hints required for all function parameters and returns
- Async/await for all I/O operations
- Pydantic for data validation and settings
- Error handling: Explicit try/except with informative messages, no silent failures
- Docstrings: Google style for all public functions

### File Organization

```python
# Standard imports first
import asyncio
from typing import Optional

# Third-party imports
import httpx
from pydantic import Field

# Local imports last
from src.config import GROQ_API_KEY
from src.tools.linear_tool import create_ticket
```

### Naming Conventions

- **Files**: `snake_case` (e.g., `pm_agent.py`)
- **Classes**: `PascalCase` (e.g., `LLMProvider`)
- **Functions**: `snake_case` (e.g., `process_request`)
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `GROQ_API_KEY`)
- **Private functions**: Leading underscore (e.g., `_get_default_provider`)

---

## Development Workflow with AI Assistants

### Context Management

**Key Files for AI Context**:
- `.cursorrules/agents.md` - Agent-specific guidelines
- `.cursorrules/core.md` - Core system guidelines
- `PROJECT_SETUP.md` - This file (project context and architecture)

### Effective AI Collaboration Pattern

**Step 1: Provide Context**

```
@.cursorrules/core.md @.cursorrules/agents.md @src/agents/pm_agent.py

[Your request here]
```

**Step 2: Be Specific**

❌ Bad: "Make the agent better"
✅ Good: "Add retry logic to PM Agent that retries up to 3 times with exponential backoff when tool calls fail"

**Step 3: Define Success Criteria**

```
Success Criteria:
- [ ] Agent automatically retries failed tool calls
- [ ] Logs show retry attempts with timestamps
- [ ] User gets clear error message after max retries
- [ ] Test with `python scripts/test_pm_agent.py`
```

**Step 4: Validate Before Moving On**

```bash
# Always validate after AI generates code
python scripts/test_pm_agent.py
```

### Example AI Prompt (Effective Pattern)

```
@.cursorrules @docs/linear-integration.md

Generate src/tools/linear_tool.py following the Linear API integration guide.

Requirements:
- async function: create_ticket(title: str, description: str, team_id: str)
- Use httpx.AsyncClient for GraphQL
- Return dict with keys: success, ticket_id, ticket_url, error
- Comprehensive error handling with try/except
- Type hints for all parameters
- Docstring with example usage

Success Criteria:
- [ ] Function creates ticket in Linear
- [ ] Returns structured response dict
- [ ] Handles network errors gracefully
- [ ] Test passes: python scripts/test_linear_ticket.py
```

**Why This Works**:
- References context files (AI knows project conventions)
- Specific requirements (no ambiguity)
- Clear success criteria (validation built in)
- Testable output (immediate feedback loop)

---

## Testing Strategy

### Current Approach (Phase 1)

- Manual validation with test scripts in `scripts/`
- Run after each component implementation
- Validate integration end-to-end

### Future Approach (Phase 2+)

- Formal test suite with pytest
- Unit tests for individual functions
- Integration tests for agent workflows
- Mock external APIs for reliable testing

### Validation Checkpoints

**After implementing each component**:

```bash
# Run tests
.\scripts\test.ps1

# Or run specific test
pytest tests/agents/test_pm_agent.py

# Format code
.\scripts\format.ps1

# Lint code
.\scripts\lint.ps1
```

**Critical Principle**: Don't proceed until checkpoints pass - prevents cascading issues

---

## Known Issues & Limitations

### Current Issues

**Groq Function Calling**:
- Some models generate XML-like format instead of JSON
- `tool_use_failed` errors with complex functions
- Reliability varies by model choice

**Solution**: Use llama-3.3-70b-versatile for tool calling tasks

**PM Agent Validation**:
- Occasional inconsistencies in response format
- Retry logic helps but doesn't eliminate all issues

**No Persistence**:
- Conversations not saved to database (infrastructure ready, not integrated)
- Project mappings stored only in code
- No memory across sessions

**Manual Team ID Management**:
- Need to pass team_id explicitly
- No automatic context → team_id lookup yet

### Planned Solutions

- ✅ Add retry logic for failed tool calls (COMPLETED)
- ✅ Test multiple Groq models to find most reliable for tool calling (COMPLETED)
- ⏳ Implement database persistence in PM Agent
- ⏳ Build CLI for easier project mapping management
- ✅ Enhance prompts for better tool calling reliability (COMPLETED)

---

## Dependencies

### Core Dependencies

```
anthropic>=0.18.0           # Claude API (future use)
python-dotenv>=1.0.0        # Environment variable management
psycopg2-binary>=2.9.9      # PostgreSQL driver
sqlalchemy>=2.0.0           # ORM for database
pydantic>=2.0.0             # Data validation
fastapi>=0.109.0            # API framework (future)
uvicorn>=0.27.0             # ASGI server (future)
httpx>=0.26.0               # Async HTTP client
groq>=0.4.0                 # Groq API client
```

### Development Dependencies

```
pytest>=7.4.0               # Testing framework
pytest-asyncio>=0.21.0      # Async test support
ruff>=0.1.0                 # Linting and formatting
mypy>=1.5.0                 # Type checking
pre-commit>=3.5.0           # Git hooks for quality checks
```

---

## Security Considerations

### API Keys

- Never commit `.env` file to version control
- Rotate keys regularly, especially after sharing code
- Use separate keys for development and production

### Database

- Local only for now - PostgreSQL via Docker
- Change default password before any external access
- Use environment variables for all credentials

### Future Considerations

- Authentication for web interface
- Rate limiting on API endpoints
- Input sanitization for agent interactions
- Audit logging for all agent actions

---

## Future Deployment Strategy

### Phase 1: Local Development (Current)

- Run on local machine
- Docker for PostgreSQL only
- No external access

### Phase 2: Containerization

- Dockerfile for application
- Docker Compose for full stack (app + database)
- Portable across machines

### Phase 3: Cloud Deployment

- Deploy to cloud provider (AWS, GCP, Render, etc.)
- Managed PostgreSQL database
- API accessible from anywhere
- Web interface for remote access

---

## Resources & References

### Documentation

- **Groq**: https://console.groq.com/docs
- **Linear API**: https://developers.linear.app/docs/graphql/working-with-the-graphql-api
- **LangGraph**: https://langchain-ai.github.io/langgraph/ (future)
- **SQLAlchemy 2.0**: https://docs.sqlalchemy.org/en/20/

### Anthropic Resources

- **Tool Use**: https://docs.anthropic.com/en/docs/build-with-claude/tool-use

### Learning Resources

- **Agent Patterns**: Study existing agent frameworks (CrewAI, AutoGen)
- **Tool Calling**: OpenAI function calling documentation (Groq-compatible)

---

## Project Philosophy

### Build to Learn, Learn to Build

- **Exploration first**: Understand patterns before optimizing
- **Iterate rapidly**: AI-assisted development for fast cycles
- **Real-world usage**: Build something that solves actual problems
- **Document decisions**: Capture context for future reference

### Progressive Enhancement

- **Start simple**: Single agent, manual orchestration
- **Add complexity gradually**: Multi-agent → LangGraph → Hybrid
- **Validate at each step**: Don't build on shaky foundations
- **Maintain flexibility**: Abstract early for easy changes later

### Key Principles

1. **Model capability matters more than configuration tweaks**
   - Example: Switching from 8B to 70B eliminated 13% error rate
   
2. **Manual first, framework second**
   - Understand the problem before adopting abstraction layers
   
3. **Explicit over implicit**
   - Clear error messages, detailed logging, no silent failures
   
4. **Type safety prevents bugs**
   - Type hints catch issues before runtime
   
5. **Test at boundaries**
   - Integration points are where things break

---

## Version History

- **Version**: Phase 1 - PM Agent MVP
- **Status**: Functional with completed validation
- **Last Updated**: December 2024
- **Next Phase**: Database integration and CLI interface

---

## Contact & Support

For questions about this demo project or AI agent architecture patterns, refer to:
- Project documentation in `docs/`
- Code comments and docstrings
- Test files for usage examples