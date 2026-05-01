"""Conversation memory with sliding window context management."""

from typing import Any


class ConversationMemory:
    """Maintains conversation history with automatic context window management."""

    def __init__(self, max_messages: int = 50) -> None:
        self.messages: list[dict[str, Any]] = []
        self.max_messages = max_messages

    def add_system(self, content: str) -> None:
        self.messages.append({"role": "system", "content": content})

    def add_user(self, content: str) -> None:
        self.messages.append({"role": "user", "content": content})

    def add_assistant(self, content: str, tool_calls: list[dict[str, Any]] | None = None) -> None:
        msg: dict[str, Any] = {"role": "assistant", "content": content}
        if tool_calls:
            msg["tool_calls"] = tool_calls
        self.messages.append(msg)

    def add_tool_result(self, tool_call_id: str, name: str, result: str) -> None:
        self.messages.append({
            "role": "tool",
            "tool_call_id": tool_call_id,
            "name": name,
            "content": result,
        })

    def trim(self) -> None:
        """Keep system message + last N messages."""
        if len(self.messages) <= self.max_messages:
            return
        system_msgs = [m for m in self.messages if m["role"] == "system"]
        other_msgs = [m for m in self.messages if m["role"] != "system"]
        trimmed = other_msgs[-(self.max_messages - len(system_msgs)):]
        self.messages = system_msgs + trimmed

    def to_list(self) -> list[dict[str, Any]]:
        return list(self.messages)

    def clear(self) -> None:
        self.messages = []
