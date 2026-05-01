# DevMind — Multi-Agent Code Engineering System

[![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A multi-agent collaborative software engineering system powered by LLMs. DevMind orchestrates 6 specialized AI agents (Orchestrator, Architect, Coder, Reviewer, Tester, Documenter) to automate the full software development lifecycle — from requirements analysis to tested, documented code.

## Architecture

```
                        ┌─────────────────┐
                        │   Orchestrator   │
                        │  Task Decomposition
                        │  Agent Dispatch   │
                        │  Result Synthesis │
                        └────────┬────────┘
               ┌─────────────────┼─────────────────┐
               │                 │                 │
        ┌──────▼──────┐  ┌──────▼──────┐  ┌──────▼──────┐
        │  Architect  │  │    Coder    │  │  Reviewer   │
        │  System     │  │  Code       │  │  Security   │
        │  Design     │  │  Implement  │  │  Quality     │
        └─────────────┘  └─────────────┘  └─────────────┘
               │                 │                 │
        ┌──────▼──────┐  ┌──────▼──────┐
        │   Tester    │  │ Documenter  │
        │  Test Gen   │  │  API Docs   │
        └─────────────┘  └─────────────┘
```

## Key Features

- **Multi-Agent Collaboration** — 6 specialized agents work together, coordinated by an Orchestrator
- **Long-Chain Reasoning** — Each agent uses the ReAct (Think → Act → Observe) loop for complex, multi-step problem solving
- **Tool Integration** — Agents use real tools: file I/O, AST code analysis, shell execution
- **Model Agnostic** — Works with any OpenAI-compatible API (MiMo, OpenAI, Anthropic, etc.)
- **Token Tracking** — Every agent interaction tracks token consumption for cost optimization
- **Rich Terminal Output** — Beautiful, structured output perfect for demos and screenshots

## Quick Start

### Prerequisites

- Python 3.12+
- An LLM API key (MiMo, OpenAI, or any OpenAI-compatible provider)

### Setup

```bash
# Clone the repository
git clone <repo-url>
cd DevMind

# Create virtual environment
mamba create -p .venv python=3.12 -y
mamba run -p .venv pip install -r requirements.txt

# Or with conda/pip
# conda create -p .venv python=3.12 -y
# python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your API key and preferences
```

### Run Demos

```bash
# Demo 1: Multi-Agent Code Review (no API key needed)
mamba run -p .venv python demos/demo_code_review.py --mock

# Demo 2: AI-Driven Refactoring (no API key needed)
mamba run -p .venv python demos/demo_refactor.py --mock

# Demo 3: Full Development Cycle (no API key needed)
mamba run -p .venv python demos/demo_full_cycle.py --mock

# With real LLM (requires API key in .env)
mamba run -p .venv python demos/demo_code_review.py
```

## Project Structure

```
├── src/
│   ├── agents/           # Agent implementations
│   │   ├── base.py           # Base Agent with ReAct loop
│   │   ├── orchestrator.py   # Task decomposition & coordination
│   │   ├── architect.py      # System architecture design
│   │   ├── coder.py          # Code implementation
│   │   ├── reviewer.py       # Code review & security audit
│   │   ├── tester.py         # Test generation
│   │   └── documenter.py     # Documentation generation
│   ├── core/             # Core infrastructure
│   │   ├── llm.py            # LLM client (OpenAI-compatible)
│   │   ├── memory.py         # Conversation memory management
│   │   └── tool_registry.py  # Tool registration & dispatch
│   ├── tools/            # Agent tools
│   │   ├── file_ops.py       # File system operations
│   │   ├── code_analysis.py  # AST analysis & metrics
│   │   └── shell.py          # Shell command execution
│   └── utils/            # Utilities
│       ├── config.py         # Configuration management
│       └── logger.py         # Structured logging & token tracking
├── demos/                # Demo scripts
│   ├── demo_code_review.py   # Multi-agent code review pipeline
│   ├── demo_refactor.py      # AI-driven refactoring pipeline
│   └── demo_full_cycle.py    # Full development lifecycle
├── screenshots/          # Demo screenshots
├── requirements.txt
└── README.md
```

## How It Works

### ReAct Loop (Reasoning + Acting)

Each agent follows the ReAct pattern for long-chain reasoning:

```
1. Receive Task → 2. Think (analyze) → 3. Select Tool → 4. Execute → 5. Observe → 6. Think → ...
```

This loop continues until the agent produces a final answer, enabling complex multi-step reasoning chains.

### Multi-Agent Orchestration

The Orchestrator agent:
1. **Decomposes** the user's request into sub-tasks
2. **Dispatches** each sub-task to the appropriate specialist agent
3. **Synthesizes** all results into a coherent final output

### Token Tracking

Every LLM call is logged with token usage (prompt + completion). The session summary shows total token consumption across all agents — perfect for demonstrating real AI usage volume.

## Supported Providers

| Provider | Model Example | base_url |
|----------|--------------|----------|
| MiMo | mimo-v2.5-pro | `https://api.xiaomimimo.com/v1` |
| OpenAI | gpt-4o | `https://api.openai.com/v1` |
| Anthropic | claude-sonnet-4-6 | Via compatible proxy |
| Any OpenAI-compatible | — | Your endpoint |

## License

MIT
