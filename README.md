<div align="center">

# 🦞 AgentDeck-CLI

**Lightweight Terminal AI Agent Session Manager**
**轻量级终端AI Agent会话管理器**

[English](#english) · [简体中文](#简体中文) · [繁體中文](#繁體中文)

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen.svg)](CONTRIBUTING.md)

<p>
<img src="https://img.shields.io/badge/CLI-Terminal-911?style=flat-square&logo=gnu-bash&logoColor=white" />
<img src="https://img.shields.io/badge/Agent-Claude_Code-911?style=flat-square" />
<img src="https://img.shields.io/badge/Agent-Codex-911?style=flat-square" />
<img src="https://img.shields.io/badge/Agent-Aider-911?style=flat-square" />
<img src="https://img.shields.io/badge/Agent-Cursor-911?style=flat-square" />
<img src="https://img.shields.io/badge/Zero_Dependency_Core-911?style=flat-square&color=success" />
</p>

</div>

---

<a id="english"></a>

## 🎉 About AgentDeck-CLI

**AgentDeck-CLI** is a lightweight, zero-core-dependency terminal tool for managing multiple AI coding agent sessions from a single TUI dashboard. Inspired by the growing ecosystem of AI coding assistants (Claude Code, Codex, Aider, Cursor, etc.), AgentDeck-CLI solves the real pain point of **managing multiple concurrent AI agent sessions** without juggling multiple terminal windows.

### 💡 Why AgentDeck-CLI?

- **🤯 The Problem**: Developers running Claude Code, Aider, and Codex simultaneously end up with 10+ terminal tabs, losing track of which agent is working on what.
- **✅ The Solution**: A unified TUI dashboard that creates, monitors, starts, stops, and organizes all your AI agent sessions in one place.
- **🚀 The Difference**: Pure Python (stdlib + rich only), cross-platform, persistent session storage, and extensible agent registry.

---

## ✨ Core Features

- 🎯 **Multi-Agent Management** — Create, start, stop, and manage sessions for **8+ AI agents** (Claude Code, Codex, Aider, Cursor, Copilot CLI, ChatGPT CLI, Gemini CLI, Custom)
- 📊 **Real-time TUI Dashboard** — Beautiful Rich-powered terminal UI with live session status, uptime tracking, and PID monitoring
- 🔍 **Agent Detection** — Automatically detect which AI agents are installed on your system
- 💾 **Session Persistence** — All sessions are persisted to `~/.agentdeck/` and survive terminal restarts
- 📈 **Statistics & Analytics** — Aggregate stats showing session distribution by agent type, status breakdown, and more
- 🏷️ **Status Filtering** — Filter sessions by status (running, completed, failed, terminated)
- 📤 **JSON Export** — Export all session data to structured JSON for reporting or integration
- ⌨️ **Full CLI + TUI** — Use interactively via the TUI dashboard or script with powerful CLI subcommands
- 🌍 **Cross-Platform** — Works on Linux, macOS, and Windows
- 🪶 **Lightweight** — Only requires `rich` as an external dependency; core logic uses Python stdlib

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+** installed
- **pip** package manager
- At least one AI agent installed (Claude Code, Aider, etc.)

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/AgentDeck-CLI.git
cd AgentDeck-CLI

# Install (rich is the only dependency)
pip install -e .
```

### Launch

```bash
# Launch interactive TUI dashboard
agentdeck

# Or use CLI commands directly
agentdeck list
agentdeck new -t aider -n "My Aider Session" --dir ./my-project
agentdeck start <session-id>
agentdeck stop <session-id>
agentdeck stats
```

---

## 📖 Detailed Usage Guide

### Interactive TUI Dashboard

Launch `agentdeck` without arguments to enter the interactive dashboard:

| Key | Action |
|-----|--------|
| `n` | Create new session |
| `k` | Kill running session |
| `x` | Remove session |
| `i` | Show session details |
| `f` | Filter by status |
| `r` | Refresh sessions |
| `a` | Detect available agents |
| `e` | Export to JSON |
| `h` | Show help |
| `q` | Quit |

### CLI Subcommands

```bash
# List all sessions
agentdeck list

