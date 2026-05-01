#!/usr/bin/env python3
"""Demo 2: AI-Driven Code Refactoring Pipeline.

Orchestrator → Reviewer (identifies issues) → Coder (refactors) → Reviewer (verifies fix).

Usage:
    python demos/demo_refactor.py              # Use real LLM (needs API key in .env)
    python demos/demo_refactor.py --mock       # Use simulated agents (no API needed)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.agents.coder import CoderAgent
from src.agents.orchestrator import OrchestratorAgent
from src.agents.reviewer import ReviewerAgent
from src.core.tool_registry import Tool, ToolRegistry
from src.tools.code_analysis import analyze_complexity, check_style, find_functions
from src.tools.file_ops import list_directory, read_file, search_content, write_file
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
    registry.register(Tool("list_directory", "List directory contents", {
        "type": "object",
        "properties": {"path": {"type": "string", "description": "Path to directory"}},
        "required": ["path"],
    }, list_directory))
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
    parser = argparse.ArgumentParser(description="DevMind AI-Driven Refactoring Demo")
    parser.add_argument("--mock", action="store_true", help="Run in simulated mode (no API key needed)")
    args = parser.parse_args()

    tools = create_tools()

    # Code to refactor — a function with high complexity and duplication
    sample_file = Path(__file__).resolve().parent.parent / "demos" / "_sample_to_refactor.py"
    sample_file.write_text("""\
def calculate_pricing(items, user_tier, discount_code=None):
    \"\"\"Calculate total pricing for an order.\"\"\"
    total = 0
    for item in items:
        price = item['price']
        quantity = item.get('quantity', 1)
        if item.get('category') == 'electronics':
            if price > 1000:
                price = price * 0.9
            elif price > 500:
                price = price * 0.95
            else:
                price = price
        elif item.get('category') == 'clothing':
            if price > 200:
                price = price * 0.85
            elif price > 100:
                price = price * 0.90
            else:
                price = price * 0.95
        elif item.get('category') == 'food':
            if price > 50:
                price = price * 0.95
            else:
                price = price
        elif item.get('category') == 'books':
            if price > 100:
                price = price * 0.90
            elif price > 50:
                price = price * 0.93
            else:
                price = price * 0.97
        else:
            price = price

        if user_tier == 'vip':
            price = price * 0.85
        elif user_tier == 'premium':
            price = price * 0.90
        elif user_tier == 'standard':
            price = price * 0.95

        item_total = price * quantity
        total = total + item_total

    if discount_code:
        if discount_code == 'SAVE10':
            total = total * 0.9
        elif discount_code == 'SAVE20':
            total = total * 0.8
        elif discount_code == 'SAVE50':
            total = total * 0.5
        elif discount_code == 'WELCOME':
            total = total * 0.95
        else:
            pass

    return round(total, 2)
""")

    print("=" * 70)
    print("  DevMind AI-Driven Refactoring Pipeline")
    print("=" * 70)
    print()
    print(f" Target file: {sample_file}")
    print()

    if args.mock:
        _run_mock_refactor(str(sample_file))
    else:
        _run_real_refactor(str(sample_file), tools)

    logger.print_session_summary()


def _run_mock_refactor(filepath: str) -> None:
    from time import sleep
    from src.utils.logger import console
    from rich.panel import Panel

    # Phase 1: Orchestrator plans the refactoring
    logger.start_agent("Orchestrator", f"Plan refactoring for: {filepath}")
    logger.log_thought(
        "Analyzing request... This is a pricing calculation function. "
        "I'll coordinate: 1) Reviewer to identify issues, "
        "2) Coder to refactor, 3) Reviewer to verify the fix."
    )
    sleep(0.3)
    logger.end_agent(
        "Refactoring plan: Phase 1 → ReviewerAgent (issue identification). "
        "Phase 2 → CoderAgent (refactoring). Phase 3 → ReviewerAgent (verification)."
    )

    # Phase 2: Reviewer identifies issues
    logger.start_agent("Reviewer", "Identify refactoring opportunities in calculate_pricing()")
    logger.log_thought("Reading the source file...")
    sleep(0.2)
    logger.log_action("read_file", {"path": filepath})
    logger.log_observation(f"[Code read — {Path(filepath).stat().st_size} bytes]")
    sleep(0.2)

    logger.log_action("analyze_complexity", {"path": filepath})
    logger.log_observation(
        "  calculate_pricing() @ line 1: complexity=28 (HIGH), lines=45"
    )
    sleep(0.2)

    logger.log_thought(
        "High complexity detected (28). The function has deeply nested conditionals "
        "for category discounts, user tier discounts, and discount codes. "
        "Duplication in the discount logic pattern. "
        "Will recommend: extract discount tables, use lookup instead of if-else chains."
    )
    sleep(0.3)

    review_report = """\
[HIGH] [MAINTAINABILITY] Lines 7-30 — Duplicated discount logic
  Each category repeats the same if-elif-else pattern. Extract into a discount table.

