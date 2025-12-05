"""External API integrations.

This module provides integrations with external services like Linear.
These integrations expose tools that agents can use.
"""

from src.integrations.linear_client import LinearClient

__all__ = ["LinearClient"]