# Create a new session
agentdeck new -t claude-code -n "Claude Session" --dir ./project --start

# Start/Stop/Kill a session
agentdeck start <session-id>
agentdeck stop <session-id>
agentdeck kill <session-id>

# Show session info
agentdeck info <session-id>

# Remove a session
agentdeck remove <session-id>

# Detect available agents
agentdeck detect

# Show statistics
agentdeck stats

# Export sessions
agentdeck export

# Version info
agentdeck version
```

### Supported Agents

| Agent | Type | Icon |
|-------|------|------|
| Claude Code | `claude-code` | 🟣 |
| OpenAI Codex CLI | `codex` | 🟢 |
| Cursor | `cursor` | 🟡 |
| Aider | `aider` | 🔵 |
| GitHub Copilot CLI | `copilot` | ⬛ |
| ChatGPT CLI | `chatgpt-cli` | 🟠 |
| Gemini CLI | `gemini-cli` | 💎 |
| Custom | `custom` | ⚙️ |

---

## 💡 Design Philosophy & Roadmap

### Design Philosophy

1. **Simplicity First** — Minimal dependencies, clear code structure, intuitive UX
2. **Extensibility** — Easy to add new agent types via the registry system
3. **Persistence** — Sessions survive terminal restarts via JSON storage
4. **Cross-Platform** — Works identically on Linux, macOS, and Windows

### Roadmap

- [ ] 🔲 **Split-pane terminal** — View multiple agent outputs simultaneously
- [ ] 🔲 **Session recording** — Record and replay agent session I/O
- [ ] 🔲 **Cost tracking** — Track token usage and API costs per session
- [ ] 🔲 **Agent communication** — Enable inter-agent message passing
- [ ] 🔲 **Plugin system** — Community plugins for custom agent integrations
- [ ] 🔲 **Web dashboard** — Optional web UI for remote monitoring
- [ ] 🔲 **CI/CD integration** — GitHub Actions / GitLab CI support

---

## 📦 Packaging & Deployment

### As a Python Package

```bash
# Build
python -m build

# Install from wheel
pip install dist/agentdeck_cli-1.0.0-py3-none-any.whl
```

### As a Standalone Script

```bash
# Run directly without installation
PYTHONPATH=src python agentdeck.py
```

### Configuration

Configuration is stored at `~/.agentdeck/config.json`:

```json
{
  "default_agent": "claude-code",
  "auto_start": false,
  "max_sessions": 50,
  "session_timeout": 3600
}
```

---

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

**Quick start:**
1. Fork the repository
2. Create a feature branch
3. Make changes with tests
4. Submit a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Made with 🦞 by AgentDeck Team**

</div>

---

<a id="简体中文"></a>

## 🎉 项目介绍

**AgentDeck-CLI** 是一款轻量级、零核心依赖的终端工具，用于在单个TUI仪表盘中管理多个AI编程Agent会话。灵感来源于AI编程助手生态的爆发式增长（Claude Code、Codex、Aider、Cursor等），AgentDeck-CLI 解决了**同时管理多个并发AI Agent会话**的真实痛点。

### 💡 为什么需要AgentDeck-CLI？

- **🤯 痛点**：开发者同时运行Claude Code、Aider和Codex时，需要打开10+个终端标签页，难以追踪每个Agent的工作状态
- **✅ 方案**：统一的TUI仪表盘，在一个界面中创建、监控、启停和组织所有AI Agent会话
- **🚀 差异化**：纯Python实现（仅依赖stdlib + rich），跨平台，会话持久化存储，可扩展的Agent注册表

---

## ✨ 核心特性

- 🎯 **多Agent管理** — 创建、启动、停止和管理**8+种AI Agent**的会话（Claude Code、Codex、Aider、Cursor、Copilot CLI、ChatGPT CLI、Gemini CLI、自定义）
- 📊 **实时TUI仪表盘** — Rich驱动的精美终端UI，实时显示会话状态、运行时间和PID监控
- 🔍 **Agent自动检测** — 自动检测系统中已安装的AI Agent
- 💾 **会话持久化** — 所有会话持久化存储到`~/.agentdeck/`，终端重启后依然保留
- 📈 **统计分析** — 聚合统计，展示按Agent类型分布、状态分布等数据
- 🏷️ **状态过滤** — 按状态过滤会话（运行中、已完成、失败、已终止）
- 📤 **JSON导出** — 将所有会话数据导出为结构化JSON，便于报告或集成
- ⌨️ **完整CLI + TUI** — 通过TUI仪表盘交互使用，或通过强大的CLI子命令脚本化操作
- 🌍 **跨平台** — 支持Linux、macOS和Windows
- 🪶 **轻量级** — 仅需`rich`作为外部依赖，核心逻辑使用Python标准库

---

## 🚀 快速开始

### 环境要求

- **Python 3.8+**
- **pip** 包管理器
- 至少安装一个AI Agent（Claude Code、Aider等）

### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/AgentDeck-CLI.git
cd AgentDeck-CLI

# 安装（rich是唯一依赖）
pip install -e .
```

