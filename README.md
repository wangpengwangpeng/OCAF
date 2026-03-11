# OCAF - OpenClaw CLI-Anything Factory

[English](#english) | [中文](#chinese)

---

## English

### What is OCAF?

**OCAF (OpenClaw CLI-Anything Factory)** is an automation framework that automatically generates **OpenClaw Skills** for any CLI (Command Line Interface) tool installed on your system. 

With OCAF, you can transform any CLI tool into an AI agent-usable skill for OpenClaw/ClawdBot/MoltBot, enabling AI agents to directly control professional software like Blender, Git, Python, and more.

### Vision

> **Today's Software Serves Humans. Tomorrow's Users will be Agents.**

OCAF bridges the gap between AI agents and system CLI tools, making every command-line tool instantly agent-controllable.

### Features

- 🔍 **Auto-Discovery**: Automatically scans system PATH to find available CLI tools
- 🤖 **LLM-Powered**: Uses MiniMax AI to generate high-quality Skill definitions with complete parameters
- 📦 **One-Click Deploy**: Generated Skills can be directly deployed to OpenClaw
- 🛠️ **Universal Support**: Works with any CLI tool (Git, Python, Node.js, Blender, curl, etc.)
- 📝 **Rich Documentation**: Auto-generates skill.yaml with command descriptions and parameters

### Quick Start

```powershell
# Clone the repository
git clone https://github.com/YourUsername/OCAF.git
cd OCAF/core

# Install dependencies
pip install typer rich requests

# Set up MiniMax API (optional, for LLM-powered generation)
$env:MINIMAX_API_KEY = "your-api-key"
$env:MINIMAX_GROUP_ID = "your-group-id"

# Generate a Skill
python -c "from ocaf_llm import gen; gen('git', use_llm=True)"

# Or use the CLI
python ocaf_llm.py gen git

# Batch generate from tools.txt
python ocaf_llm.py batch

# Deploy to OpenClaw
python deploy_skills.py
```

### OCAF vs CLI-Anything

| Feature | OCAF | CLI-Anything |
|---------|------|--------------|
| **Input** | Installed CLI tools | Source code |
| **Method** | Parse --help + LLM | Analyze codebase |
| **Dependency** | Claude Code plugin | Claude Code plugin |
| **Output** | OpenClaw Skills | CLI tools |
| **Target Users** | OpenClaw users | Claude Code users |
| **Ease of Use** | Simple (no coding needed) | Requires code analysis |

#### Key Differences:

1. **Input Source**:
   - **OCAF**: Works with any already-installed CLI tool on your system
   - **CLI-Anything**: Requires access to the software's source code

2. **Generation Method**:
   - **OCAF**: Parses CLI help text and uses LLM to generate Skill definitions
   - **CLI-Anything**: Analyzes source code to understand internal APIs

3. **Output Format**:
   - **OCAF**: Generates OpenClaw Skills (skill.yaml + index.js)
   - **CLI-Anything**: Generates standalone CLI tools

4. **Use Case**:
   - **OCAF**: Quickly add CLI tools to OpenClaw for AI agent usage
   - **CLI-Anything**: Build comprehensive CLI interfaces for complex software

### Generated Skills

OCAF has already generated Skills for:

| Skill | Description |
|-------|-------------|
| python | Python interpreter |
| node | Node.js runtime |
| npm | Node.js package manager |
| git | Version control |
| powershell | PowerShell |
| curl | HTTP request tool |
| blender | 3D modeling & rendering |
| tar | Archive utility |
| ping | Network testing |
| ipconfig | IP configuration |
| netstat | Network status |
| tasklist | Process list |

### Project Structure

```
OCAF/
├── core/
│   ├── ocaf_llm.py       # Main OCAF framework with LLM integration
│   ├── ocaf.py           # Basic OCAF CLI
│   ├── deploy_skills.py  # Deployment script
│   └── skills_registry/  # Generated Skills
│       └── pending/      # Unverified Skills
├── tools.txt             # List of CLI tools to generate
└── README.md
```

### Requirements

- Python 3.10+
- typer
- rich
- requests
- MiniMax API Key (optional, for LLM generation)

### License

MIT License

---

<a name="chinese"></a>

## 中文

### 什么是 OCAF？

**OCAF (OpenClaw CLI-Anything Factory)** 是一个自动化框架，可以为系统上安装的任何 CLI（命令行）工具自动生成 **OpenClaw Skills**。

通过 OCAF，你可以将任何 CLI 工具转换为 OpenClaw/ClawdBot/MoltBot 可用的 AI Agent 技能，让 AI 代理能直接控制 Blender、Git、Python 等专业软件。

### 愿景

> **今天的软件为人而生。明天的用户是 AI Agent。**

OCAF 弥补了 AI Agent 与系统 CLI 工具之间的差距，让每个命令行工具都能被 AI Agent 即时控制。

### 特性

- 🔍 **自动发现**: 自动扫描系统 PATH 查找可用的 CLI 工具
- 🤖 **LLM 驱动**: 使用 MiniMax AI 生成包含完整参数的高质量 Skill 定义
- 📦 **一键部署**: 生成的 Skills 可直接部署到 OpenClaw
- 🛠️ **通用支持**: 支持任何 CLI 工具（Git、Python、Node.js、Blender、curl 等）
- 📝 **丰富文档**: 自动生成包含命令描述和参数的 skill.yaml

### 快速开始

```powershell
# 克隆仓库
git clone https://github.com/YourUsername/OCAF.git
cd OCAF/core

# 安装依赖
pip install typer rich requests

# 设置 MiniMax API（可选，用于 LLM 生成）
$env:MINIMAX_API_KEY = "your-api-key"
$env:MINIMAX_GROUP_ID = "your-group-id"

# 生成 Skill
python -c "from ocaf_llm import gen; gen('git', use_llm=True)"

# 或使用 CLI
python ocaf_llm.py gen git

# 批量从 tools.txt 生成
python ocaf_llm.py batch

# 部署到 OpenClaw
python deploy_skills.py
```

### OCAF 与 CLI-Anything 对比

| 特性 | OCAF | CLI-Anything |
|------|------|--------------|
| **输入** | 已安装的 CLI 工具 | 源代码 |
| **方法** | 解析帮助 + LLM | 分析源代码 |
| **依赖** | Claude Code 插件 | Claude Code 插件 |
| **输出** | OpenClaw Skills | CLI 工具 |
| **目标用户** | OpenClaw 用户 | Claude Code 用户 |
| **易用性** | 简单（无需编码） | 需要代码分析 |

#### 主要区别：

1. **输入来源**：
   - **OCAF**: 适用于系统中任何已安装的 CLI 工具
   - **CLI-Anything**: 需要访问软件的源代码

2. **生成方式**：
   - **OCAF**: 解析 CLI 帮助文本并使用 LLM 生成 Skill 定义
   - **CLI-Anything**: 分析源代码以理解内部 API

3. **输出格式**：
   - **OCAF**: 生成 OpenClaw Skills（skill.yaml + index.js）
   - **CLI-Anything**: 生成独立的 CLI 工具

4. **使用场景**：
   - **OCAF**: 快速为 OpenClaw 添加 CLI 工具供 AI Agent 使用
   - **CLI-Anything**: 为复杂软件构建全面的 CLI 接口

### 已生成的 Skills

OCAF 已为以下工具生成 Skills：

| Skill | 描述 |
|-------|------|
| python | Python 解释器 |
| node | Node.js 运行时 |
| npm | Node.js 包管理器 |
| git | 版本控制 |
| powershell | PowerShell |
| curl | HTTP 请求工具 |
| blender | 3D 建模与渲染 |
| tar | 压缩工具 |
| ping | 网络测试 |
| ipconfig | IP 配置 |
| netstat | 网络状态 |
| tasklist | 进程列表 |

### 项目结构

```
OCAF/
├── core/
│   ├── ocaf_llm.py       # 带 LLM 集成的 OCAF 核心框架
│   ├── ocaf.py           # 基础 OCAF CLI
│   ├── deploy_skills.py  # 部署脚本
│   └── skills_registry/  # 生成的 Skills
│       └── pending/      # 未验证的 Skills
├── tools.txt             # 要生成的 CLI 工具列表
└── README.md
```

### 环境要求

- Python 3.10+
- typer
- rich
- requests
- MiniMax API Key（可选，用于 LLM 生成）

### 许可证

MIT License
