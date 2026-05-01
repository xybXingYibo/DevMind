#!/usr/bin/env python3
"""Demo 1: Multi-Agent Code Review Pipeline.

Orchestrator → Reviewer (security + performance + style) + Architect (design review) → Report.

Usage:
    python demos/demo_code_review.py              # Use real LLM (needs API key in .env)
    python demos/demo_code_review.py --mock       # Use simulated agents (no API needed)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.agents.architect import ArchitectAgent
from src.agents.orchestrator import OrchestratorAgent
from src.agents.reviewer import ReviewerAgent
from src.core.tool_registry import Tool, ToolRegistry
from src.tools.code_analysis import analyze_complexity, check_style, find_functions
from src.tools.file_ops import list_directory, read_file, search_content
from src.utils.logger import logger


def create_tools() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(Tool("read_file", "Read a file's contents", {
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "Path to the file"},
            "start_line": {"type": "integer", "description": "First line to read"},
            "end_line": {"type": "integer", "description": "Last line to read (-1 for all)"},
        },
        "required": ["path"],
    }, read_file))
    registry.register(Tool("list_directory", "List directory contents", {
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "Path to directory"},
        },
        "required": ["path"],
    }, list_directory))
    registry.register(Tool("search_content", "Search text in files", {
        "type": "object",
        "properties": {
            "directory": {"type": "string", "description": "Directory to search"},
            "pattern": {"type": "string", "description": "Pattern to search for"},
            "file_pattern": {"type": "string", "description": "File glob pattern"},
        },
        "required": ["directory", "pattern"],
    }, search_content))
    registry.register(Tool("analyze_complexity", "Analyze cyclomatic complexity", {
        "type": "object",
        "properties": {"path": {"type": "string", "description": "Path to Python file"}},
        "required": ["path"],
    }, analyze_complexity))
    registry.register(Tool("check_style", "Check code style issues", {
        "type": "object",
        "properties": {"path": {"type": "string", "description": "Path to Python file"}},
        "required": ["path"],
    }, check_style))
    registry.register(Tool("find_functions", "List functions and classes", {
        "type": "object",
        "properties": {"path": {"type": "string", "description": "Path to Python file"}},
        "required": ["path"],
    }, find_functions))
    return registry


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="DevMind Multi-Agent Code Review Demo")
    parser.add_argument("--mock", action="store_true", help="Run in simulated mode (no API key needed)")
    args = parser.parse_args()

    tools = create_tools()

    # Sample code with intentional issues
    sample_file = Path(__file__).resolve().parent.parent / "demos" / "_sample_bad_code.py"
    sample_file.write_text("""\
import os
import sqlite3

# Hardcoded credentials - security risk!
DB_PASSWORD = "admin123"
API_KEY = "sk-abc123def456ghi789jkl"

def run_query(query, params=None):
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    # SQL injection vulnerability - direct string formatting
    cursor.execute(f"SELECT * FROM users WHERE name = '{query}'")
    return cursor.fetchall()

def process_data(data):
    result = []
    for item in data:
        if item:
            if item['type'] == 'A':
                if item['value'] > 0:
                    if item['value'] < 100:
                        result.append(item['value'] * 1.1)
                    else:
                        if item['value'] < 1000:
                            result.append(item['value'] * 0.9)
                        else:
                            result.append(item['value'] * 0.8)
                else:
                    result.append(0)
            elif item['type'] == 'B':
                if item['value'] > 0:
                    result.append(item['value'] * 2)
    return sum(result)

def delete_user(user_id):
    conn = sqlite3.connect("users.db")
    # No parameterized query
    conn.execute("DELETE FROM users WHERE id = " + str(user_id))
    conn.commit()

def read_config():
    path = os.environ.get("CONFIG_PATH", "/etc/app/config.ini")
    with open(path) as f:
        return f.read()

class UserManager:
    def __init__(self):
        self.users = []

    def add_user(self, name, email, role):
        self.users.append({'name': name, 'email': email, 'role': role})

    def get_user(self, user_id):
        return self.users[user_id]

    def get_all(self):
        return self.users

    def update_user(self, user_id, name, email, role):
        self.users[user_id] = {'name': name, 'email': email, 'role': role}

    def delete(self, user_id):
        del self.users[user_id]