### 启动

```bash
# 启动交互式TUI仪表盘
agentdeck

# 或直接使用CLI命令
agentdeck list
agentdeck new -t aider -n "我的Aider会话" --dir ./my-project
agentdeck start <session-id>
agentdeck stop <session-id>
agentdeck stats
```

---

## 📖 详细使用指南

### 交互式TUI仪表盘

不带参数运行 `agentdeck` 进入交互式仪表盘：

| 按键 | 操作 |
|------|------|
| `n` | 创建新会话 |
| `k` | 终止运行中的会话 |
| `x` | 删除会话 |
| `i` | 查看会话详情 |
| `f` | 按状态过滤 |
| `r` | 刷新会话列表 |
| `a` | 检测可用Agent |
| `e` | 导出为JSON |
| `h` | 显示帮助 |
| `q` | 退出 |

### CLI子命令

```bash
# 列出所有会话
agentdeck list

# 创建新会话
agentdeck new -t claude-code -n "Claude会话" --dir ./project --start

# 启动/停止/强制终止会话
agentdeck start <session-id>
agentdeck stop <session-id>
agentdeck kill <session-id>

# 查看会话信息
agentdeck info <session-id>

# 删除会话
agentdeck remove <session-id>

# 检测可用Agent
agentdeck detect

# 查看统计
agentdeck stats

# 导出会话
agentdeck export

# 版本信息
agentdeck version
```

### 支持的Agent

| Agent | 类型标识 | 图标 |
|-------|----------|------|
| Claude Code | `claude-code` | 🟣 |
| OpenAI Codex CLI | `codex` | 🟢 |
| Cursor | `cursor` | 🟡 |
| Aider | `aider` | 🔵 |
| GitHub Copilot CLI | `copilot` | ⬛ |
| ChatGPT CLI | `chatgpt-cli` | 🟠 |
| Gemini CLI | `gemini-cli` | 💎 |
| 自定义 | `custom` | ⚙️ |

---

## 💡 设计思路与迭代规划

### 设计理念

1. **简洁优先** — 最少依赖、清晰代码结构、直觉化用户体验
2. **可扩展性** — 通过注册表系统轻松添加新的Agent类型
3. **持久化** — 通过JSON存储实现会话的终端重启后恢复
4. **跨平台** — 在Linux、macOS和Windows上表现一致

### 迭代规划

