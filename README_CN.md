# DevMind — 多智能体代码工程系统

[![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

基于大语言模型（LLM）的多智能体协作软件工程系统。DevMind 调度 6 个专业 AI 智能体（编排器、架构师、编码者、审查者、测试者、文档者），自动化完整的软件开发生命周期——从需求分析到经过测试和文档化的代码。

## 架构

```
                        ┌─────────────────┐
                        │    编排器        │
                        │   任务分解       │
                        │   智能体调度     │
                        │   结果合成       │
                        └────────┬────────┘
               ┌─────────────────┼─────────────────┐
               │                 │                 │
        ┌──────▼──────┐  ┌──────▼──────┐  ┌──────▼──────┐
        │   架构师     │  │   编码者     │  │   审查者     │
        │   系统设计   │  │   代码实现   │  │   安全检查   │
        │             │  │             │  │   质量审查    │
        └─────────────┘  └─────────────┘  └─────────────┘
               │                 │                 │
        ┌──────▼──────┐  ┌──────▼──────┐
        │   测试者     │  │   文档者     │
        │   测试生成   │  │   API 文档   │
        └─────────────┘  └─────────────┘
```

## 核心特性

- **多智能体协作** — 6 个专业智能体在编排器的协调下协同工作
- **长链推理** — 每个智能体使用 ReAct（思考 → 行动 → 观察）循环进行复杂的多步问题求解
- **工具集成** — 智能体使用真实工具：文件 I/O、AST 代码分析、Shell 命令执行
- **模型无关** — 兼容任何 OpenAI 兼容 API（MiMo、OpenAI、Anthropic 等）
- **Token 追踪** — 每次智能体交互都会追踪 Token 消耗，用于成本优化
- **丰富的终端输出** — 美观、结构化的输出，非常适合演示和截屏

## 快速开始

### 环境要求

- Python 3.12+
- 一个 LLM API 密钥（MiMo、OpenAI 或任何 OpenAI 兼容的提供商）

### 安装配置

```bash
# 克隆仓库
git clone <repo-url>
cd DevMind

# 创建虚拟环境
mamba create -p .venv python=3.12 -y
mamba run -p .venv pip install -r requirements.txt

# 或使用 conda/pip
# conda create -p .venv python=3.12 -y
# python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt

# 配置
cp .env.example .env
# 编辑 .env 文件，填入你的 API 密钥和偏好设置
```

### 运行演示

```bash
# 演示 1：多智能体代码审查（无需 API 密钥）
mamba run -p .venv python demos/demo_code_review.py --mock

# 演示 2：AI 驱动重构（无需 API 密钥）
mamba run -p .venv python demos/demo_refactor.py --mock

# 演示 3：完整开发周期（无需 API 密钥）
mamba run -p .venv python demos/demo_full_cycle.py --mock

# 使用真实 LLM（需要在 .env 中配置 API 密钥）
mamba run -p .venv python demos/demo_code_review.py
```

## 项目结构

```
├── src/
│   ├── agents/           # 智能体实现
│   │   ├── base.py           # 基础智能体（包含 ReAct 循环）
│   │   ├── orchestrator.py   # 任务分解与协调
│   │   ├── architect.py      # 系统架构设计
│   │   ├── coder.py          # 代码实现
│   │   ├── reviewer.py       # 代码审查与安全审计
│   │   ├── tester.py         # 测试生成
│   │   └── documenter.py     # 文档生成
│   ├── core/             # 核心基础设施
│   │   ├── llm.py            # LLM 客户端（OpenAI 兼容）
│   │   ├── memory.py         # 对话记忆管理
│   │   └── tool_registry.py  # 工具注册与调度
│   ├── tools/            # 智能体工具
│   │   ├── file_ops.py       # 文件系统操作
│   │   ├── code_analysis.py  # AST 分析与代码度量
│   │   └── shell.py          # Shell 命令执行
│   └── utils/            # 工具集
│       ├── config.py         # 配置管理
│       └── logger.py         # 结构化日志与 Token 追踪
├── demos/                # 演示脚本
│   ├── demo_code_review.py   # 多智能体代码审查流水线
│   ├── demo_refactor.py      # AI 驱动重构流水线
│   └── demo_full_cycle.py    # 完整开发生命周期
├── screenshots/          # 演示截图
├── requirements.txt
└── README.md
```

## 工作原理

### ReAct 循环（推理 + 行动）

每个智能体遵循 ReAct 模式进行长链推理：

```
1. 接收任务 → 2. 思考（分析） → 3. 选择工具 → 4. 执行 → 5. 观察 → 6. 思考 → ...
```

此循环持续进行，直到智能体产生最终答案，从而实现复杂的多步推理链。

### 多智能体调度

编排器智能体：
1. **分解**用户请求为子任务
2. **调度**每个子任务到相应的专业智能体
3. **合成**所有结果，输出一致的最终成果

### Token 追踪

每次 LLM 调用都会记录 Token 使用情况（提示 + 补全）。会话摘要显示所有智能体的 Token 总消耗——非常适合展示真实的 AI 使用量。

## 支持的提供商

| 提供商 | 模型示例 | base_url |
|--------|----------|----------|
| MiMo | mimo-v2.5-pro | `https://api.xiaomimimo.com/v1` |
| OpenAI | gpt-4o | `https://api.openai.com/v1` |
| Anthropic | claude-sonnet-4-6 | 通过兼容代理 |
| 任意 OpenAI 兼容 | — | 你的端点 |

## 许可证

MIT
