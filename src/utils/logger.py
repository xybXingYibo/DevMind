"""Structured logging for agent execution — tracks token usage, timing, and agent actions."""

import time
from dataclasses import dataclass, field
from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

console = Console()


@dataclass
class TokenUsage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


@dataclass
class AgentLog:
    agent_name: str
    task: str
    start_time: float = field(default_factory=time.time)
    end_time: float = 0.0
    steps: list[dict[str, Any]] = field(default_factory=list)
    token_usage: TokenUsage = field(default_factory=TokenUsage)

    @property
    def elapsed(self) -> float:
        return self.end_time - self.start_time


class AgentLogger:
    """Logs agent execution with rich terminal output."""

    def __init__(self) -> None:
        self.session_logs: list[AgentLog] = []
        self._current: AgentLog | None = None
        self._session_tokens = TokenUsage()

    def start_agent(self, name: str, task: str) -> None:
        self._current = AgentLog(agent_name=name, task=task)
        header = Text(f" {name} ", style="bold white on blue")
        console.rule(header)
        console.print(f"[bold yellow]Task:[/bold yellow] {task}")
        console.print()

    def log_thought(self, thought: str) -> None:
        console.print(Panel(thought, title="[bold cyan]Thought[/bold cyan]", border_style="cyan"))

    def log_action(self, tool_name: str, tool_input: dict[str, Any]) -> None:
        console.print(f"[bold green]Action:[/bold green] {tool_name}")
        if self._current:
            self._current.steps.append({"type": "action", "tool": tool_name, "input": tool_input})

    def log_observation(self, observation: str) -> None:
        lines = observation.strip().split("\n")
        if len(lines) > 20:
            observation = "\n".join(lines[:20]) + f"\n... [{len(lines) - 20} more lines]"
        console.print(Panel(observation, title="[bold magenta]Observation[/bold magenta]", border_style="magenta"))

    def log_tokens(self, prompt: int, completion: int) -> None:
        total = prompt + completion
        if self._current:
            self._current.token_usage.prompt_tokens += prompt
            self._current.token_usage.completion_tokens += completion
            self._current.token_usage.total_tokens += total
        self._session_tokens.prompt_tokens += prompt
        self._session_tokens.completion_tokens += completion
        self._session_tokens.total_tokens += total
        console.print(f"[dim]Tokens: {prompt}p + {completion}c = {total}t[/dim]")

    def end_agent(self, result: str) -> None:
        if self._current:
            self._current.end_time = time.time()
            self.session_logs.append(self._current)
            console.print()
            console.print(Panel(result, title="[bold green]Result[/bold green]", border_style="green"))
            console.print(
                f"[dim]Completed in {self._current.elapsed:.1f}s | "
                f"Tokens: {self._current.token_usage.total_tokens:,}[/dim]"
            )
            self._current = None

    def print_session_summary(self) -> None:
        table = Table(title="Session Summary")
        table.add_column("Agent", style="cyan")
        table.add_column("Steps", justify="right")
        table.add_column("Tokens", justify="right")
        table.add_column("Time", justify="right")

        for log in self.session_logs:
            table.add_row(
                log.agent_name,
                str(len(log.steps)),
                f"{log.token_usage.total_tokens:,}",
                f"{log.elapsed:.1f}s",
            )

        total_tokens = sum(l.token_usage.total_tokens for l in self.session_logs)
        total_time = sum(l.elapsed for l in self.session_logs)
        table.add_section()
        table.add_row("[bold]TOTAL[/bold]", "", f"[bold]{total_tokens:,}[/bold]", f"[bold]{total_time:.1f}s[/bold]")

        console.print()
        console.print(table)
        console.print(f"\n[bold green]Total Token Consumption: {total_tokens:,}[/bold green]")


logger = AgentLogger()