- [ ] 🔲 **分屏终端** — 同时查看多个Agent的输出
- [ ] 🔲 **会话录制** — 录制和回放Agent会话的I/O
- [ ] 🔲 **成本追踪** — 跟踪每个会话的Token使用量和API成本
- [ ] 🔲 **Agent通信** — 实现Agent间消息传递
- [ ] 🔲 **插件系统** — 社区插件支持自定义Agent集成
- [ ] 🔲 **Web仪表盘** — 可选的Web UI用于远程监控
- [ ] 🔲 **CI/CD集成** — GitHub Actions / GitLab CI支持

---

## 📦 打包与部署

### 作为Python包

```bash
# 构建
python -m build

# 从wheel安装
pip install dist/agentdeck_cli-1.0.0-py3-none-any.whl
```

### 作为独立脚本

```bash
# 无需安装直接运行
PYTHONPATH=src python agentdeck.py
```

### 配置

配置文件存储在 `~/.agentdeck/config.json`：

```json
{
  "default_agent": "claude-code",
  "auto_start": false,
  "max_sessions": 50,
  "session_timeout": 3600
}
```

---

## 🤝 贡献指南

欢迎贡献！请参阅 [CONTRIBUTING.md](CONTRIBUTING.md) 了解指南。

**快速开始：**
1. Fork仓库
2. 创建功能分支
3. 编写代码和测试
4. 提交Pull Request

---

## 📄 开源协议

本项目基于 **MIT协议** 开源 — 详见 [LICENSE](LICENSE) 文件。

---

<div align="center">

**🦞 AgentDeck Team 用心打造**

</div>

---

<a id="繁體中文"></a>

## 🎉 專案介紹

**AgentDeck-CLI** 是一款輕量級、零核心依賴的終端工具，用於在單個TUI儀表盤中管理多個AI程式設計Agent會話。靈感來源於AI程式設計助手生態的爆發式增長（Claude Code、Codex、Aider、Cursor等），AgentDeck-CLI 解決了**同時管理多個並發AI Agent會話**的真實痛點。

### 💡 為什麼需要AgentDeck-CLI？

- **🤯 痛點**：開發者同時運行Claude Code、Aider和Codex時，需要開啟10+個終端標籤頁，難以追蹤每個Agent的工作狀態
- **✅ 方案**：統一的TUI儀表盤，在一個介面中建立、監控、啟停和組織所有AI Agent會話
- **🚀 差異化**：純Python實現（僅依賴stdlib + rich），跨平台，會話持久化存儲，可擴展的Agent註冊表

---

## ✨ 核心特性

- 🎯 **多Agent管理** — 建立、啟動、停止和管理**8+種AI Agent**的會話
- 📊 **即時TUI儀表盤** — Rich驅動的精美終端UI，即時顯示會話狀態、運行時間和PID監控
- 🔍 **Agent自動偵測** — 自動偵測系統中已安裝的AI Agent
- 💾 **會話持久化** — 所有會話持久化存儲到`~/.agentdeck/`，終端重啟後依然保留
- 📈 **統計分析** — 聚合統計，展示按Agent類型分佈、狀態分佈等數據
- 🏷️ **狀態過濾** — 按狀態過濾會話
- 📤 **JSON匯出** — 將所有會話資料匯出為結構化JSON
- ⌨️ **完整CLI + TUI** — 透過TUI儀表盤互動使用，或透過強大的CLI子命令腳本化操作
- 🌍 **跨平台** — 支援Linux、macOS和Windows
- 🪶 **輕量級** — 僅需`rich`作為外部依賴

---

## 🚀 快速開始

### 環境要求

- **Python 3.8+**
- **pip** 套件管理器
- 至少安裝一個AI Agent

### 安裝

```bash
# 複製倉庫
git clone https://github.com/gitstq/AgentDeck-CLI.git
cd AgentDeck-CLI

# 安裝（rich是唯一依賴）
pip install -e .
```

### 啟動

