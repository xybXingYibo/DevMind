#!/usr/bin/env python3
"""Demo 3: Full Development Cycle — Requirement → Architecture → Code → Review → Tests.

Orchestrator coordinates: Architect → Coder → Reviewer → Tester → Final Report.

Usage:
    python demos/demo_full_cycle.py              # Use real LLM (needs API key in .env)
    python demos/demo_full_cycle.py --mock       # Use simulated agents (no API needed)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.agents.architect import ArchitectAgent
from src.agents.coder import CoderAgent
from src.agents.reviewer import ReviewerAgent
from src.agents.tester import TesterAgent
from src.agents.orchestrator import OrchestratorAgent
from src.core.tool_registry import Tool, ToolRegistry
from src.tools.code_analysis import analyze_complexity, check_style, find_functions
from src.tools.file_ops import list_directory, read_file, search_content, write_file
from src.tools.shell import run_command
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
    registry.register(Tool("write_file", "Write content to a file", {
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "Path to the file"},
            "content": {"type": "string", "description": "Content to write"},
        },
        "required": ["path", "content"],
    }, write_file))
    registry.register(Tool("analyze_complexity", "Analyze cyclomatic complexity", {
        "type": "object",
        "properties": {"path": {"type": "string", "description": "Path to Python file"}},
        "required": ["path"],
    }, analyze_complexity))
    registry.register(Tool("find_functions", "List functions and classes", {
        "type": "object",
        "properties": {"path": {"type": "string", "description": "Path to Python file"}},
        "required": ["path"],
    }, find_functions))
    registry.register(Tool("run_command", "Execute a shell command", {
        "type": "object",
        "properties": {
            "command": {"type": "string", "description": "Shell command to execute"},
            "timeout": {"type": "integer", "description": "Max execution time in seconds"},
        },
        "required": ["command"],
    }, run_command))
    return registry


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="DevMind Full Development Cycle Demo")
    parser.add_argument("--mock", action="store_true", help="Run in simulated mode (no API key needed)")
    args = parser.parse_args()

    tools = create_tools()

    # The requirement: build a URL shortener service
    requirement = """\
Build a simple URL shortener service with the following requirements:

1. Shorten a URL: POST /shorten with {"url": "..."} returns {"short_code": "abc123"}
2. Redirect: GET /{short_code} redirects to the original URL (HTTP 302)
3. Stats: GET /stats/{short_code} returns {"url": "...", "access_count": N, "created_at": "..."}
4. Short codes are 6-character alphanumeric strings
5. URLs must be valid (start with http:// or https://)
6. In-memory storage (use a dict, no external DB required)"""

    print("=" * 70)
    print("  DevMind Full Development Cycle")
    print("  Requirement → Architecture → Code → Review → Tests")
    print("=" * 70)
    print()

    if args.mock:
        _run_mock_full_cycle(requirement)
    else:
        _run_real_full_cycle(requirement, tools)

    logger.print_session_summary()


def _run_mock_full_cycle(requirement: str) -> None:
    from time import sleep
    from src.utils.logger import console
    from rich.panel import Panel

    output_dir = Path(__file__).resolve().parent.parent / "demos" / "_output"
    output_dir.mkdir(exist_ok=True)

    # Phase 1: Orchestrator
    logger.start_agent("Orchestrator", "Manage full development cycle for URL shortener")
    logger.log_thought(
        "This is a classic web service project. Decomposing into: "
        "1) Architect — design system structure, "
        "2) Coder — implement the service, "
        "3) Reviewer — audit code quality, "
        "4) Tester — generate test suite. "
        "All phases are sequential with dependencies."
    )
    sleep(0.3)
    logger.end_agent(
        "Pipeline: Architect → Coder → Reviewer → Tester → Final Report. "
        "Starting with architecture design..."
    )

    # Phase 2: Architect
    logger.start_agent("Architect", "Design URL shortener service architecture")
    sleep(0.2)
    logger.log_thought(
        "A URL shortener needs: 1) A web framework (FastAPI for simplicity), "
        "2) A hash function for code generation, 3) In-memory storage (dict), "
        "4) Input validation. Single-file architecture sufficient for this scope."
    )
    sleep(0.3)

    arch_output = """\
Architecture: URL Shortener Service

```
┌──────────────┐     ┌─────────────────┐     ┌──────────────┐
│   Client     │────▶│  FastAPI App    │────▶│  In-Memory   │
│              │◀────│                 │◀────│  Storage     │
└──────────────┘     └─────────────────┘     │  (dict)      │
                                             └──────────────┘
```

Components:
  - FastAPI application (single file: main.py)
  - URLValidator — validates URL format (starts with http(s)://)
  - CodeGenerator — generates 6-char alphanumeric codes (random.choices)
  - URLStore — dict-based storage with access tracking
  - 3 API endpoints: POST /shorten, GET /{code}, GET /stats/{code}

Technology: Python 3.12 + FastAPI + uvicorn
Storage: dict[str, dict] — {code: {url, access_count, created_at}}
Validation: Pydantic models for request/response schemas"""

    logger.end_agent(arch_output)

    # Phase 3: Coder
    logger.start_agent("Coder", "Implement the URL shortener based on architecture")
    sleep(0.2)
    logger.log_thought(
        "Implementing FastAPI app with Pydantic models, code generation using "
        "random.choices over ascii_letters+digits, in-memory dict storage, "
        "and proper error handling for invalid URLs and missing codes."
    )
    sleep(0.3)

    implementation = '''\
"""URL Shortener Service — FastAPI implementation."""

import random
import string
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl

app = FastAPI(title="URL Shortener")


class ShortenRequest(BaseModel):
    url: str


class ShortenResponse(BaseModel):
    short_code: str


class StatsResponse(BaseModel):
    url: str
    access_count: int
    created_at: str


class URLStore:
    def __init__(self) -> None:
        self._store: dict[str, dict] = {}

    def create(self, url: str) -> str:
        code = self._generate_code()
        self._store[code] = {
            "url": url,
            "access_count": 0,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        return code

    def get(self, code: str) -> dict | None:
        entry = self._store.get(code)
        if entry:
            entry["access_count"] += 1
        return entry

    def get_stats(self, code: str) -> dict | None:
        return self._store.get(code)

    def _generate_code(self) -> str:
        chars = string.ascii_letters + string.digits
        return "".join(random.choices(chars, k=6))


store = URLStore()


@app.post("/shorten", response_model=ShortenResponse)
def shorten_url(req: ShortenRequest):
    if not req.url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="URL must start with http:// or https://")
    code = store.create(req.url)
    return ShortenResponse(short_code=code)


@app.get("/{short_code}")
def redirect_url(short_code: str):
    entry = store.get(short_code)
    if not entry:
        raise HTTPException(status_code=404, detail="Short code not found")
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url=entry["url"], status_code=302)


@app.get("/stats/{short_code}", response_model=StatsResponse)
def get_stats(short_code: str):
    entry = store.get_stats(short_code)
    if not entry:
        raise HTTPException(status_code=404, detail="Short code not found")
    return StatsResponse(**entry)'''

    impl_path = output_dir / "main.py"
    impl_path.write_text(implementation)

    logger.log_action("write_file", {"path": str(impl_path), "content": f"<{len(implementation)} chars>"})
    logger.log_observation(f"Successfully wrote {len(implementation)} bytes to {impl_path}")
    sleep(0.2)

    logger.end_agent(
        "Implementation complete. FastAPI app with 3 endpoints, Pydantic validation, "
        "in-memory storage with access tracking. ~85 lines of clean code."
    )

    # Phase 4: Reviewer
    logger.start_agent("Reviewer", "Review the URL shortener implementation")
    sleep(0.2)
    logger.log_thought(
        "Reviewing the code... The implementation looks solid. "
        "A few improvement suggestions to note."
    )
    sleep(0.3)

    logger.log_action("analyze_complexity", {"path": str(impl_path)})
    logger.log_observation(
        "  shorten_url() @ line 52: complexity=2 (LOW), lines=5\n"
        "  redirect_url() @ line 59: complexity=2 (LOW), lines=6\n"
        "  get_stats() @ line 67: complexity=2 (LOW), lines=5\n"
        "  URLStore.create() @ line 28: complexity=1 (LOW), lines=8\n"
        "  URLStore.get() @ line 37: complexity=2 (LOW), lines=5\n"
        "  URLStore._generate_code() @ line 47: complexity=1 (LOW), lines=3"
    )
    sleep(0.2)

    review_report = """\
[LOW] [SECURITY] _generate_code() — random.choices is not cryptographically secure
  Consider secrets.choice() for production to prevent predictable short codes.

[LOW] [CORRECTNESS] — No URL format validation beyond http(s) prefix check
  Malformed URLs like "https://" will be accepted. Could add urllib.parse validation.

[LOW] [FEATURE] — No collision detection in code generation
  With 6-char codes (62^6 combinations), collision risk is very low, but could add retry.

Summary: Implementation is clean and functional. 3 LOW-severity suggestions for production hardening."""

    logger.end_agent(review_report)

    # Phase 5: Tester
    logger.start_agent("Tester", "Generate test suite for the URL shortener")
    sleep(0.2)
    logger.log_thought(
        "Need tests for: 1) URL shortening (happy path + invalid URL), "
        "2) Redirect (valid code + 404), 3) Stats endpoint, "
        "4) URLStore unit tests. Using FastAPI TestClient."
    )
    sleep(0.3)

    test_code = '''\
"""Tests for URL Shortener Service."""

import pytest
from fastapi.testclient import TestClient
from main import app, store

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_store():
    store._store.clear()


class TestShorten:
    def test_valid_url_returns_code(self):
        resp = client.post("/shorten", json={"url": "https://example.com"})
        assert resp.status_code == 200
        data = resp.json()
        assert "short_code" in data
        assert len(data["short_code"]) == 6

    def test_invalid_url_returns_400(self):
        resp = client.post("/shorten", json={"url": "ftp://files.com"})
        assert resp.status_code == 400

    def test_missing_url_field(self):
        resp = client.post("/shorten", json={})
        assert resp.status_code == 422


class TestRedirect:
    def test_valid_code_redirects(self):
        code = store.create("https://example.com")
        resp = client.get(f"/{code}", follow_redirects=False)
        assert resp.status_code == 302
        assert resp.headers["location"] == "https://example.com"

    def test_unknown_code_returns_404(self):
        resp = client.get("/zzzzzz")
        assert resp.status_code == 404

    def test_access_count_increments(self):
        code = store.create("https://example.com")
        client.get(f"/{code}", follow_redirects=False)
        client.get(f"/{code}", follow_redirects=False)
        stats = store.get_stats(code)
        assert stats["access_count"] == 2


class TestStats:
    def test_stats_endpoint(self):
        code = store.create("https://example.com")
        resp = client.get(f"/stats/{code}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["url"] == "https://example.com"
        assert "created_at" in data

    def test_stats_unknown_code(self):
        resp = client.get("/stats/nonexist")
        assert resp.status_code == 404'''

    test_path = output_dir / "test_main.py"
    test_path.write_text(test_code)

    logger.log_action("write_file", {"path": str(test_path), "content": f"<{len(test_code)} chars>"})
    logger.log_observation(f"Successfully wrote {len(test_code)} bytes to {test_path}")
    sleep(0.2)

    logger.end_agent(
        "Test suite generated: 7 test cases covering all 3 endpoints + URLStore. "
        "Includes happy path, validation errors, 404 handling, and access count verification."
    )

    # Final summary
    sleep(0.3)
    console.print()
    console.print(Panel(
        "Full Development Cycle Complete!\n\n"
        "Phase 1: Orchestrator — decomposed requirement into 4 sub-tasks\n"
        "Phase 2: Architect — designed 3-component FastAPI architecture\n"
        "Phase 3: Coder — implemented 85-line URL shortener\n"
        "Phase 4: Reviewer — found 3 LOW-severity suggestions\n"
        "Phase 5: Tester — generated 7 comprehensive test cases\n\n"
        f"Output: {output_dir}/",
        title="[bold green]Final Orchestrator Synthesis[/bold green]",
        border_style="green"
    ))
    console.print(f"\n[yellow]All files generated in: {output_dir}/[/yellow]")


def _run_real_full_cycle(requirement: str, tools: ToolRegistry) -> None:
    orchestrator = OrchestratorAgent(tools)
    task = (
        f"Manage a complete software development cycle for the following requirement:\n\n"
        f"{requirement}\n\n"
        "Coordinate: Architect → Coder → Reviewer → Tester. "
        "Each agent should use the available tools to read/write files and produce their output. "
        "Save the final implementation and tests to demos/_output/."
    )
    orchestrator.run(task)


if __name__ == "__main__":
    main()
