"""Command-line interface for interacting with the PM Agent.

This module provides a simple CLI using Rich for nice formatting.
Users can chat with the PM Agent, which will help them create Linear
tickets and manage projects.

The CLI demonstrates:
- How to initialize agents with providers
- How to run a conversation loop
- How to handle user input and display responses
"""

from __future__ import annotations

import os
import sys

from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

from src.agents.pm_agent import PMAgent
from src.core.providers import AnthropicProvider, GroqProvider
from src.utils.logging import setup_logging

# Load environment variables
load_dotenv()

# Initialize Rich console for nice output
console = Console()


def main() -> None:
    """Main entry point for the CLI.

    This function:
    1. Sets up logging
    2. Initializes the LLM provider
    3. Creates the PM Agent
    4. Runs the conversation loop
    """
    # Setup logging
    log_level = os.getenv("LOG_LEVEL", "INFO")
    setup_logging(log_level)

    # Welcome message with Droid personality
    console.print(
        Panel(
            "[bold cyan]PM Agent - Droid Assistant[/bold cyan]\n\n"
            "I'm here to help you manage projects and create Linear tickets.\n"
            "Type 'help' for commands, 'exit' or 'quit' to end the conversation.",
            title="Welcome",
            border_style="cyan",
        )
    )
    console.print()

    # Initialize provider
    provider = _get_provider()
    if not provider:
        console.print("[red]Error: No LLM provider configured.[/red]")
        console.print(
            "Please set ANTHROPIC_API_KEY or GROQ_API_KEY in your .env file."
        )
        sys.exit(1)

    # Create PM Agent
    try:
        agent = PMAgent(provider)
    except Exception as e:
        console.print(f"[red]Error initializing agent: {e}[/red]")
        sys.exit(1)

    # Run conversation loop
    _run_conversation_loop(agent)


def _get_provider() -> AnthropicProvider | GroqProvider | None:
    """Get the configured LLM provider.

    Checks environment variables and LLM_PROVIDER setting to determine
    which provider to use.

    Returns:
        Provider instance or None if none configured.
    """
    provider_name = os.getenv("LLM_PROVIDER", "").lower()

    # Try to use specified provider
    if provider_name == "anthropic":
        try:
            return AnthropicProvider()
        except ValueError:
            console.print("[yellow]Warning: Anthropic API key not found.[/yellow]")

    if provider_name == "groq":
        try:
            return GroqProvider()
        except ValueError:
            console.print("[yellow]Warning: Groq API key not found.[/yellow]")

    # Auto-detect: try Anthropic first, then Groq
    try:
        return AnthropicProvider()
    except ValueError:
        pass

    try:
        return GroqProvider()
    except ValueError:
        pass

    return None


def _run_conversation_loop(agent: PMAgent) -> None:
    """Run the main conversation loop.

    This loop:
    1. Prompts for user input
    2. Sends input to agent
    3. Displays agent response
    4. Repeats until user exits

    Args:
        agent: PM Agent instance.
    """
    while True:
        try:
            # Get user input
            user_input = console.input("[bold cyan]You:[/bold cyan] ").strip()

            # Handle commands
            if not user_input:
                continue

            if user_input.lower() in ("exit", "quit", "q"):
                console.print("\n[cyan]Goodbye![/cyan]")
                break

            if user_input.lower() == "help":
                _show_help()
                continue

            if user_input.lower() == "clear":
                agent.reset_conversation()
                console.print("[dim]Conversation cleared.[/dim]\n")
                continue

            # Send to agent and get response
            console.print("[dim]Processing...[/dim]")
            response = agent.execute(user_input)

            # Display response
            console.print()
            console.print(Panel(Markdown(response), title="[bold green]Droid[/bold green]", border_style="green"))
            console.print()

        except KeyboardInterrupt:
            console.print("\n\n[cyan]Goodbye![/cyan]")
            break
        except Exception as e:
            console.print(f"\n[red]Error: {e}[/red]\n")


def _show_help() -> None:
    """Display help message with available commands."""
    help_text = """
**Available Commands:**
- `help` - Show this help message
- `clear` - Clear conversation history
- `exit` or `quit` - End the conversation

**Example Requests:**
- "Create a ticket for testing the auth flow"
- "List all teams"
- "Show me projects for the ENG team"
- "Create a high-priority issue: Fix login bug"
    """
    console.print(Panel(Markdown(help_text), title="Help", border_style="blue"))
    console.print()