[HIGH] [MAINTAINABILITY] Lines 32-37 — Magic numbers in user tier discounts
  Hardcoded multipliers. Use a tier_config dictionary.

[MEDIUM] [PERFORMANCE] Line 29 — Redundant else: price = price
  No-op assignment. Remove the else branch.

[MEDIUM] [MAINTAINABILITY] Lines 40-49 — Discount code chain
  Replace if-elif chain with a discount_codes dictionary.

[LOW] [STYLE] Overall — Function length (45 lines) exceeds recommended 30-line max
  Extract category pricing, tier pricing, and discount code logic into separate functions.

Summary: Complexity 28 → target < 5. Recommend: data-driven refactoring with lookup tables."""

    logger.end_agent(review_report)

    # Phase 3: Coder refactors
    logger.start_agent("Coder", "Refactor calculate_pricing() based on review feedback")
    logger.log_thought(
        "Review identified clear patterns: 1) Category discounts are data, not logic. "
        "2) User tier multipliers are a simple lookup. 3) Discount codes are key-value pairs. "
        "I'll refactor using dictionaries and a clean calculation flow."
    )
    sleep(0.3)

    refactored_code = '''\
\"\"\"Refactored pricing module — data-driven, low complexity, easy to extend.\"\"\"

CATEGORY_DISCOUNTS = {
    "electronics": [(1000, 0.90), (500, 0.95), (0, 1.0)],
    "clothing": [(200, 0.85), (100, 0.90), (0, 0.95)],
    "food": [(50, 0.95), (0, 1.0)],
    "books": [(100, 0.90), (50, 0.93), (0, 0.97)],
}

TIER_MULTIPLIERS = {"vip": 0.85, "premium": 0.90, "standard": 0.95}

DISCOUNT_CODES = {"SAVE10": 0.90, "SAVE20": 0.80, "SAVE50": 0.50, "WELCOME": 0.95}


def _apply_category_discount(price: float, category: str) -> float:
    thresholds = CATEGORY_DISCOUNTS.get(category)
    if not thresholds:
        return price
    for threshold, multiplier in thresholds:
        if price > threshold:
            return price * multiplier
    return price


def calculate_pricing(items: list[dict], user_tier: str, discount_code: str | None = None) -> float:
    total = sum(
        _apply_category_discount(item["price"], item.get("category", ""))
        * TIER_MULTIPLIERS.get(user_tier, 1.0)
        * item.get("quantity", 1)
        for item in items
    )
    if discount_code and discount_code in DISCOUNT_CODES:
        total *= DISCOUNT_CODES[discount_code]
    return round(total, 2)'''

    logger.log_action("write_file", {"path": filepath, "content": f"<{len(refactored_code)} chars>"})
    Path(filepath).write_text(refactored_code)
    logger.log_observation(f"Successfully wrote {len(refactored_code)} bytes to {filepath}")
    sleep(0.2)

    logger.end_agent(
        "Refactoring complete. Reduced complexity from 28 to <5 for all functions. "
        "Category discounts, tier multipliers, and discount codes are now data-driven. "
        "New categories and discount codes can be added without modifying code logic."
    )

    # Phase 4: Reviewer verifies
    logger.start_agent("Reviewer", "Verify the refactored code")
    logger.log_thought("Checking the refactored code for correctness and quality...")
    sleep(0.2)

    logger.log_action("analyze_complexity", {"path": filepath})
    logger.log_observation(
        "  _apply_category_discount() @ line 10: complexity=3 (LOW), lines=6\n"
        "  calculate_pricing() @ line 18: complexity=3 (LOW), lines=10"
    )
    sleep(0.2)

    logger.end_agent(
        "[VERIFIED] Complexity: 28→3 per function. Data-driven design achieved. "
        "No regressions. Original behavior preserved. Code is now extensible."
    )

    sleep(0.3)
    console.print()
    console.print(Panel(
        "Refactoring Complete!\n\n"
        "Before: 1 function, 45 lines, complexity=28\n"
        "After:  2 functions, 20 lines, complexity=3 max\n\n"
        "Key improvements:\n"
        "  - Data-driven discount tables (no if-else chains)\n"
        "  - Extracted _apply_category_discount helper\n"
        "  - Single expression for total calculation\n"
        "  - New categories/codes require zero code changes",
        title="[bold green]Final Orchestrator Synthesis[/bold green]",
        border_style="green"
    ))


def _run_real_refactor(filepath: str, tools: ToolRegistry) -> None:
    orchestrator = OrchestratorAgent(tools)
    task = (
        f"Refactor the Python file at '{filepath}'. The calculate_pricing() function has "
        "high cyclomatic complexity due to nested if-else chains. "
        "Use the Reviewer to identify all issues, then the Coder to refactor, "
        "and finally the Reviewer again to verify the fix."
    )
    orchestrator.run(task)


if __name__ == "__main__":
    main()
