"""Linear API client for project management integration.

This module provides a client for interacting with Linear's API.
Linear is a project management tool, and this client allows agents
to create issues, list teams, and manage projects.

This is a simplified implementation focused on the core operations
needed for the PM agent demonstration.
"""

from __future__ import annotations

import os
from typing import Any

import httpx


class LinearClient:
    """Client for interacting with Linear API.

    This client handles authentication and provides methods for
    common Linear operations like creating issues and listing teams.

    Attributes:
        api_key: Linear API key for authentication.
        team_key: Default team key for operations.
        base_url: Linear API base URL.
    """

    def __init__(self, api_key: str | None = None, team_key: str | None = None):
        """Initialize Linear client.

        Args:
            api_key: Linear API key. If None, reads from LINEAR_API_KEY env var.
            team_key: Default team key. If None, reads from LINEAR_TEAM_KEY env var.
        """
        self.api_key = api_key or os.getenv("LINEAR_API_KEY")
        if not self.api_key:
            raise ValueError("Linear API key required. Set LINEAR_API_KEY env var.")
        self.team_key = team_key or os.getenv("LINEAR_TEAM_KEY", "")
        self.base_url = "https://api.linear.app/graphql"
        self._client = httpx.Client(
            headers={
                "Authorization": self.api_key,
                "Content-Type": "application/json",
            },
            timeout=30.0,
        )

    def create_issue(
        self,
        title: str,
        description: str | None = None,
        team_key: str | None = None,
        assignee_id: str | None = None,
        priority: int | None = None,
    ) -> dict[str, Any]:
        """Create a new Linear issue.

        Args:
            title: Issue title (required).
            description: Optional issue description.
            team_key: Team key for the issue. Uses default if not provided.
            assignee_id: Optional assignee user ID.
            priority: Optional priority (0-4, where 0 is urgent).

        Returns:
            Dictionary with issue data including id, identifier, and url.

        Raises:
            RuntimeError: If API call fails.
        """
        team = team_key or self.team_key
        if not team:
            raise ValueError("Team key required. Provide team_key or set LINEAR_TEAM_KEY.")

        # GraphQL mutation for creating an issue
        mutation = """
        mutation CreateIssue($input: IssueCreateInput!) {
            issueCreate(input: $input) {
                success
                issue {
                    id
                    identifier
                    title
                    description
                    url
                    team {
                        key
                        name
                    }
                    assignee {
                        id
                        name
                    }
                    priority
                }
            }
        }
        """

        # Build input variables
        variables: dict[str, Any] = {
            "input": {
                "title": title,
                "teamId": self._get_team_id(team),
            }
        }

        if description:
            variables["input"]["description"] = description
        if assignee_id:
            variables["input"]["assigneeId"] = assignee_id
        if priority is not None:
            variables["input"]["priority"] = priority

        try:
            response = self._client.post(
                self.base_url,
                json={"query": mutation, "variables": variables},
            )
            response.raise_for_status()

            data = response.json()
            if "errors" in data:
                error_msg = "; ".join(err.get("message", "Unknown error") for err in data["errors"])
                raise RuntimeError(f"Linear API error: {error_msg}")

            issue_data = data.get("data", {}).get("issueCreate", {})
            if not issue_data.get("success"):
                raise RuntimeError("Failed to create Linear issue")

            issue = issue_data.get("issue", {})
            return {
                "id": issue.get("id"),
                "identifier": issue.get("identifier"),
                "title": issue.get("title"),
                "description": issue.get("description"),
                "url": issue.get("url"),
                "team": issue.get("team", {}).get("name"),
                "success": True,
            }

        except httpx.HTTPError as e:
            raise RuntimeError(f"Linear API request failed: {e}") from e

    def list_teams(self) -> list[dict[str, Any]]:
        """List all teams in the Linear workspace.

        Returns:
            List of team dictionaries with id, key, and name.

        Raises:
            RuntimeError: If API call fails.
        """
        query = """
        query {
            teams {
                nodes {
                    id
                    key
                    name
                }
            }
        }
        """

        try:
            response = self._client.post(
                self.base_url,
                json={"query": query},
            )
            response.raise_for_status()

            data = response.json()
            if "errors" in data:
                error_msg = "; ".join(err.get("message", "Unknown error") for err in data["errors"])
                raise RuntimeError(f"Linear API error: {error_msg}")

            teams_data = data.get("data", {}).get("teams", {}).get("nodes", [])
            return [
                {
                    "id": team.get("id"),
                    "key": team.get("key"),
                    "name": team.get("name"),
                }
                for team in teams_data
            ]

        except httpx.HTTPError as e:
            raise RuntimeError(f"Linear API request failed: {e}") from e

    def list_projects(self, team_key: str | None = None) -> list[dict[str, Any]]:
        """List projects for a team.

        Args:
            team_key: Team key. Uses default if not provided.

        Returns:
            List of project dictionaries with id, name, and description.

        Raises:
            RuntimeError: If API call fails.
        """
        team = team_key or self.team_key
        if not team:
            raise ValueError("Team key required. Provide team_key or set LINEAR_TEAM_KEY.")

        query = """
        query($teamId: String!) {
            team(id: $teamId) {
                projects {
                    nodes {
                        id
                        name
                        description
                    }
                }
            }
        }
        """

        team_id = self._get_team_id(team)

        try:
            response = self._client.post(
                self.base_url,
                json={"query": query, "variables": {"teamId": team_id}},
            )
            response.raise_for_status()

            data = response.json()
            if "errors" in data:
                error_msg = "; ".join(err.get("message", "Unknown error") for err in data["errors"])
                raise RuntimeError(f"Linear API error: {error_msg}")

            projects_data = (
                data.get("data", {}).get("team", {}).get("projects", {}).get("nodes", [])
            )
            return [
                {
                    "id": project.get("id"),
                    "name": project.get("name"),
                    "description": project.get("description"),
                }
                for project in projects_data
            ]

        except httpx.HTTPError as e:
            raise RuntimeError(f"Linear API request failed: {e}") from e

    def _get_team_id(self, team_key: str) -> str:
        """Get team ID from team key.

        Args:
            team_key: Team key (e.g., "ENG").

        Returns:
            Team ID (UUID).

        Raises:
            ValueError: If team not found.
        """
        teams = self.list_teams()
        for team in teams:
            if team.get("key") == team_key:
                return team["id"]
        raise ValueError(f"Team '{team_key}' not found")

    def close(self) -> None:
        """Close the HTTP client connection."""
        self._client.close()