""")

    print("=" * 70)
    print("  DevMind Multi-Agent Code Review Pipeline")
    print("=" * 70)
    print()
    print(f" Target file: {sample_file}")
    print()

    if args.mock:
        _run_mock_review(str(sample_file))
    else:
        _run_real_review(str(sample_file), tools)

    logger.print_session_summary()


def _run_mock_review(filepath: str) -> None:
    """Simulated multi-agent review with pre-defined output for demonstration."""
    from time import sleep
    from src.utils.logger import console
    from rich.panel import Panel

    # Orchestrator phase
    logger.start_agent("Orchestrator", f"Review code file: {filepath}")
    logger.log_thought(
        "I will decompose this code review into: "
        "1) Security audit by Reviewer, 2) Code quality & performance review by Reviewer, "
        "3) Architecture assessment by Architect."
    )
    sleep(0.3)
    logger.log_thought("Dispatching to ReviewerAgent for security + quality review...")
    sleep(0.2)
    logger.end_agent(
        "Review plan: Phase 1 → ReviewerAgent (security + quality). "
        "Phase 2 → ArchitectAgent (design). Phases can run in parallel."
    )

    # Reviewer phase
    logger.start_agent("Reviewer", "Security audit + code quality review of the target file")
    logger.log_thought("Reading file to understand the codebase structure...")
    sleep(0.2)
    logger.log_action("read_file", {"path": filepath})
    logger.log_observation(f"[File contents read — {Path(filepath).stat().st_size} bytes]")
    sleep(0.3)

    logger.log_thought(
        "Analyzing code... Found several issues across security, performance, and maintainability categories."
    )
    sleep(0.2)
    logger.log_action("analyze_complexity", {"path": filepath})
    logger.log_observation(
        "  process_data() @ line 14: complexity=12 (HIGH), lines=13\n"
        "  run_query() @ line 8: complexity=1 (LOW), lines=5\n"
        "  delete_user() @ line 32: complexity=1 (LOW), lines=5"
    )
    sleep(0.2)

    logger.log_action("check_style", {"path": filepath})
    logger.log_observation("No style issues found")
    sleep(0.2)

    review_report = """\
[CRITICAL] [SECURITY] Line 5-6 — Hardcoded credentials
  DB_PASSWORD and API_KEY are hardcoded in source. Use environment variables or a secrets manager.

[CRITICAL] [SECURITY] Line 11 — SQL injection vulnerability
  f-string interpolation in SQL query. Use parameterized queries: cursor.execute("SELECT ... WHERE name = ?", (query,))

[HIGH] [SECURITY] Line 33 — SQL injection via string concatenation
  DELETE statement uses string concatenation. Use parameterized queries.

[HIGH] [SECURITY] Line 36-38 — Path traversal risk
  User-controlled CONFIG_PATH env var could read arbitrary files. Validate the path.

[MEDIUM] [CORRECTNESS] Line 43 — Missing bounds check
  get_user() will raise IndexError for invalid user_id. Add range check.

[MEDIUM] [CORRECTNESS] Line 51 — Missing bounds check
  delete() method also lacks bounds checking.

[LOW] [PERFORMANCE] Line 14-27 — Deeply nested conditionals (complexity=12)
  process_data() has 6 levels of nesting. Refactor using guard clauses or strategy pattern.

[LOW] [MAINTAINABILITY] Line 40-55 — UserManager duplicates list operations
  Replace with a proper ORM or at minimum a dict-based lookup.

Summary: 2 CRITICAL, 2 HIGH, 2 MEDIUM, 2 LOW — 8 total issues found."""

    logger.end_agent(review_report)

    # Architect phase
    logger.start_agent("Architect", "Assess architecture and design patterns")
    logger.log_thought("Examining the code structure for architectural patterns and anti-patterns...")
    sleep(0.2)
    logger.log_action("find_functions", {"path": filepath})
    logger.log_observation(
        "  def run_query(query, params=None) @ line 8\n"
        "  def process_data(data) @ line 14\n"
        "  def delete_user(user_id) @ line 32\n"
        "  def read_config() @ line 36\n"
        "  class UserManager @ line 40"
    )
    sleep(0.2)

    architect_report = """\
Architecture Assessment:

1. **No separation of concerns** — Database access, business logic, and configuration
   reading are all mixed in a single module.

2. **No abstraction layer for data access** — SQLite calls are scattered across
   multiple functions. Introduce a Repository pattern.

3. **Configuration is not centralized** — read_config() reads from an arbitrary
   path. Use a Config object loaded at startup.

4. **UserManager is an in-memory store** — No persistence guarantee. Data lost on
   process restart. This is fine for a cache layer, but it's misused as primary storage.

Recommendation: Refactor into 3 layers:
  - data/ — Repository classes for database access
  - domain/ — Business logic (UserService)
  - config/ — Centralized configuration with validation"""

    logger.end_agent(architect_report)

    sleep(0.3)
    console.print()
    console.print(Panel(
        "Multi-Agent Code Review Complete. 8 issues found (2 critical, 2 high).\n"
        "Recommended: Fix critical security issues before deployment.\n"
        "Architecture: Refactor into 3-layer design for maintainability.",
        title="[bold green]Final Orchestrator Synthesis[/bold green]",
        border_style="green"
    ))


def _run_real_review(filepath: str, tools: ToolRegistry) -> None:
    """Run actual LLM-powered multi-agent review."""
    orchestrator = OrchestratorAgent(tools)

    task = (
        f"Review the Python file at '{filepath}'. "
        "Coordinate a comprehensive code review covering security, performance, "
        "code quality, and architecture. "
        "Use the Reviewer agent for security + quality and the Architect agent for design review."
    )

    orchestrator.run(task)


if __name__ == "__main__":
    main()