```bash
# 啟動互動式TUI儀表盤
agentdeck

# 或直接使用CLI命令
agentdeck list
agentdeck new -t aider -n "我的Aider會話" --dir ./my-project
agentdeck start <session-id>
agentdeck stop <session-id>
agentdeck stats
```

---

## 📖 詳細使用指南

### 互動式TUI儀表盤

不帶參數運行 `agentdeck` 進入互動式儀表盤：

| 按鍵 | 操作 |
|------|------|
| `n` | 建立新會話 |
| `k` | 終止運行中的會話 |
| `x` | 刪除會話 |
| `i` | 查看會話詳情 |
| `f` | 按狀態過濾 |
| `r` | 重新整理會話列表 |
| `a` | 偵測可用Agent |
| `e` | 匯出為JSON |
| `h` | 顯示說明 |
| `q` | 退出 |

### CLI子命令

```bash
# 列出所有會話
agentdeck list

# 建立新會話
agentdeck new -t claude-code -n "Claude會話" --dir ./project --start

# 啟動/停止/強制終止會話
agentdeck start <session-id>
agentdeck stop <session-id>
agentdeck kill <session-id>

# 查看會話資訊
agentdeck info <session-id>

# 刪除會話
agentdeck remove <session-id>

# 偵測可用Agent
agentdeck detect

# 查看統計
agentdeck stats

# 匯出會話
agentdeck export
```

### 支援的Agent

| Agent | 類型標識 | 圖示 |
|-------|----------|------|
| Claude Code | `claude-code` | 🟣 |
| OpenAI Codex CLI | `codex` | 🟢 |
| Cursor | `cursor` | 🟡 |
| Aider | `aider` | 🔵 |
| GitHub Copilot CLI | `copilot` | ⬛ |
| ChatGPT CLI | `chatgpt-cli` | 🟠 |
| Gemini CLI | `gemini-cli` | 💎 |
| 自訂 | `custom` | ⚙️ |

---

## 💡 設計思路與迭代規劃

### 設計理念

1. **簡潔優先** — 最少依賴、清晰程式碼結構、直覺化使用者體驗
2. **可擴展性** — 透過註冊表系統輕鬆新增Agent類型
3. **持久化** — 透過JSON存儲實現會話的終端重啟後恢復
4. **跨平台** — 在Linux、macOS和Windows上表現一致

### 迭代規劃

- [ ] 🔲 **分屏終端** — 同時查看多個Agent的輸出
- [ ] 🔲 **會話錄製** — 錄製和回放Agent會話的I/O
- [ ] 🔲 **成本追蹤** — 追蹤每個會話的Token使用量和API成本
- [ ] 🔲 **Agent通信** — 實現Agent間訊息傳遞
- [ ] 🔲 **外掛系統** — 社群外掛支援自訂Agent整合
- [ ] 🔲 **Web儀表盤** — 可選的Web UI用於遠端監控
- [ ] 🔲 **CI/CD整合** — GitHub Actions / GitLab CI支援

---

## 📦 打包與部署

### 作為Python套件

```bash
# 建構
python -m build

# 從wheel安裝
pip install dist/agentdeck_cli-1.0.0-py3-none-any.whl
```

### 作為獨立腳本

```bash
# 無需安裝直接運行
PYTHONPATH=src python agentdeck.py
```

### 配置

配置檔案存儲在 `~/.agentdeck/config.json`：

```json
{
  "default_agent": "claude-code",
  "auto_start": false,
  "max_sessions": 50,
  "session_timeout": 3600
}
```

---

## 🤝 貢獻指南

歡迎貢獻！請參閱 [CONTRIBUTING.md](CONTRIBUTING.md) 了解指南。

---

## 📄 開源協議

本專案基於 **MIT協議** 開源 — 詳見 [LICENSE](LICENSE) 檔案。

---

<div align="center">

**🦞 AgentDeck Team 用心打造**

</div>
