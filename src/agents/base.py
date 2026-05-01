"""Base Agent with ReAct (Reasoning + Acting) loop.

Each agent follows: Think → Act → Observe → Think → ... until task is complete.
This demonstrates long-chain reasoning critical for the MiMo application.
"""

import json
from abc import ABC, abstractmethod
from typing import Any

from src.core.llm import get_llm
from src.core.memory import ConversationMemory
from src.core.tool_registry import ToolRegistry
from src.utils.config import get_config
from src.utils.logger import AgentLogger


class BaseAgent(ABC):
    """Base agent with ReAct loop, tool calling, and token tracking."""

    name: str = "base"
    description: str = "Base agent"

    def __init__(self, tools: ToolRegistry | None = None) -> None:
        self.tools = tools or ToolRegistry()
        self.llm = get_llm()
        self.config = get_config()
        self.logger = AgentLogger()

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt defining this agent's persona and capabilities."""
        ...

    def run(self, task: str, context: str = "") -> str:
        """Execute a task using the ReAct loop.

        The loop: send task + context → LLM thinks → selects tool → executes → observes → repeats.
        """
        self.logger.start_agent(self.name, task)

        memory = ConversationMemory()
        memory.add_system(self.get_system_prompt())

        user_msg = f"Task: {task}"
        if context:
            user_msg += f"\n\nAdditional Context:\n{context}"
        memory.add_user(user_msg)

        tool_schemas = self.tools.get_schemas() if self.tools._tools else None
        max_iterations = self.config.llm.max_tool_calls
        final_result = ""

        for iteration in range(max_iterations):
            response = self.llm.chat(
                messages=memory.to_list(),
                tools=tool_schemas,
            )

            prompt_tok = response["usage"]["prompt_tokens"]
            comp_tok = response["usage"]["completion_tokens"]
            self.logger.log_tokens(prompt_tok, comp_tok)

            content = response["content"]
            tool_calls = response.get("tool_calls", [])

            # Log the agent's thought process
            if content:
                self.logger.log_thought(content)

            # If no tool calls, the agent is done
            if not tool_calls:
                memory.add_assistant(content)
                final_result = content
                break

            # Process tool calls
            memory.add_assistant(content, tool_calls)

            for tc in tool_calls:
                func_name = tc["function"]["name"]
                try:
                    func_args = json.loads(tc["function"]["arguments"])
                except json.JSONDecodeError:
                    func_args = {}

                self.logger.log_action(func_name, func_args)

                result = self.tools.execute(func_name, func_args)
                self.logger.log_observation(result)

                memory.add_tool_result(tc["id"], func_name, result)

            memory.trim()

        if not final_result:
            final_result = "Agent reached maximum tool call iterations without a final answer."

        self.logger.end_agent(final_result)
        return final_result
