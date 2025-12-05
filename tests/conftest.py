"""Pytest configuration and fixtures.

This module provides shared fixtures for testing. Fixtures are reusable
test components that set up common test scenarios.

Fixtures demonstrate:
- How to mock LLM providers
- How to mock external APIs (Linear)
- How to create test agent instances
- How to set up test data

This is a teaching example showing the fixture pattern in pytest.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock

import pytest

from src.agents.pm_agent import PMAgent
from src.core.providers.base import LLMProvider, ProviderResponse
from src.integrations.linear_client import LinearClient


class MockLLMProvider(LLMProvider):
    """Mock LLM provider for testing.

    This mock provider allows us to control what the LLM "responds"
    without making actual API calls. This makes tests:
    - Fast (no network calls)
    - Reliable (no API rate limits or failures)
    - Predictable (we control the responses)

    In real tests, you'd use this to simulate different LLM behaviors.
    """

    def __init__(self):
        """Initialize mock provider."""
        self.responses: list[ProviderResponse] = []
        self.call_history: list[dict[str, Any]] = []

    def set_response(self, response: ProviderResponse) -> None:
        """Set the next response to return.

        Args:
            response: Response to return on next generate() call.
        """
        self.responses.append(response)

    def generate(
        self, messages: list[dict[str, Any]], tools: list[dict[str, Any]] | None = None
    ) -> ProviderResponse:
        """Generate mock response.

        Records the call and returns the next queued response.

        Args:
            messages: Conversation messages.
            tools: Available tools.

        Returns:
            Next queued response.
        """
        self.call_history.append({"messages": messages, "tools": tools})
        if not self.responses:
            return {"content": "Mock response", "finish_reason": "stop"}
        return self.responses.pop(0)

    def stream_generate(
        self, messages: list[dict[str, Any]], tools: list[dict[str, Any]] | None = None
    ) -> Any:
        """Stream generate (not implemented in mock)."""
        raise NotImplementedError("Mock streaming not implemented")


@pytest.fixture
def mock_provider() -> MockLLMProvider:
    """Fixture: Mock LLM provider.

    Returns a mock provider that can be configured to return
    specific responses. Use set_response() to queue responses.

    Returns:
        Mock LLM provider instance.
    """
    return MockLLMProvider()


@pytest.fixture
def mock_linear_client() -> MagicMock:
    """Fixture: Mock Linear client.

    Returns a mock Linear client that can be configured to return
    specific responses. Use return_value or side_effect to control behavior.

    Returns:
        Mock Linear client instance.
    """
    mock_client = MagicMock(spec=LinearClient)
    return mock_client


@pytest.fixture
def sample_conversation() -> list[dict[str, Any]]:
    """Fixture: Sample conversation data.

    Returns a sample conversation that can be used in tests.

    Returns:
        List of message dictionaries.
    """
    return [
        {"role": "user", "content": "Create a ticket for testing"},
        {"role": "assistant", "content": "I'll create that ticket for you."},
    ]


@pytest.fixture
def pm_agent(mock_provider: MockLLMProvider, mock_linear_client: MagicMock) -> PMAgent:
    """Fixture: PM Agent instance for testing.

    Creates a PM Agent with mocked dependencies. This allows us to
    test agent behavior without real API calls.

    Args:
        mock_provider: Mock LLM provider.
        mock_linear_client: Mock Linear client.

    Returns:
        PM Agent instance with mocked dependencies.
    """
    agent = PMAgent(provider=mock_provider, linear_client=mock_linear_client)
    return agent
