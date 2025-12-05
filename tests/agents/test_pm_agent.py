"""Integration test for PM Agent.

This test demonstrates a comprehensive integration test that shows
the full agent workflow:
1. User sends a message
2. Agent processes it with LLM
3. LLM decides to use a tool (create Linear issue)
4. Agent executes the tool
5. Agent sends tool result back to LLM
6. LLM provides final response

This test shows:
- How the agent loop pattern works
- How tool calling integrates with LLM reasoning
- How to test the full workflow with mocks
- How to verify agent behavior

This is a teaching example showing how to test agents comprehensively.
"""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from src.agents.pm_agent import PMAgent
from src.core.providers.base import ProviderResponse


@pytest.mark.integration
def test_pm_agent_creates_linear_issue(
    mock_provider, mock_linear_client: MagicMock, pm_agent: PMAgent
) -> None:
    """Test: PM Agent creates Linear issue through full workflow.

    This test demonstrates the complete agent workflow:
    1. User asks to create a ticket
    2. LLM responds with tool call request
    3. Agent executes Linear tool
    4. LLM processes tool result and responds

    This is an integration test because it tests the interaction
    between multiple components (agent, LLM, tools).

    Args:
        mock_provider: Mock LLM provider fixture.
        mock_linear_client: Mock Linear client fixture.
        pm_agent: PM Agent fixture.
    """
    # Setup: Configure mock Linear client to return success
    mock_linear_client.create_issue.return_value = {
        "id": "test-issue-id",
        "identifier": "LYTHO-123",
        "title": "Test issue",
        "description": "Test description",
        "url": "https://linear.app/lytho/issue/LYTHO-123",
        "team": "Engineering",
        "success": True,
    }

    # Setup: Configure LLM to request tool call, then respond with success
    # First response: LLM wants to create an issue
    mock_provider.set_response(
        {
            "content": "",
            "tool_calls": [
                {
                    "id": "call-123",
                    "function": {
                        "name": "create_linear_issue",
                        "arguments": {
                            "title": "Test issue",
                            "description": "Test description",
                        },
                    },
                }
            ],
            "finish_reason": "tool_use",
        }
    )

    # Second response: LLM processes tool result and provides final answer
    mock_provider.set_response(
        {
            "content": "Task created successfully. Reference: LYTHO-123. You can track it at https://linear.app/lytho/issue/LYTHO-123",
            "finish_reason": "stop",
        }
    )

    # Execute: User asks to create a ticket
    user_message = "Create a ticket for testing the auth flow"
    response = pm_agent.execute(user_message)

    # Verify: Agent called Linear API correctly
    mock_linear_client.create_issue.assert_called_once_with(
        title="Test issue",
        description="Test description",
        team_key=None,
        assignee_id=None,
        priority=None,
    )

    # Verify: Agent provided appropriate response
    assert "LYTHO-123" in response
    assert "created" in response.lower() or "task" in response.lower()

    # Verify: LLM was called twice (once for tool call, once for final response)
    assert len(mock_provider.call_history) == 2

    # Verify: First LLM call included user message
    first_call_messages = mock_provider.call_history[0]["messages"]
    assert first_call_messages[-1]["role"] == "user"
    assert user_message in first_call_messages[-1]["content"]

    # Verify: Second LLM call included tool results
    second_call_messages = mock_provider.call_history[1]["messages"]
    # Should have tool_results message
    tool_result_messages = [
        msg for msg in second_call_messages if msg.get("role") == "tool_results"
    ]
    assert len(tool_result_messages) > 0


@pytest.mark.integration
def test_pm_agent_handles_linear_error(
    mock_provider, mock_linear_client: MagicMock, pm_agent: PMAgent
) -> None:
    """Test: PM Agent handles Linear API errors gracefully.

    This test verifies that when Linear API fails, the agent:
    1. Catches the error
    2. Returns error information to LLM
    3. LLM can respond appropriately to the user

    This demonstrates error handling in the agent pattern.

    Args:
        mock_provider: Mock LLM provider fixture.
        mock_linear_client: Mock Linear client fixture.
        pm_agent: PM Agent fixture.
    """
    # Setup: Configure Linear client to raise an error
    mock_linear_client.create_issue.side_effect = Exception("Linear API error: Rate limit exceeded")

    # Setup: LLM wants to create issue
    mock_provider.set_response(
        {
            "content": "",
            "tool_calls": [
                {
                    "id": "call-456",
                    "function": {
                        "name": "create_linear_issue",
                        "arguments": {"title": "Test issue"},
                    },
                }
            ],
            "finish_reason": "tool_use",
        }
    )

    # Setup: LLM processes error and responds appropriately
    mock_provider.set_response(
        {
            "content": "I encountered an error creating the issue: Rate limit exceeded. Please try again in a moment.",
            "finish_reason": "stop",
        }
    )

    # Execute: User asks to create ticket
    response = pm_agent.execute("Create a ticket for bug fix")

    # Verify: Agent handled error gracefully
    assert "error" in response.lower() or "unable" in response.lower() or "try again" in response.lower()

    # Verify: Linear was called (even though it failed)
    mock_linear_client.create_issue.assert_called_once()


@pytest.mark.integration
def test_pm_agent_lists_teams(mock_provider, mock_linear_client: MagicMock, pm_agent: PMAgent) -> None:
    """Test: PM Agent lists Linear teams.

    This test verifies the agent can use the list_teams tool
    and present results to the user.

    Args:
        mock_provider: Mock LLM provider fixture.
        mock_linear_client: Mock Linear client fixture.
        pm_agent: PM Agent fixture.
    """
    # Setup: Configure Linear client to return teams
    mock_linear_client.list_teams.return_value = [
        {"id": "team-1", "key": "ENG", "name": "Engineering"},
        {"id": "team-2", "key": "DESIGN", "name": "Design"},
    ]

    # Setup: LLM wants to list teams
    mock_provider.set_response(
        {
            "content": "",
            "tool_calls": [
                {
                    "id": "call-789",
                    "function": {
                        "name": "list_linear_teams",
                        "arguments": {},
                    },
                }
            ],
            "finish_reason": "tool_use",
        }
    )

    # Setup: LLM processes teams and responds
    mock_provider.set_response(
        {
            "content": "Here are the available teams:\n- Engineering (ENG)\n- Design (DESIGN)",
            "finish_reason": "stop",
        }
    )

    # Execute: User asks for teams
    response = pm_agent.execute("What teams are available?")

    # Verify: Agent called Linear API
    mock_linear_client.list_teams.assert_called_once()

    # Verify: Response mentions teams
    assert "team" in response.lower() or "engineering" in response.lower()
