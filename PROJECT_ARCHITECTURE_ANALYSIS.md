# Browser-Use WebUI 项目架构与技术实现分析文档

> **项目地址**: https://github.com/browser-use/web-ui  
> **版本**: browser-use==0.1.48  
> **分析日期**: 2026-06-04  
> **用途**: 全面分析项目组织架构、技术栈、核心模块实现逻辑，为后续改造重构提供完整依赖视图。

---

## 目录

1. [项目概述](#1-项目概述)
2. [技术栈总览](#2-技术栈总览)
3. [项目目录结构](#3-项目目录结构)
4. [架构设计](#4-架构设计)
5. [核心模块详解](#5-核心模块详解)
   - [5.1 入口层 (webui.py)](#51-入口层-webuipy)
   - [5.2 WebUI 展示层 (src/webui/)](#52-webui-展示层)
   - [5.3 WebUI Manager (核心状态管理)](#53-webui-manager-核心状态管理)
   - [5.4 组件层 (src/webui/components/)](#54-组件层)
   - [5.5 Agent 层 (src/agent/)](#55-agent-层)
   - [5.6 Browser 层 (src/browser/)](#56-browser-层)
   - [5.7 Controller 层 (src/controller/)](#57-controller-层)
   - [5.8 工具层 (src/utils/)](#58-工具层)
6. [数据流与事件流](#6-数据流与事件流)
7. [LLM Provider 体系](#7-llm-provider-体系)
8. [MCP (Model Context Protocol) 集成](#8-mcp-model-context-protocol-集成)
9. [Deep Research Agent 工作流](#9-deep-research-agent-工作流)
10. [Docker 部署架构](#10-docker-部署架构)
11. [CI/CD 流程](#11-cicd-流程)
12. [依赖关系图](#12-依赖关系图)
13. [改造建议与关键依赖点](#13-改造建议与关键依赖点)

---

## 1. 项目概述

Browser-Use WebUI 是一个为 [browser-use](https://github.com/browser-use/browser-use) 库提供 **Gradio 图形化交互界面** 的 Web 应用。browser-use 是一个基于 Playwright 的 AI Agent 浏览器自动化框架，本项目封装其功能，使普通用户也能通过 Web UI 操控 AI Agent 执行浏览器自动化任务。

**核心价值**:
- 将 browser-use 的命令行使用方式转变为可视化 Web UI
- 支持 15+ 种 LLM Provider 的统一接入
- 提供持久化浏览器会话，避免重复登录
- 支持使用用户自己的浏览器实例（带 Cookie/登录态）
- 提供 Docker 一键部署与 VNC 远程桌面监控
- 创新性地实现了一个基于 LangGraph 的 Deep Research（深度研究）Agent

---

## 2. 技术栈总览

| 层级 | 技术 | 版本 | 用途 |
|------|------|------|------|
| **Python 运行时** | Python 3.11 | 3.11 | 基础运行环境 |
| **Web 框架** | Gradio | 5.27.0 | Web UI 构建 |
| **浏览器自动化** | browser-use | 0.1.48 | Agent 核心框架 |
| **浏览器引擎** | Playwright | (browser-use 依赖) | 浏览器底层控制 |
| **LLM 框架** | LangChain | (系列包) | LLM 统一抽象层 |
| **工作流引擎** | LangGraph | 0.3.34 | Deep Research 状态机 |
| **LLM Providers** | langchain-openai, langchain-anthropic, langchain-google-genai, langchain-mistralai, langchain-ollama, langchain-ibm | 各版本 | 多模型支持 |
| **MCP 协议** | langchain_mcp_adapters | 0.0.9 | MCP 服务端工具集成 |
| **内容提取** | MainContentExtractor | 0.0.4 | 网页正文提取 |
| **剪贴板** | pyperclip | 1.9.0 | 剪贴板操作 |
| **JSON 修复** | json-repair | latest | 修复 LLM 输出的畸形 JSON |
| **容器化** | Docker + supervisord | - | 部署与进程管理 |
| **远程桌面** | noVNC + x11vnc + Xvfb | - | 浏览器画面远程查看 |
| **CI/CD** | GitHub Actions | - | 自动构建多架构 Docker 镜像 |

---

## 3. 项目目录结构

```
web-ui/
├── webui.py                          # 应用入口
├── requirements.txt                  # Python 依赖
├── Dockerfile                        # Docker 镜像构建
├── docker-compose.yml                # Docker 编排
├── supervisord.conf                  # 容器内多进程管理
├── .env.example                      # 环境变量模板
├── .env                              # 本地环境配置
│
├── src/                              # 核心源码
│   ├── __init__.py                   # src 包声明
│   ├── agent/                        # Agent 实现层
│   │   ├── __init__.py
│   │   ├── browser_use/
│   │   │   └── browser_use_agent.py  # BrowserUseAgent 扩展
│   │   └── deep_research/
│   │       └── deep_research_agent.py # DeepResearchAgent (LangGraph)
│   │
│   ├── browser/                      # 浏览器扩展层
│   │   ├── __init__.py
│   │   ├── custom_browser.py         # 自定义浏览器启动逻辑
│   │   └── custom_context.py         # 自定义浏览器上下文
│   │
│   ├── controller/                   # 控制器层
│   │   ├── __init__.py
│   │   └── custom_controller.py      # 自定义动作注册 + MCP 集成
│   │
│   ├── utils/                        # 工具与配置
│   │   ├── __init__.py
│   │   ├── config.py                 # Provider 名称和模型配置
│   │   ├── llm_provider.py           # LLM 工厂函数 (核心模块)
│   │   ├── mcp_client.py             # MCP 客户端 & Schema 转换
│   │   └── utils.py                  # 通用工具函数
│   │
│   └── webui/                        # WebUI 展示层
│       ├── __init__.py
│       ├── interface.py              # UI 布局组装入口
│       ├── webui_manager.py          # 全局状态管理器
│       └── components/               # UI 组件模块
│           ├── __init__.py
│           ├── agent_settings_tab.py          # Agent 设置页
│           ├── browser_settings_tab.py        # 浏览器设置页
│           ├── browser_use_agent_tab.py       # 主运行页 (核心)
│           ├── deep_research_agent_tab.py     # 深度研究页
│           └── load_save_config_tab.py        # 配置加载/保存页
│
├── tests/                            # 测试文件
│   ├── test_agents.py                # Agent 集成测试
│   ├── test_controller.py            # 控制器 & MCP 测试
│   ├── test_llm_api.py               # LLM Provider 测试
│   └── test_playwright.py            # 浏览器连接测试
│
├── assets/                           # 静态资源
├── tmp/                              # 运行时临时文件
│   ├── agent_history/                # Agent 历史记录
│   ├── downloads/                    # 浏览器下载
│   └── webui_settings/               # UI 设置持久化
│
└── .github/workflows/                # CI/CD
    └── build.yml                     # Docker 多架构构建
```

---

## 4. 架构设计

### 4.1 分层架构

```
┌─────────────────────────────────────────────┐
│                  webui.py                   │  ← 应用入口
│          (argparse + Gradio 启动)           │
├─────────────────────────────────────────────┤
│        src/webui/ (UI 展示层)               │
│  ┌─────────────────────────────────────┐    │
│  │  interface.py - 布局组装            │    │
│  │  webui_manager.py - 全局状态管理    │    │
│  │  components/*.py - 各 Tab 页面      │    │
│  └─────────────────────────────────────┘    │
├─────────────────────────────────────────────┤
│        src/agent/ (Agent 业务逻辑层)        │
│  ┌──────────────────────────────────────┐   │
│  │  BrowserUseAgent - 浏览器操作 Agent  │   │
│  │  DeepResearchAgent - 深度研究 Agent  │   │
│  └──────────────────────────────────────┘   │
├─────────────────────────────────────────────┤
│        src/ (基础设施层)                    │
│  ┌──────────┬──────────┬──────────────┐    │
│  │ browser/ │controller│   utils/      │    │
│  │ 自定义   │ 动作注册 │ LLM工厂/配置  │    │
│  │ 浏览器   │ MCP集成  │ MCP客户端     │    │
│  └──────────┴──────────┴──────────────┘    │
├─────────────────────────────────────────────┤
│      外部依赖                                │
│  ┌──────────┬──────────┬──────────────┐    │
│  │browser-use│LangChain│  Playwright  │    │
│  │ (Agent)   │ (LLM)   │  (Browser)   │    │
│  └──────────┴──────────┴──────────────┘    │
└─────────────────────────────────────────────┘
```

### 4.2 核心设计模式

| 模式 | 应用位置 | 说明 |
|------|----------|------|
| **单例管理器** | `WebuiManager` | 全局持有 Agent/Browser/Controller 实例，贯穿整个 UI 生命周期 |
| **工厂模式** | `llm_provider.get_llm_model()` | 根据 provider 字符串创建对应的 LLM 实例 |
| **观察者模式** | `step_callback` / `done_callback` | Agent 执行步骤时回调 UI 更新函数 |
| **策略模式** | `ToolCallingMethod` | 根据模型能力选择 function_calling/json_mode/raw 等工具调用方式 |
| **状态机** | `DeepResearchAgent` (LangGraph) | 规划→执行→综合 的多阶段研究工作流 |
| **适配器模式** | `DeepSeekR1ChatOpenAI` / `DeepSeekR1ChatOllama` | 适配 DeepSeek R1 的 reasoning_content 输出格式 |

---

## 5. 核心模块详解

### 5.1 入口层 (webui.py)

**文件**: `webui.py` (20 行)

```python
from dotenv import load_dotenv
load_dotenv()  # ← 最先加载环境变量
import argparse
from src.webui.interface import theme_map, create_ui

def main():
    parser = argparse.ArgumentParser(...)
    parser.add_argument("--ip", default="127.0.0.1")
    parser.add_argument("--port", default=7788)
    parser.add_argument("--theme", default="Ocean", choices=theme_map.keys())
    args = parser.parse_args()

    demo = create_ui(theme_name=args.theme)
    demo.queue().launch(server_name=args.ip, server_port=args.port)
```

**关键逻辑**:
1. `load_dotenv()` 必须在最顶部，确保后续所有模块读取环境变量时 `.env` 已加载
2. 支持 8 种 Gradio 内置主题（Default/Soft/Monochrome/Glass/Origin/Citrus/Ocean/Base）
3. `demo.queue()` 启用请求队列（默认 concurrency=1），保证 Agent 任务串行执行
4. 默认端口 7788，与 Docker 暴露端口一致

---

### 5.2 WebUI 展示层

#### 5.2.1 interface.py - UI 布局组装

**文件**: `src/webui/interface.py` (96 行)

**核心逻辑**:

```python
def create_ui(theme_name="Ocean"):
    # 1. CSS 注入 - 响应式布局 70vw 宽度
    css = """
    .gradio-container {
        width: 70vw !important;
        max-width: 70% !important;
        ...
    }
    """

    # 2. JS 注入 - 强制暗色模式
    js_func = """
    function refresh() {
        const url = new URL(window.location);
        if (url.searchParams.get('__theme') !== 'dark') {
            url.searchParams.set('__theme', 'dark');
            window.location.href = url.href;
        }
    }
    """

    # 3. 单例 WebuiManager 创建
    ui_manager = WebuiManager()

    # 4. 页面组装 (Tabs 结构)
    with gr.Blocks(...) as demo:
        # 标题栏
        with gr.Tabs() as tabs:
            Tab 1: "⚙️ Agent Settings"    → create_agent_settings_tab()
            Tab 2: "🌐 Browser Settings"   → create_browser_settings_tab()
            Tab 3: "🤖 Run Agent"          → create_browser_use_agent_tab()
            Tab 4: "🎁 Agent Marketplace"  → Deep Research (子 Tab)
            Tab 5: "📁 Load & Save Config" → create_load_save_config_tab()

    return demo
```

**设计要点**:
- **单例 WebuiManager**: 在 `create_ui()` 中只创建一次，所有 Tab 共享同一个 Manager 实例，实现跨 Tab 状态共享
- **组件 ID 命名规范**: `{tab_name}.{component_name}` 格式，如 `agent_settings.llm_provider`，用于跨 Tab 引用
- **暗色模式默认**: 通过 JS 注入在页面加载时强制设置 `__theme=dark`

---

### 5.3 WebUI Manager (核心状态管理)

**文件**: `src/webui/webui_manager.py` (123 行)

这是整个项目的 **中枢神经系统**，负责管理所有全局状态。

#### 5.3.1 数据结构

```python
class WebuiManager:
    def __init__(self):
        # 组件注册表 - UI 组件的双向映射
        self.id_to_component: dict[str, Component] = {}    # "agent_settings.llm_provider" → Component对象
        self.component_to_id: dict[Component, str] = {}    # Component对象 → "agent_settings.llm_provider"

        # Browser Use Agent 状态 (init_browser_use_agent 初始化)
        self.bu_agent: Optional[Agent] = None              # Agent 实例
        self.bu_browser: Optional[CustomBrowser] = None    # 浏览器实例
        self.bu_browser_context: Optional[CustomBrowserContext] = None  # 浏览器上下文
        self.bu_controller: Optional[CustomController] = None  # 控制器
        self.bu_chat_history: List[Dict] = []              # 对话历史
        self.bu_response_event: Optional[asyncio.Event] = None  # 用户协助同步事件
        self.bu_user_help_response: Optional[str] = None   # 用户协助回复
        self.bu_current_task: Optional[asyncio.Task] = None # 当前运行的异步任务
        self.bu_agent_task_id: Optional[str] = None        # 任务UUID

        # Deep Research Agent 状态 (init_deep_research_agent 初始化)
        self.dr_agent: Optional[DeepResearchAgent] = None
        self.dr_current_task = None
        self.dr_agent_task_id: Optional[str] = None
        self.dr_save_dir: Optional[str] = None

        # 配置持久化
        self.settings_save_dir = "./tmp/webui_settings"
```

#### 5.3.2 核心方法

| 方法 | 功能 | 说明 |
|------|------|------|
| `init_browser_use_agent()` | 初始化 BU Agent 所有状态变量为 None | 确保干净的起始状态 |
| `init_deep_research_agent()` | 初始化 DR Agent 状态变量 | 同上 |
| `add_components(tab_name, dict)` | 注册 UI 组件到双向映射表 | 添加 `{tab}.{name}` 前缀 |
| `get_component_by_id(comp_id)` | 通过 ID 获取组件对象 | 跨 Tab 访问组件的核心方法 |
| `get_id_by_component(comp)` | 通过组件对象获取 ID | |
| `save_config(components)` | 保存当前所有组件值到 JSON | 导出时间戳命名的配置文件 |
| `load_config(config_path)` | 从 JSON 文件恢复组件值 | 使用 generator 逐步 yield 更新 |

#### 5.3.3 load_config 的特殊处理

```python
def load_config(self, config_path: str):
    # generator 模式 - 支持逐步 yield
    for comp_id, comp_val in ui_settings.items():
        # ...
        if comp_id == "agent_settings.planner_llm_provider":
            yield update_components  # 先 yield provider
            time.sleep(0.1)         # 等待 Gradio 回调触发 model 下拉刷新

    # 最后 yield 状态更新
    yield update_components
```

**设计考量**: 加载 Planner Provider 时先 yield，让 `llm_provider.change` 事件触发 model 下拉框更新，`time.sleep(0.1)` 给 Gradio 时间完成回调，然后再设置 model 值。这是一个 **事件驱动的配置恢复策略**。

---

### 5.4 组件层 (src/webui/components/)

#### 5.4.1 agent_settings_tab.py (Agent 设置 Tab)

**包含的配置项**:

| 配置分类 | 组件 | 说明 |
|----------|------|------|
| 系统提示 | `override_system_prompt` / `extend_system_prompt` | 覆盖/扩展 Agent 的 System Prompt |
| MCP 配置 | `mcp_json_file` / `mcp_server_config` | MCP 服务器 JSON 配置文件上传 & 内容展示 |
| LLM 配置 | `llm_provider` / `llm_model_name` / `llm_temperature` / `use_vision` / `ollama_num_ctx` / `llm_base_url` / `llm_api_key` | 主 LLM 的完整配置 |
| Planner LLM | `planner_llm_provider` / `planner_llm_model_name` / `planner_llm_temperature` / `planner_use_vision` / `planner_ollama_num_ctx` / `planner_llm_base_url` / `planner_llm_api_key` | 规划器 LLM 的独立配置 |
| 执行参数 | `max_steps` / `max_actions` / `max_input_tokens` / `tool_calling_method` | Agent 执行控制参数 |

**动态联动逻辑**:

```python
# Provider 切换 → 更新 Model 下拉框
llm_provider.change(
    lambda provider: update_model_dropdown(provider),
    inputs=[llm_provider],
    outputs=[llm_model_name]
)

# Ollama Provider → 显示 context 长度滑块
llm_provider.change(
    lambda x: gr.update(visible=x == "ollama"),
    inputs=llm_provider,
    outputs=ollama_num_ctx
)

# MCP 文件上传 → 解析并显示配置内容
mcp_json_file.change(update_wrapper, ...)
```

**MCP 文件更新的特殊逻辑**:
```python
async def update_mcp_server(mcp_file, webui_manager):
    # 如果已有 controller，关闭旧的 MCP 客户端
    if webui_manager.bu_controller:
        await webui_manager.bu_controller.close_mcp_client()
        webui_manager.bu_controller = None
    # 读取并验证 JSON 文件
    # 返回解析后的配置和 visible=True
```

#### 5.4.2 browser_settings_tab.py (浏览器设置 Tab)

**配置项**:

| 配置 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `browser_binary_path` | Textbox | "" | 浏览器可执行文件路径 |
| `browser_user_data_dir` | Textbox | "" | 浏览器用户数据目录 |
| `use_own_browser` | Checkbox | False | 使用已有浏览器实例 |
| `keep_browser_open` | Checkbox | True | 任务间保持浏览器打开 |
| `headless` | Checkbox | False | 无头模式 |
| `disable_security` | Checkbox | False | 禁用浏览器安全策略 |
| `window_w` / `window_h` | Number | 1280×1100 | 浏览器窗口尺寸 |
| `cdp_url` | Textbox | None | Chrome DevTools Protocol URL |
| `wss_url` | Textbox | None | WebSocket URL（远程浏览器） |
| `save_recording_path` | Textbox | "" | 录屏保存路径 |
| `save_trace_path` | Textbox | "" | Trace 保存路径 |
| `save_agent_history_path` | Textbox | "./tmp/agent_history" | Agent 历史保存路径 |
| `save_download_path` | Textbox | "./tmp/downloads" | 下载文件保存路径 |

**安全联动**: 修改 `headless`/`keep_browser_open`/`disable_security`/`use_own_browser` 时自动关闭当前浏览器上下文和浏览器实例。

#### 5.4.3 browser_use_agent_tab.py (核心运行 Tab)

这是整个项目 **最复杂的模块**（1081 行），包含 Agent 的完整执行生命周期。

##### 核心函数调用链

```
用户点击 "Submit Task"
  → handle_submit()
    → 检查是否在等待用户协助 (bu_response_event)
    → 检查是否已有任务在运行 (bu_current_task)
    → run_agent_task() [异步生成器]

run_agent_task() 生命周期:
  1. GET SETTINGS    - 从 agent_settings 和 browser_settings Tab 读取配置
  2. UI LOCK         - 禁用输入，启用 Stop/Pause 按钮
  3. INIT LLM        - 调用 _initialize_llm() 创建主 LLM 和 Planner LLM
  4. INIT CONTROLLER - 创建 CustomController（含 ask_assistant_callback）
  5. INIT BROWSER    - 创建/复用 CustomBrowser 和 BrowserContext
  6. INIT AGENT      - 创建/更新 BrowserUseAgent 实例
  7. RUN LOOP        - 创建 asyncio.Task，轮询状态并流式更新 UI
  8. FINALIZE        - 保存历史、生成 GIF、关闭资源、恢复 UI

轮询循环 (while not agent_task.done()):
  ├─ 检测 pause 状态 → 暂停 UI 更新，等待恢复
  ├─ 检测 stop 状态  → 取消任务，退出循环
  ├─ 检测 ask_for_assistant → 启用用户输入等待回复
  ├─ 更新 Chatbot  → 增量渲染对话历史
  └─ 更新 Browser View → 在 Headless 模式下截图展示
```

##### 关键实现细节

**1. Agent 回调注册**:
```python
# step_callback - 每步执行后调用
async def step_callback_wrapper(state, output, step_num):
    await _handle_new_step(webui_manager, state, output, step_num)

# done_callback - Agent 完成时调用
def done_callback_wrapper(history):
    _handle_done(webui_manager, history)

agent = BrowserUseAgent(
    ...
    register_new_step_callback=step_callback_wrapper,
    register_done_callback=done_callback_wrapper,
)
```

**2. 截图处理逻辑** (_handle_new_step):
```python
async def _handle_new_step(webui_manager, state, output, step_num):
    # Base64 图片 → HTML img 标签嵌入 Chatbot
    screenshot_data = state.screenshot
    img_tag = f'<img src="data:image/jpeg;base64,{screenshot_data}" ... />'

    # Agent Output → JSON pretty print 嵌入 <pre><code>
    formatted_output = _format_agent_output(output)

    # 组合: Header + Screenshot + JSON → 一条 Chat 消息
    final_content = step_header + "<br/>" + screenshot_html + formatted_output
    webui_manager.bu_chat_history.append({"role": "assistant", "content": final_content})
```

**3. 用户协助机制** (_ask_assistant_callback):
```python
async def _ask_assistant_callback(webui_manager, query, browser_context):
    # 1. 在聊天中显示请求
    webui_manager.bu_chat_history.append({
        "role": "assistant",
        "content": f"**Need Help:** {query}\n..."
    })

    # 2. 创建 asyncio.Event 等待用户回复
    webui_manager.bu_response_event = asyncio.Event()
    await asyncio.wait_for(webui_manager.bu_response_event.wait(), timeout=3600.0)

    # 3. 返回用户回复给 Agent
    response = webui_manager.bu_user_help_response
    return {"response": response}
```

**4. Pause/Resume 机制**:
```python
# Pause: 直接操作 Agent 内部状态
agent.pause()   # 设置 agent.state.paused = True

# Agent 内部的暂停检查 (在 BrowserUseAgent.run() 中)
while self.state.paused:
    await asyncio.sleep(0.2)  # CPU 空转等待

# Resume
agent.resume()  # 设置 agent.state.paused = False
```

**5. Tool Calling Method 推断** (BrowserUseAgent._set_tool_calling_method):
```python
def _set_tool_calling_method(self):
    if tool_calling_method == 'auto':
        if is_model_without_tool_support(model_name):
            return 'raw'           # 不支持 tool 的模型用原始模式
        elif chat_model_library == 'ChatGoogleGenerativeAI':
            return None             # Gemini 用默认
        elif chat_model_library in ('ChatOpenAI', 'AzureChatOpenAI'):
            return 'function_calling'  # OpenAI 系用 function calling
        else:
            return None             # 其他默认
```

#### 5.4.4 deep_research_agent_tab.py (深度研究 Tab)

**核心逻辑**: 启动 DeepResearchAgent，通过轮询文件系统监控研究进度。

**文件监控机制**:
```python
# 每 1 秒检查 research_plan.md 的修改时间
while not agent_task.done():
    current_mtime = os.path.getmtime(plan_file_path)
    if current_mtime > last_plan_mtime:
        plan_content = _read_file_safe(plan_file_path)
        yield {markdown_display_comp: gr.update(value=plan_content)}
    await asyncio.sleep(1.0)
```

**任务恢复**: 支持通过 `resume_task_id` 恢复之前中断的研究任务。

#### 5.4.5 load_save_config_tab.py (配置持久化)

- **Save**: 保存所有当前 UI 组件值到 `./tmp/webui_settings/{时间戳}.json`
- **Load**: 从 JSON 文件恢复所有组件值

---

### 5.5 Agent 层

#### 5.5.1 BrowserUseAgent (src/agent/browser_use/)

**文件**: `src/agent/browser_use/browser_use_agent.py` (170 行)

**继承关系**: `BrowserUseAgent` → `browser_use.agent.service.Agent`

**重写的方法**:

1. **`_set_tool_calling_method()`**: 增强的 tool calling 方法自动推断

2. **`run()`**: 增强的 Agent 执行循环
   - 添加 Ctrl+C 信号处理（`SignalHandler`）
   - 支持 pause/resume/stop 状态检查
   - 每步前后调用 `on_step_start` / `on_step_end` 回调
   - 添加 max_failures 检查（连续失败超限则终止）
   - 执行完成后自动保存 Playwright 脚本和 GIF

**关键状态变量** (继承自 browser-use Agent):
```python
self.state.paused              # 暂停标志
self.state.stopped             # 停止标志
self.state.consecutive_failures # 连续失败计数
self.state.history             # AgentHistoryList 执行历史
```

**Signal Handler 集成**:
```python
signal_handler = SignalHandler(
    loop=loop,
    pause_callback=self.pause,        # Ctrl+C → Pause
    resume_callback=self.resume,      # 再次 Ctrl+C → Resume
    exit_on_second_int=True,          # 两次 Ctrl+C → 强制退出
)
```

#### 5.5.2 DeepResearchAgent (src/agent/deep_research/)

**文件**: `src/agent/deep_research/deep_research_agent.py` (1262 行)

这是项目中 **最复杂的独立模块**，基于 LangGraph 实现多阶段研究工作流。

##### 架构概述

```
DeepResearchAgent
  └── StateGraph (LangGraph)
      ├── planning_node         # 阶段1: 生成研究计划
      ├── research_execution_node  # 阶段2: 执行研究任务 (循环)
      ├── synthesis_node        # 阶段3: 综合生成报告
      └── end_run               # 终止节点

状态流转:
  START → plan_research → execute_research ⟲ (循环)
                            ↓
                      synthesize_report → end_run → END
```

##### State 定义

```python
class DeepResearchState(TypedDict):
    task_id: str
    topic: str
    research_plan: List[ResearchCategoryItem]   # 分层计划
    search_results: List[Dict[str, Any]]
    llm: Any
    tools: List[Tool]
    output_dir: Path
    browser_config: Dict[str, Any]
    final_report: Optional[str]
    current_category_index: int                  # 当前分类索引
    current_task_index_in_category: int          # 当前任务索引
    stop_requested: bool
    error_message: Optional[str]
    messages: List[BaseMessage]
```

##### 分层研究计划结构

```python
class ResearchCategoryItem(TypedDict):
    category_name: str                           # 分类名，如 "Current State-of-the-Art"
    tasks: List[ResearchTaskItem]                # 该分类下的任务列表

class ResearchTaskItem(TypedDict):
    task_description: str                        # 任务描述
    status: str                                  # "pending" | "completed" | "failed"
    queries: Optional[List[str]]
    result_summary: Optional[str]
```

##### 核心节点详解

**1. planning_node**:
- 使用 LLM 生成 JSON 格式的分层研究计划
- Prompt 要求 LLM 输出 3-10 个分类，每分类 2-6 个任务
- 支持**断点续传**: 检查 `research_plan.md` 是否存在，存在则跳过规划直接恢复

**2. research_execution_node**:
- 遍历当前分类下的任务
- 将 `parallel_browser_search` 工具绑定到 LLM
- LLM 决策调用哪些工具 → 执行工具 → 收集结果
- 每个任务完成后更新 `status` 为 `completed`/`failed`
- 每次任务完成后**持久化** `research_plan.md` 和 `search_info.json`

**3. synthesis_node**:
- 收集所有 `search_results`，格式化为上下文
- 让 LLM 根据研究计划和发现生成结构化 Markdown 报告
- 保存为 `report.md`

**4. should_continue (路由函数)**:
```python
def should_continue(state) -> str:
    if stop_requested:     return "end_run"
    if error:              return "end_run"
    if has_pending_tasks:  return "execute_research"  # 继续循环
    else:                  return "synthesize_report"  # 进入综合阶段
```

##### 浏览器搜索工具

```python
create_browser_search_tool(llm, browser_config, task_id, stop_event, max_parallel_browsers)
```

- 使用 `functools.partial` 将依赖注入到工具函数
- 工具内部使用 `asyncio.Semaphore` 控制并行度
- 每个搜索查询创建独立的 `CustomBrowser` 和 `BrowserUseAgent` 实例

##### 任务恢复机制

```python
def _load_previous_state(task_id, output_dir):
    # 解析 research_plan.md 中的 checkbox 状态
    # - [x] → completed, - [ ] → pending, - [-] → failed
    # 找到第一个 pending 任务的位置
    # 加载 search_info.json 中的已有结果
```

---

### 5.6 Browser 层 (src/browser/)

#### 5.6.1 CustomBrowser

**文件**: `src/browser/custom_browser.py` (110 行)

**继承关系**: `CustomBrowser` → `browser_use.browser.browser.Browser`

**重写的方法**:

1. **`new_context()`**: 返回 `CustomBrowserContext` 而非默认的 `BrowserContext`

2. **`_setup_builtin_browser()`**: 自定义的 Playwright 浏览器启动逻辑
   - 支持自定义窗口尺寸（从 `new_context_config` 读取）
   - Docker 环境下自动添加 `CHROME_DOCKER_ARGS`
   - Headless 模式自动添加 `CHROME_HEADLESS_ARGS`
   - 安全检查: 如果 Chrome Remote Debugging Port 被占用，自动移除 `--remote-debugging-port` 参数
   - 使用 `channel='chromium'` 解决 Playwright issue #33566

**Chrome 参数组合逻辑**:
```python
chrome_args = {
    f'--remote-debugging-port={port}',
    *CHROME_ARGS,                              # 基础反检测参数
    *(CHROME_DOCKER_ARGS if IN_DOCKER else []), # Docker 额外参数
    *(CHROME_HEADLESS_ARGS if headless else []), # Headless 参数
    *(CHROME_DISABLE_SECURITY_ARGS if disable_security else []), # 安全禁用
    *(CHROME_DETERMINISTIC_RENDERING_ARGS if deterministic else []), # 确定性渲染
    f'--window-position={x},{y}',
    f'--window-size={w},{h}',
    *extra_browser_args,  # 用户自定义参数（如 --user-data-dir）
}
```

#### 5.6.2 CustomBrowserContext

**文件**: `src/browser/custom_context.py` (23 行)

一个**轻量级的继承类**，当前没有添加额外逻辑，但作为扩展点存在：
```python
class CustomBrowserContext(BrowserContext):
    def __init__(self, browser, config, state=None):
        super().__init__(browser=browser, config=config, state=state)
```

---

### 5.7 Controller 层 (src/controller/)

#### 5.7.1 CustomController

**文件**: `src/controller/custom_controller.py` (183 行)

**继承关系**: `CustomController` → `browser_use.controller.service.Controller`

##### 注册的自定义 Actions

**1. `ask_for_assistant(query, browser)`**:
- 触发时机: Agent 遇到无法自主解决的障碍（如 CAPTCHA、需要人工凭据）
- 执行流程: 调用 `ask_assistant_callback` → 等待 UI 层获取用户输入 → 返回给 Agent
- 支持同步和异步回调函数

**2. `upload_file(index, path, browser, available_file_paths)`**:
- 触发时机: Agent 需要上传文件到交互元素
- 安全校验: 检查 path 是否在 `available_file_paths` 白名单中
- 操作: `file_upload_el.set_input_files(path)`

##### MCP 工具注册

```python
def register_mcp_tools(self):
    for server_name in self.mcp_client.server_name_to_tools:
        for tool in self.mcp_client.server_name_to_tools[server_name]:
            tool_name = f"mcp.{server_name}.{tool.name}"
            self.registry.registry.actions[tool_name] = RegisteredAction(
                name=tool_name,
                description=tool.description,
                function=tool,
                param_model=create_tool_param_model(tool),  # JSON Schema → Pydantic
            )
```

**命名规范**: `mcp.{server_name}.{tool_name}`，如 `mcp.desktop-commander.execute_command`

##### 增强的 act() 方法

```python
async def act(self, action, browser_context, ...):
    for action_name, params in action.model_dump().items():
        if action_name.startswith("mcp"):
            # MCP 工具: 直接异步调用
            mcp_tool = self.registry.registry.actions[action_name].function
            result = await mcp_tool.ainvoke(params)
        else:
            # 标准 browser-use Action: 通过 registry 执行
            result = await self.registry.execute_action(...)
```

---

### 5.8 工具层 (src/utils/)

#### 5.8.1 llm_provider.py - LLM 工厂 (核心)

**文件**: `src/utils/llm_provider.py` (356 行)

这是整个项目的 **LLM 接入核心**，实现了 15+ 种 LLM Provider 的统一工厂。

##### Provider 支持矩阵

| Provider | 基础类 | 特殊处理 |
|----------|--------|----------|
| **openai** | `ChatOpenAI` | 默认 model: gpt-4o |
| **azure_openai** | `AzureChatOpenAI` | 需要 api_version 参数 |
| **anthropic** | `ChatAnthropic` | 默认 base_url: api.anthropic.com |
| **deepseek** | `ChatOpenAI` / `DeepSeekR1ChatOpenAI` | reasoner 模型使用专用类处理 thinking |
| **google** | `ChatGoogleGenerativeAI` | Gemini 系列 |
| **ollama** | `ChatOllama` / `DeepSeekR1ChatOllama` | 本地部署，支持 deepseek-r1 的 thinking |
| **mistral** | `ChatMistralAI` | |
| **alibaba** | `ChatOpenAI` (兼容) | 通义千问系列 |
| **moonshot** | `ChatOpenAI` (兼容) | 月之暗面 Kimi |
| **unbound** | `ChatOpenAI` (兼容) | |
| **siliconflow** | `ChatOpenAI` (兼容) | 硅基流动，模型 ID 带前缀 |
| **modelscope** | `ChatOpenAI` (兼容) | 魔搭社区，含 enable_thinking 参数 |
| **grok** | `ChatOpenAI` (兼容) | xAI Grok 系列 |
| **ibm** | `ChatWatsonx` | IBM WatsonX，需要 project_id |
| **bedrock** | `ChatBedrock` | (代码中 import 但未在工厂中使用) |

##### DeepSeek R1 的特殊处理

**问题**: DeepSeek R1 返回的 `reasoning_content` 在标准 LangChain `ChatOpenAI` 的 `ainvoke` 中被丢弃。

**解决方案**: 自定义 `DeepSeekR1ChatOpenAI` 类:
```python
class DeepSeekR1ChatOpenAI(ChatOpenAI):
    async def ainvoke(self, input, ...):
        # 手动将 LangChain 消息转为 OpenAI 格式
        message_history = []
        for msg in input:
            if isinstance(msg, SystemMessage):
                message_history.append({"role": "system", "content": msg.content})
            # ...
        # 直接调用 OpenAI client 获取含 reasoning_content 的完整响应
        response = self.client.chat.completions.create(
            model=self.model_name, messages=message_history
        )
        reasoning_content = response.choices[0].message.reasoning_content
        content = response.choices[0].message.content
        return AIMessage(content=content, reasoning_content=reasoning_content)
```

**Ollama DeepSeek R1 处理**:
```python
class DeepSeekR1ChatOllama(ChatOllama):
    def invoke(self, input, ...):
        org_ai_message = super().invoke(input=input)
        # 从 Ollama 的 raw 内容中提取 <think>...</think> 部分
        reasoning_content = content.split("</think>")[0].replace("<think>", "")
        content = content.split("</think>")[1]
        # 提取 JSON Response 标记后的内容
        if "**JSON Response:**" in content:
            content = content.split("**JSON Response:**")[-1]
        return AIMessage(content=content, reasoning_content=reasoning_content)
```

##### API Key 验证
```python
if provider not in ["ollama", "bedrock"]:
    api_key = kwargs.get("api_key") or os.getenv(f"{provider.upper()}_API_KEY", "")
    if not api_key:
        raise ValueError(f"💥 {display_name} API key not found!")
```

#### 5.8.2 config.py (模型配置)

**文件**: `src/utils/config.py` (100 行)

- `PROVIDER_DISPLAY_NAMES`: Provider 代码 → 显示名称映射
- `model_names`: 每个 Provider 的预定义模型列表
  - 总共预定义了 **100+ 个模型名称**
  - 覆盖 12 个主流 Provider
  - 作为 UI 中 Model 下拉框的数据源

#### 5.8.3 mcp_client.py (MCP 集成)

**文件**: `src/utils/mcp_client.py` (255 行)

##### 两大核心功能

**1. MCP Client 初始化**:
```python
async def setup_mcp_client_and_tools(mcp_server_config):
    client = MultiServerMCPClient(mcp_server_config)
    await client.__aenter__()
    return client
```

**2. Tool Schema → Pydantic Model 转换** (`create_tool_param_model`):
- 解析工具参数的 JSON Schema
- 递归处理嵌套对象、数组、枚举、联合类型
- 支持 JSON Schema 的 `$ref`、`oneOf`/`anyOf`/`allOf`
- 生成 `ActionModel` 子类用于 browser-use 的参数验证

##### 类型解析能力 (`resolve_type`):

| JSON Schema Type | Python Type |
|------------------|-------------|
| `string` | `str` |
| `integer` | `int` |
| `number` | `float` |
| `boolean` | `bool` |
| `array` + items | `List[item_type]` |
| `object` + properties | 嵌套 Pydantic Model |
| `enum` | 动态 Enum 类 |
| `oneOf`/`anyOf` | `Union[type1, type2, ...]` |
| `allOf` | 合并属性的 Pydantic Model |
| `string` + format=date-time | `datetime` |
| `string` + format=date | `date` |
| `["string", "null"]` | `Optional[str]` |

#### 5.8.4 utils.py (通用工具)

**文件**: `src/utils/utils.py` (40 行)

- `encode_image(img_path)`: 图片 → Base64 编码
- `get_latest_files(directory, file_types)`: 获取目录下最新的录制/追踪文件

---

## 6. 数据流与事件流

### 6.1 Browser Use Agent 完整数据流

```
用户输入 Task
    │
    ▼
┌─────────────────────────────────────────────────────┐
│ handle_submit()                                     │
│   → 检查状态 (response_event / current_task)        │
│   → 调用 run_agent_task()                          │
└────────────────────────┬────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────┐
│ run_agent_task() 阶段                               │
│                                                      │
│  1. 从 agent_settings Tab 读取:                      │
│     llm_provider, llm_model_name, llm_temperature,   │
│     use_vision, max_steps, max_actions,              │
│     tool_calling_method, mcp_server_config...         │
│                                                      │
│  2. 从 browser_settings Tab 读取:                    │
│     headless, use_own_browser, keep_browser_open,    │
│     window_w, window_h, cdp_url, wss_url...          │
│                                                      │
│  3. _initialize_llm() → llm_provider.get_llm_model() │
│     → ChatAnthropic / ChatOpenAI / ... 实例          │
│                                                      │
│  4. CustomController(ask_assistant_callback)          │
│     → setup_mcp_client(mcp_server_config)             │
│                                                      │
│  5. CustomBrowser(BrowserConfig(...))                 │
│     → CustomBrowserContext(BrowserContextConfig(...)) │
│                                                      │
│  6. BrowserUseAgent(task, llm, browser, context,     │
│                     controller, callbacks...)         │
└────────────────────────┬────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────┐
│ Agent 执行循环 (while not agent_task.done())         │
│                                                      │
│  ┌─ Agent.step() ───────────────────────────────┐   │
│  │  LLM 推理 → ActionModel → Controller.act()   │   │
│  │      → Playwright Browser 操作               │   │
│  │      → ActionResult 返回                     │   │
│  └──────────────────────────────────────────────┘   │
│                                                      │
│  每步触发: step_callback → _handle_new_step()       │
│      → 截图 Base64 → Chatbot 更新                    │
│                                                      │
│  完成触发: done_callback → _handle_done()           │
│      → 统计信息 → Chatbot 更新                       │
│                                                      │
│  需要帮助: ask_for_assistant action 触发             │
│      → _ask_assistant_callback()                    │
│      → asyncio.Event.wait() 阻塞等待用户输入         │
│      → 用户点击 Submit → event.set() → 继续执行      │
└────────────────────────┬────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────┐
│ 任务完成                                             │
│  → save_history(history_file)  保存 JSON 历史        │
│  → create_history_gif()       生成 GIF               │
│  → close_browser_context/close_browser (按需)        │
│  → UI 恢复为就绪状态                                 │
└─────────────────────────────────────────────────────┘
```

### 6.2 Deep Research Agent 数据流

```
用户输入 Research Topic
    │
    ▼
┌───────────────────────────────────────────────┐
│ run_deep_research()                            │
│   → 读取 Agent Settings + Browser Settings     │
│   → DeepResearchAgent(llm, browser_config)     │
│   → agent.run(topic)                          │
└────────────────────┬──────────────────────────┘
                     │
                     ▼
┌───────────────────────────────────────────────┐
│ LangGraph StateMachine 执行                    │
│                                                │
│  ┌─────────────────────────────┐              │
│  │ planning_node               │              │
│  │  LLM 生成 JSON 研究计划     │              │
│  │  保存 research_plan.md      │              │
│  └─────────────┬───────────────┘              │
│                ▼                               │
│  ┌─────────────────────────────┐              │
│  │ research_execution_node     │◄──── 循环 ───┤
│  │  LLM + tools 执行单个研究任务│              │
│  │  调用 parallel_browser_search│              │
│  │    → 启动多个 BrowserUseAgent│              │
│  │  保存 search_info.json       │              │
│  └─────────────┬───────────────┘              │
│                ▼                               │
│  ┌─────────────────────────────┐              │
│  │ should_continue?            │              │
│  │  有 pending 任务 → 循环      │              │
│  │  全部完成 → synthesis        │              │
│  └─────────────┬───────────────┘              │
│                ▼                               │
│  ┌─────────────────────────────┐              │
│  │ synthesis_node              │              │
│  │  LLM 综合所有发现            │              │
│  │  生成 report.md              │              │
│  └─────────────────────────────┘              │
└───────────────────────────────────────────────┘
                     │
                     ▼
         UI 显示 report.md 内容
         提供下载链接
```

---

## 7. LLM Provider 体系

### 7.1 接入架构

```
┌──────────────────────────────────────────┐
│              get_llm_model()              │
│          (工厂函数 - 路由分发)            │
├──────────────────────────────────────────┤
│  provider 字符串 → 对应 LangChain 类      │
│                                            │
│  "openai"        → ChatOpenAI             │
│  "azure_openai"  → AzureChatOpenAI        │
│  "anthropic"     → ChatAnthropic          │
│  "google"        → ChatGoogleGenerativeAI │
│  "deepseek"      → ChatOpenAI / R1 子类   │
│  "ollama"        → ChatOllama / R1 子类   │
│  "mistral"       → ChatMistralAI          │
│  "alibaba"       → ChatOpenAI (兼容)      │
│  "moonshot"      → ChatOpenAI (兼容)      │
│  "unbound"       → ChatOpenAI (兼容)      │
│  "siliconflow"   → ChatOpenAI (兼容)      │
│  "modelscope"    → ChatOpenAI (兼容)      │
│  "grok"          → ChatOpenAI (兼容)      │
│  "ibm"           → ChatWatsonx            │
└──────────────────────────────────────────┘
```

### 7.2 环境变量映射

每个 Provider 遵循命名约定：
- API Key: `{PROVIDER}_API_KEY`
- Endpoint: `{PROVIDER}_ENDPOINT`

但有以下例外：`SiliconFLOW` 使用驼峰命名（`SiliconFLOW_API_KEY`），`MODELSCOPE_API_KEY` 使用全大写。

### 7.3 兼容性策略

大部分国产模型 Provider（DeepSeek、Alibaba、MoonShot、SiliconFlow、ModelScope、Grok）通过 **OpenAI 兼容 API** 接入，统一使用 `ChatOpenAI` 类，仅替换 `base_url` 和 `api_key`。这种策略大幅降低了适配成本。

---

## 8. MCP (Model Context Protocol) 集成

### 8.1 集成架构

```
┌─────────────────────────────────────────────┐
│               MCP Server Config             │
│  {                                           │
│    "mcpServers": {                           │
│      "desktop-commander": {                  │
│        "command": "npx",                     │
│        "args": ["-y", "@wonderwhy-er/..."]   │
│      }                                       │
│    }                                         │
│  }                                           │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│        setup_mcp_client_and_tools()          │
│   → MultiServerMCPClient(config)            │
│   → client.__aenter__() (启动所有 Server)    │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│         register_mcp_tools()                 │
│   for each server.tool:                      │
│     1. 命名: mcp.{server}.{tool}             │
│     2. create_tool_param_model(tool)         │
│        JSON Schema → Pydantic ActionModel    │
│     3. 注册到 Controller.registry            │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│           Agent 使用 MCP 工具                │
│  LLM 返回: action="mcp.desktop-commander     │
│                   .execute_command"          │
│  Controller.act() 识别 mcp 前缀              │
│  → tool.ainvoke(params) 直接调用             │
└─────────────────────────────────────────────┘
```

### 8.2 双重集成点

MCP 在两个层面被集成：
1. **CustomController**: 通过 `setup_mcp_client()` 注册为 Agent 可调用的 Action
2. **DeepResearchAgent**: 通过构造函数参数 `mcp_server_config` 注册为研究工具

---

## 9. Deep Research Agent 工作流

### 9.1 状态机设计

```
                    ┌──────────────┐
                    │  plan_research│
                    │  (规划阶段)   │
                    └──────┬───────┘
                           │
                           ▼
                    ┌──────────────────┐
              ┌────►│execute_research  │
              │     │(执行阶段 - 循环)  │
              │     └────────┬─────────┘
              │              │
              │              ▼
              │     ┌──────────────────┐
              │     │ should_continue? │
              │     └───┬─────────┬────┘
              │         │         │
              │   有任务 │         │ 全部完成
              └─────────┘         ▼
                          ┌──────────────────┐
                          │synthesize_report │
                          │(综合阶段)         │
                          └────────┬─────────┘
                                   │
                                   ▼
                          ┌──────────────────┐
                          │    end_run       │
                          │   (终止节点)      │
                          └──────────────────┘
```

### 9.2 容错与恢复

1. **每个任务完成后持久化**: `_save_plan_to_md()` + `_save_search_results_to_json()`
2. **恢复机制**: `_load_previous_state()` 解析 markdown 中的 checkbox 状态
3. **错误隔离**: 单个研究任务失败不影响其他任务
4. **Stop 信号**: `threading.Event` 跨 Agent 传递停止信号

---

## 10. Docker 部署架构

### 10.1 容器内进程拓扑

```
┌──────────────────────────────────────────────┐
│              supervisord (PID 1)              │
├──────────────────────────────────────────────┤
│                                               │
│  ┌─────────────────────────────────────┐     │
│  │ Xvfb :99 (虚拟显示)                  │     │
│  │ priority: 100                       │     │
│  └──────────────┬──────────────────────┘     │
│                 │                             │
│  ┌──────────────▼──────────────────────┐     │
│  │ vnc_setup (设置 VNC 密码)            │     │
│  │ priority: 150                       │     │
│  └──────────────┬──────────────────────┘     │
│                 │                             │
│  ┌──────────────▼──────────────────────┐     │
│  │ x11vnc (VNC 服务 :5901)             │     │
│  │ priority: 200                       │     │
│  └──────────────┬──────────────────────┘     │
│                 │                             │
│  ┌──────────────▼──────────────────────┐     │
│  │ novnc (Web VNC :6080)               │     │
│  │ priority: 300                       │     │
│  └─────────────────────────────────────┘     │
│                                               │
│  ┌─────────────────────────────────────┐     │
│  │ webui.py (Gradio :7788)              │     │
│  │ priority: 400                       │     │
│  └─────────────────────────────────────┘     │
└──────────────────────────────────────────────┘

端口映射:
  - 7788 → Gradio Web UI
  - 6080 → noVNC (浏览器远程桌面)
  - 5901 → VNC (传统 VNC 客户端)
  - 9222 → Chrome DevTools Protocol
```

### 10.2 Dockerfile 关键设计

```
Python 3.11-slim-bookworm
  → 安装系统依赖 (X11, fonts, dbus, x11vnc, supervisor, etc.)
  → 安装 noVNC + websockify
  → 安装 Node.js (用于 npx MCP 工具)
  → pip install requirements.txt
  → playwright install chromium
  → 复制应用代码
  → CMD: supervisord
```

**注意**: Chromium 安装到 `/ms-browsers` 非默认路径（通过 `PLAYWRIGHT_BROWSERS_PATH` 环境变量控制）。

---

## 11. CI/CD 流程

### 11.1 GitHub Actions (build.yml)

**触发条件**: Release 发布 / Push 到 main 分支

**构建策略**: Matrix 构建 `linux/amd64` + `linux/arm64`

**流程**:
```
Build Stage (per platform):
  1. Docker meta (生成标签)
  2. Login to GHCR
  3. Set up QEMU (ARM64 模拟)
  4. Set up Docker Buildx
  5. Build and push by digest

Merge Stage:
  1. Download all digests
  2. Create multi-arch manifest list
  3. Push manifest to GHCR
```

**镜像**: `ghcr.io/browser-use/web-ui`

---

## 12. 依赖关系图

### 12.1 内部模块依赖

```
webui.py
  └── src/webui/interface.py
        ├── src/webui/webui_manager.py
        │     ├── src/browser/custom_browser.py
        │     ├── src/browser/custom_context.py
        │     ├── src/controller/custom_controller.py
        │     │     └── src/utils/mcp_client.py
        │     ├── src/agent/browser_use/browser_use_agent.py
        │     └── src/agent/deep_research/deep_research_agent.py
        │           ├── src/agent/browser_use/browser_use_agent.py
        │           ├── src/controller/custom_controller.py
        │           └── src/utils/mcp_client.py
        └── src/webui/components/
              ├── agent_settings_tab.py ─── src/utils/config.py
              ├── browser_settings_tab.py
              ├── browser_use_agent_tab.py
              │     ├── src/utils/llm_provider.py
              │     ├── src/agent/browser_use/browser_use_agent.py
              │     ├── src/browser/custom_browser.py
              │     └── src/controller/custom_controller.py
              ├── deep_research_agent_tab.py
              │     ├── src/utils/llm_provider.py
              │     └── src/agent/deep_research/deep_research_agent.py
              └── load_save_config_tab.py
```

### 12.2 外部依赖关系

```
本项目 (web-ui)
  │
  ├── browser-use (0.1.48) ─── 核心 Agent 框架
  │     ├── playwright ─── 浏览器自动化引擎
  │     └── langchain-core ─── LLM 抽象
  │
  ├── gradio (5.27.0) ─── Web UI 框架
  │
  ├── LangChain 生态 ─── LLM Provider 集成
  │     ├── langchain-openai
  │     ├── langchain-anthropic
  │     ├── langchain-google-genai
  │     ├── langchain-mistralai
  │     ├── langchain-ollama
  │     ├── langchain-ibm
  │     └── langchain-aws
  │
  ├── LangGraph (0.3.34) ─── Deep Research 工作流
  │
  ├── langchain_mcp_adapters (0.0.9) ─── MCP 协议
  │
  └── 其他
        ├── pyperclip ─── 剪贴板操作
        ├── json-repair ─── LLM 输出修复
        ├── MainContentExtractor ─── 正文提取
        └── langchain-community ─── 文件工具 (WriteFileTool 等)
```

---

## 13. 改造建议与关键依赖点

### 13.1 核心依赖链 (不可替换)

| 依赖 | 原因 | 影响范围 |
|------|------|----------|
| **browser-use** | 整个项目的基石，Agent/Browser/Controller 均基于其接口 | 全部模块 |
| **Playwright** | browser-use 的浏览器引擎，且 CustomBrowser 直接使用 Playwright API | browser/, agent/ |
| **Gradio** | Web UI 的唯一框架，组件模型与事件系统深度嵌入 | webui/ 全部 |
| **LangChain** | LLM 统一抽象，所有 Provider 通过 LangChain 接入 | utils/llm_provider.py, agent/ |

### 13.2 可替换/扩展点

| 模块 | 替换难度 | 说明 |
|------|----------|------|
| **llm_provider.py** | 低 | 工厂模式，新增 Provider 只需添加 elif 分支 |
| **mcp_client.py** | 低 | 独立的 MCP 集成，可替换为其他工具协议 |
| **CustomBrowser** | 中 | 继承自 browser-use Browser，需保持接口兼容 |
| **CustomController** | 中 | 继承自 browser-use Controller，自定义 Action 独立注册 |
| **DeepResearchAgent** | 高 | 基于 LangGraph 的复杂状态机，独立模块，可整体替换 |
| **WebuiManager** | 高 | 全局状态中枢，所有 UI 组件依赖其接口 |

### 13.3 关键接口契约

**BrowserUseAgent 构造参数**:
```python
BrowserUseAgent(
    task: str,                          # 必填
    llm: BaseChatModel,                 # 必填
    browser: Browser,                   # 可选，不传则自动创建
    browser_context: BrowserContext,    # 可选
    controller: Controller,             # 可选，不传则用默认
    use_vision: bool = True,
    max_actions_per_step: int = 10,
    max_input_tokens: int = 128000,
    tool_calling_method: Optional[str] = "auto",
    planner_llm: Optional[BaseChatModel] = None,
    use_vision_for_planner: bool = False,
    ...
)
```

**Controller 接口 (CustomController 重写)**:
```python
class CustomController(Controller):
    async def act(self, action: ActionModel, browser_context, ...) -> ActionResult
    async def setup_mcp_client(self, mcp_server_config)
    def register_mcp_tools(self)
    async def close_mcp_client(self)
```

**WebuiManager 状态变量命名规范**:
- Browser Use Agent: `bu_*` 前缀
- Deep Research Agent: `dr_*` 前缀

### 13.4 潜在问题与改进点

1. **import pdb 残留**: 多个文件中存在 `import pdb` 调试代码未清理
2. **类型注解不完整**: 部分函数使用 `Any` 而非具体类型
3. **DeepSeekR1ChatOpenAI**: 自定义了 ainvoke/invoke，消息格式转换可能丢失部分 LangChain 特性
4. **测试覆盖不足**: 仅有 4 个手动执行的集成测试，无单元测试和 CI 自动化测试
5. **Config 持久化目录硬编码**: `./tmp/webui_settings` 路径在多个地方硬编码
6. **异步任务管理**: `bu_current_task` 的直接操作存在潜在的竞态条件
7. **DeepResearchAgent 文件监控**: 通过轮询文件系统 mtime 监控进度，非实时推送
8. **MCP Client 生命周期**: 在 Controller 和 DeepResearchAgent 中各自管理，缺少统一的生命周期管理

---

## 附录: 关键文件行数统计

| 文件 | 行数 | 复杂度 | 说明 |
|------|------|--------|------|
| `src/agent/deep_research/deep_research_agent.py` | 1262 | ★★★★★ | 最复杂模块 |
| `src/webui/components/browser_use_agent_tab.py` | 1081 | ★★★★★ | 核心 UI 交互逻辑 |
| `src/utils/llm_provider.py` | 356 | ★★★★ | LLM 工厂 |
| `src/utils/mcp_client.py` | 255 | ★★★★ | Schema 转换 |
| `src/controller/custom_controller.py` | 183 | ★★★ | 自定义 Action |
| `src/agent/browser_use/browser_use_agent.py` | 170 | ★★★ | Agent 增强 |
| `src/webui/components/deep_research_agent_tab.py` | 458 | ★★★ | DR UI 逻辑 |
| `src/webui/webui_manager.py` | 123 | ★★ | 状态管理 |
| `src/browser/custom_browser.py` | 110 | ★★ | 浏览器启动 |
| `src/webui/interface.py` | 96 | ★ | UI 布局 |
| `webui.py` | 20 | ★ | 入口 |
