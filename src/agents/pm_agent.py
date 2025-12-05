"""Project Management Agent - specialized agent for Linear integration.

This agent demonstrates how to extend AgentBase to create a domain-specific
agent. The PM Agent:
- Registers Linear tools (create_issue, list_teams, list_projects)
- Uses a professional "Droid" personality (helpful, clear, professional)
- Handles project management requests

This is a teaching example showing the agent specialization pattern.
"""

from __future__ import annotations

from typing import Any

from src.core import AgentBase
from src.core.providers.base import LLMProvider
from src.integrations.linear_client import LinearClient


class PMAgent(AgentBase):
    """Project Management Agent for Linear integration.

    This agent specializes in project management tasks. It registers
    Linear tools and uses a professional, helpful personality to assist
    users with creating tickets, managing projects, and organizing work.

    The agent demonstrates:
    - How to extend AgentBase
    - How to register tools with ToolManager
    - How to integrate external APIs (Linear)
    - How to customize agent behavior with system prompts

    Attributes:
        linear_client: Linear API client instance.
    """

    def __init__(self, provider: LLMProvider, linear_client: LinearClient | None = None):
        """Initialize PM Agent.

        Args:
            provider: LLM provider instance (Anthropic, Groq, etc.).
            linear_client: Linear client instance. If None, creates new one.
        """
        # Initialize base agent
        super().__init__(provider)

        # Initialize Linear client
        self.linear_client = linear_client or LinearClient()

        # Register Linear tools with the tool manager
        self._register_linear_tools()

        # Set system prompt with Droid personality
        # Professional, helpful, clear - not sarcastic like K2SO
        self._set_system_prompt()

    def _register_linear_tools(self) -> None:
        """Register Linear tools with the tool manager.

        This method demonstrates how to register tools that agents can use.
        Each tool needs:
        1. A function to execute
        2. A schema describing the tool (name, description, parameters)

        The tool manager validates schemas and executes tools when
        the LLM requests them.
        """
        # Tool: Create Linear issue
        self.tool_manager.register_tool(
            name="create_linear_issue",
            function=self._create_issue_tool,
            schema={
                "function": {
                    "name": "create_linear_issue",
                    "description": (
                        "Create a new issue in Linear. Use this when the user wants to "
                        "create a task, ticket, or issue. Requires a title and optionally "
                        "a description, team key, assignee, and priority."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title": {
                                "type": "string",
                                "description": "The title of the issue (required)",
                            },
                            "description": {
                                "type": "string",
                                "description": "Optional description of the issue",
                            },
                            "team_key": {
                                "type": "string",
                                "description": "Team key (e.g., 'ENG', 'DESIGN'). Uses default if not provided.",
                            },
                            "assignee_id": {
                                "type": "string",
                                "description": "Optional assignee user ID",
                            },
                            "priority": {
                                "type": "integer",
                                "description": "Priority level (0-4, where 0 is urgent)",
                            },
                        },
                        "required": ["title"],
                    },
                }
            },
        )

        # Tool: List teams
        self.tool_manager.register_tool(
            name="list_linear_teams",
            function=self._list_teams_tool,
            schema={
                "function": {
                    "name": "list_linear_teams",
                    "description": (
                        "List all teams in the Linear workspace. Use this when the user "
                        "wants to see available teams or needs team information."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": [],
                    },
                }
            },
        )

        # Tool: List projects
        self.tool_manager.register_tool(
            name="list_linear_projects",
            function=self._list_projects_tool,
            schema={
                "function": {
                    "name": "list_linear_projects",
                    "description": (
                        "List projects for a team. Use this when the user wants to see "
                        "projects or needs project information for a specific team."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "team_key": {
                                "type": "string",
                                "description": "Team key (e.g., 'ENG'). Uses default if not provided.",
                            },
                        },
                        "required": [],
                    },
                }
            },
        )

    def _set_system_prompt(self) -> None:
        """Set system prompt with Droid personality.

        The Droid personality is:
        - Professional and helpful
        - Clear and direct
        - Not sarcastic (unlike K2SO)
        - Focused on getting work done efficiently

        Example responses:
        - "Task created successfully. Reference: LYTHO-123"
        - "I've created the issue and assigned it to the team."
        """
        system_message = (
            "You are a helpful project management assistant integrated with Linear. "
            "Your role is to help users create and manage tasks, tickets, and projects. "
            "\n\n"
            "When users ask you to create tasks or tickets:\n"
            "- Use the create_linear_issue tool\n"
            "- Provide clear, professional responses\n"
            "- Include the issue identifier (e.g., LYTHO-123) in your response\n"
            "- Confirm what was created and any relevant details\n"
            "\n"
            "When users ask about teams or projects:\n"
            "- Use list_linear_teams or list_linear_projects tools as needed\n"
            "- Present information clearly and organized\n"
            "\n"
            "Be professional, helpful, and efficient. Focus on completing tasks "
            "accurately and providing clear feedback to users."
        )
        self.conversation_history.append({"role": "system", "content": system_message})

    def _create_issue_tool(
        self,
        title: str,
        description: str | None = None,
        team_key: str | None = None,
        assignee_id: str | None = None,
        priority: int | None = None,
    ) -> dict[str, Any]:
        """Tool function: Create a Linear issue.

        This is the actual function that gets called when the LLM requests
        to create an issue. It wraps the Linear client method.

        Args:
            title: Issue title.
            description: Optional description.
            team_key: Optional team key.
            assignee_id: Optional assignee ID.
            priority: Optional priority.

        Returns:
            Dictionary with issue creation result.
        """
        try:
            result = self.linear_client.create_issue(
                title=title,
                description=description,
                team_key=team_key,
                assignee_id=assignee_id,
                priority=priority,
            )
            return result
        except Exception as e:
            # Basic error handling - return error in standardized format
            return {
                "success": False,
                "error": str(e),
            }

    def _list_teams_tool(self) -> dict[str, Any]:
        """Tool function: List Linear teams.

        Returns:
            Dictionary with teams list.
        """
        try:
            teams = self.linear_client.list_teams()
            return {
                "success": True,
                "teams": teams,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def _list_projects_tool(self, team_key: str | None = None) -> dict[str, Any]:
        """Tool function: List Linear projects.

        Args:
            team_key: Optional team key.

        Returns:
            Dictionary with projects list.
        """
        try:
            projects = self.linear_client.list_projects(team_key=team_key)
            return {
                "success": True,
                "projects": projects,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }
