# Browser Use WebUI — Vue 3 前端改造文档

> **版本**: 1.0  
> **日期**: 2026-06-12  
> **改造内容**: 将 Gradio UI 层替换为 Vue 3 + FastAPI 架构，核心 Agent 逻辑零改动

---

## 目录

1. [改造背景](#1-改造背景)
2. [架构对比](#2-架构对比)
3. [项目结构](#3-项目结构)
4. [后端设计](#4-后端设计)
5. [前端设计](#5-前端设计)
6. [WebSocket 协议](#6-websocket-协议)
7. [核心改造点详解](#7-核心改造点详解)
8. [启动指南](#8-启动指南)
9. [开发指南](#9-开发指南)
10. [向后兼容](#10-向后兼容)
11. [FAQ](#11-faq)

---

## 1. 改造背景

### 原有问题

| 问题 | 影响 |
|------|------|
| UI 与 Python 强耦合 | 修改任何 UI 细节都需改 Python 代码 |
| Gradio 组件库限制 | 无法自定义样式/布局/交互 |
| 无类型安全 | 组件 ID 字符串拼接，运行时才能发现错误 |
| 截图用 base64 HTML 注入 | 性能差，无独立刷新控制 |
| 无法利用前端生态 | 无 npm 包、无代码分割、无 HMR |
| 前后端无法独立部署 | 必须作为一个进程运行 |

### 改造目标

- **前端**: 用 Vue 3 Composition API + TypeScript 重写所有 UI
- **后端**: 用 FastAPI 提供 REST + WebSocket API
- **核心逻辑**: `src/agent/`、`src/browser/`、`src/controller/`、`src/utils/` 完全不变
- **向后兼容**: 保留 Gradio 模式作为回退方案

---

## 2. 架构对比

### 改造前 (Gradio)

```
webui.py
  └── create_ui()
        └── gr.Blocks (Gradio UI 容器)
              ├── WebuiManager (状态 + UI 组件注册)
              │     ├── id_to_component: {"agent_settings.llm_provider": gr.Dropdown}
              │     └── component_to_id: {gr.Dropdown: "agent_settings.llm_provider"}
              └── 5个 Tab (Python 函数用 gr.* 组件构建页面)
                    └── Event Handlers (gr.Button.click → Python async generator)
                          └── yield {component: gr.update(...)}
```

### 改造后 (Vue 3 + FastAPI)

```
┌─────────────────────────────────────────────┐
│              用户浏览器                       │
│  ┌───────────────────────────────────────┐  │
│  │        Vue 3 SPA (/app/*)             │  │
│  │  ┌─────────────────────────────────┐  │  │
│  │  │ Components → Pinia Stores       │  │  │
│  │  │   → Axios (REST)               │  │  │
│  │  │   → WebSocket (Streaming)      │  │  │
│  │  └─────────────────────────────────┘  │  │
│  └───────────────────────────────────────┘  │
└────────────────┬────────────────────────────┘
                 │ HTTP / WS
┌────────────────┴────────────────────────────┐
│           FastAPI Server (:7788)             │
│  ┌───────────────┐  ┌────────────────────┐  │
│  │ REST Endpoints │  │ WebSocket Handlers │  │
│  │ /api/settings  │  │ /ws/agent/run      │  │
│  │ /api/agent/*   │  │ /ws/browser/...    │  │
│  │ /api/config/*  │  └────────┬───────────┘  │
│  └───────┬───────┘           │              │
│          │           ┌───────┴──────────┐   │
│          │           │ Agent Service    │   │
│          │           │ (from tab files) │   │
│          └───────┬───┴──────────────────┘   │
│                  │                          │
│          ┌───────┴──────────┐               │
│          │  State Manager   │               │
│          │  (pure Python)   │               │
│          └──────────────────┘               │
└─────────────────────────────────────────────┘
```

### 核心差异

| 维度 | Gradio 模式 | Vue 模式 |
|------|------------|----------|
| UI 定义 | Python `gr.*` 组件 | Vue SFC 组件 (.vue 文件) |
| 状态管理 | `WebuiManager.id_to_component` | Pinia stores (响应式) |
| 数据流 | `yield {Component: gr.update()}` | WebSocket JSON push |
| 事件处理 | `button.click(fn, inputs, outputs)` | `@click` → store action → API call |
| 组件引用 | 字符串 ID 拼接 | TypeScript 类型系统 |
| 截图传输 | base64 嵌入 `<img>` HTML | WebSocket 二进制帧 (JSON + base64) |
| 构建产物 | 无 (Gradio 动态生成) | `vite build` 静态文件 |

---

## 3. 项目结构

### 新增文件

```
vue-webui/                          # 前端项目 (Vue 3 + Vite + TypeScript)
├── src/
│   ├── types/                      # TypeScript 类型定义
│   │   ├── settings.ts             #   AgentSettings, BrowserSettings, ModelChoice
│   │   ├── agent.ts                #   ChatMessage, WsServerMessage, WsClientMessage
│   │   └── api.ts                  #   REST 请求/响应类型
│   ├── api/                        # API 客户端层
│   │   ├── client.ts               #   Axios 实例 (baseURL, 拦截器)
│   │   ├── settings.ts             #   设置 API
│   │   ├── agent.ts                #   Agent API + WebSocket URL 构造
│   │   ├── research.ts             #   深度研究 API
│   │   └── config.ts               #   配置 I/O + MCP API
│   ├── composables/                # 可复用逻辑
│   │   ├── useWebSocket.ts         #   WebSocket 连接管理 (自动重连)
│   │   └── useAgentStream.ts       #   Agent 执行流处理
│   ├── stores/                     # Pinia 状态管理
│   │   ├── agentSettings.ts        #   Agent 配置 (23 个字段 + 模型列表)
│   │   ├── browserSettings.ts      #   浏览器配置 (14 个字段)
│   │   ├── agentRun.ts             #   Agent 运行状态 (chat, screenshots...)
│   │   ├── deepResearch.ts         #   深度研究状态
│   │   └── configIO.ts             #   配置导入导出状态
│   ├── components/                 # Vue 组件
│   │   ├── layout/                 #   布局组件
│   │   │   ├── AppHeader.vue
│   │   │   └── AppTabs.vue
│   │   ├── settings/               #   Agent 设置 Tab
│   │   │   ├── AgentSettingsTab.vue
│   │   │   ├── LlmConfigSection.vue
│   │   │   ├── PlannerLlmSection.vue
│   │   │   ├── McpConfigSection.vue
│   │   │   └── AgentLimitsSection.vue
│   │   ├── browser/                #   浏览器设置 Tab
│   │   │   └── BrowserSettingsTab.vue
│   │   ├── agent/                  #   运行 Agent Tab
│   │   │   ├── RunAgentTab.vue
│   │   │   ├── ChatWindow.vue
│   │   │   ├── ChatMessage.vue
│   │   │   ├── BrowserView.vue
│   │   │   ├── TaskInput.vue
│   │   │   └── TaskOutputs.vue
│   │   ├── research/               #   深度研究 Tab
│   │   │   └── DeepResearchTab.vue
│   │   └── config/                 #   配置 I/O Tab
│   │       └── LoadSaveConfigTab.vue
│   └── utils/
│       └── providerConfig.ts       #   Provider 模型列表 (静态默认)

src/server/                         # 后端服务层 (FastAPI)
├── main.py                         # FastAPI app 创建, CORS, 静态文件挂载
├── dependencies.py                 # StateManager 单例 (避免循环导入)
├── state_manager.py                # 纯 Python 状态管理器 (无 Gradio 依赖)
├── schemas.py                      # Pydantic 请求/响应模型
├── api/
│   ├── router.py                   # 路由聚合
│   ├── settings.py                 # GET/PUT /api/settings, GET /api/models
│   ├── agent.py                    # /api/agent/stop|pause|resume|clear|help-response|status
│   ├── deep_research.py            # /api/deep-research/status|stop
│   ├── config_io.py                # /api/config/save|load
│   ├── mcp.py                      # /api/mcp/parse
│   └── download.py                 # /api/download/{path}
├── ws/
│   ├── agent_ws.py                 # /ws/agent/run (核心执行流)
│   └── browser_ws.py               # /ws/browser/screenshot (低频截图)
└── services/
    ├── agent_service.py            # 从 browser_use_agent_tab.py 提取的执行逻辑
    └── deep_research_service.py    # 从 deep_research_agent_tab.py 提取
```

### 修改的文件

| 文件 | 变更 |
|------|------|
| `webui.py` | 新增 `--mode vue` / `--mode gradio` 参数 |
| `requirements.txt` | 新增 `fastapi`, `uvicorn`, `python-multipart` |

### 未改动的文件

| 目录 | 说明 |
|------|------|
| `src/agent/` | Agent 核心逻辑，完全不变 |
| `src/browser/` | 浏览器封装，完全不变 |
| `src/controller/` | 自定义控制器 + MCP，完全不变 |
| `src/utils/` | LLM Provider / config / MCP client / 工具函数，完全不变 |
| `src/webui/` | 原 Gradio UI 代码保留，仅用于 `--mode gradio` 回退 |

---

## 4. 后端设计

### 4.1 REST API 一览

| Method | Path | 用途 | 关键参数 |
|--------|------|------|----------|
| `GET` | `/api/settings` | 获取所有配置 | 无 |
| `PUT` | `/api/settings` | 更新单个配置 | `{tab, key, value}` |
| `PUT` | `/api/settings/batch` | 批量更新 | `{agent_settings, browser_settings}` |
| `GET` | `/api/models/{provider}` | 获取模型列表 | provider 名 |
| `GET` | `/api/agent/status` | 获取运行状态 | 无 |
| `POST` | `/api/agent/stop` | 停止 Agent | 无 |
| `POST` | `/api/agent/pause` | 暂停 Agent | 无 |
| `POST` | `/api/agent/resume` | 恢复 Agent | 无 |
| `POST` | `/api/agent/clear` | 清除状态 + 关闭浏览器 | 无 |
| `POST` | `/api/agent/help-response` | 提交人工帮助响应 | `{response}` |
| `POST` | `/api/browser/reset` | 关闭当前浏览器 | 无 |
| `GET` | `/api/deep-research/status` | 深度研究状态 | 无 |
| `POST` | `/api/deep-research/stop` | 停止深度研究 | 无 |
| `POST` | `/api/config/save` | 保存配置到 JSON | 无 |
| `POST` | `/api/config/load` | 从 JSON 加载配置 | FormData (file) |
| `POST` | `/api/mcp/parse` | 解析 MCP 配置文件 | FormData (file) |
| `GET` | `/api/download/{path}` | 下载文件 | 文件路径 |

### 4.2 WebSocket 端点

| 端点 | 用途 | 通信方向 |
|------|------|----------|
| `/ws/agent/run` | Agent 执行流 (核心) | 双向: 发送 start/stop/pause + 接收 step/screenshot/done |
| `/ws/browser/screenshot` | 浏览器截图流 (可选) | 单向: 服务端推送 2fps JPEG |

### 4.3 StateManager — 核心改造

原 `WebuiManager` 与 Gradio Components 深度绑定:

```python
# 旧方法 — 依赖 Gradio Components
class WebuiManager:
    self.id_to_component: dict[str, gr.components.Component] = {}  # 类型依赖 Gradio
    self.component_to_id: dict[gr.components.Component, str] = {}

    def add_components(self, tab_name, components_dict): ...
    def save_config(self, components: Dict[Component, str]): ...  # 需要传 components dict
```

新版 `StateManager` 完全去除 Gradio 依赖:

```python
# 新方法 — 纯 Python dict 存储
class StateManager:
    self._settings: dict[str, Any] = {}           # "agent_settings.llm_provider" → "openai"
    self._defaults: dict[str, Any] = {...}        # 所有默认值

    def get_setting(self, key: str, default=None) -> Any: ...     # 点分隔 key
    def set_setting(self, key: str, value: Any) -> None: ...
    def get_namespace(self, namespace: str) -> dict: ...          # 按 tab 分组
    def get_all_settings(self) -> dict: ...                       # 全部设置
    def apply_settings(self, agent_settings, browser_settings): ...  # 批量应用
```

Agent 状态属性完全保留 (命名不变):
- `bu_agent`, `bu_browser`, `bu_browser_context`, `bu_controller`
- `bu_chat_history`, `bu_response_event`, `bu_user_help_response`
- `bu_current_task`, `bu_agent_task_id`
- `dr_agent`, `dr_current_task`, `dr_task_id`, `dr_save_dir`

### 4.4 Agent Service — 执行逻辑移植

从 `browser_use_agent_tab.py` 的 `run_agent_task()` 移植核心逻辑:

| 原方式 (Gradio) | 新方式 (FastAPI) |
|----------------|-----------------|
| `yield {chatbot_comp: gr.update(value=history)}` | `await ws.send_json({"type": "step", "message": ...})` |
| `yield {browser_view_comp: gr.update(value=html)}` | `await ws.send_json({"type": "screenshot", "data": b64})` |
| `yield {run_button_comp: gr.update(interactive=True)}` | `await ws.send_json({"type": "status", "running": false})` |
| `components.get(user_input_comp)` | 函数参数直接传入 `task` |
| `pause_resume_button_comp: gr.update(value="▶️ Resume")` | `await ws.send_json({"type": "status", "paused": true})` |

---

## 5. 前端设计

### 5.1 技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| Vue | 3.5+ | Composition API + `<script setup>` |
| TypeScript | 5.x | 类型安全 |
| Vite | 6.x | 构建工具 + HMR 开发服务器 |
| Pinia | 2.x | 状态管理 |
| Axios | 1.x | HTTP 客户端 |
| marked | 15.x | Markdown 渲染 (Chatbot 消息) |
| highlight.js | 11.x | 代码高亮 |

### 5.2 组件树

```
App.vue
├── AppHeader.vue                    # Logo + 渐变标题
└── AppTabs.vue                      # 5 标签页容器
    ├── AgentSettingsTab.vue         # ⚙️ Tab 1
    │   ├── LlmConfigSection.vue     #   Provider/Model/Temp/Key/BaseURL/Vision
    │   ├── PlannerLlmSection.vue    #   可选 Planner LLM
    │   ├── McpConfigSection.vue     #   MCP JSON 文件上传
    │   └── AgentLimitsSection.vue   #   Max Steps/Actions/Tokens
    ├── BrowserSettingsTab.vue       # 🌐 Tab 2
    │   (Browser path, headless, window size, CDP, save paths)
    ├── RunAgentTab.vue              # 🤖 Tab 3 (核心)
    │   ├── ChatWindow.vue           #   对话窗口 (600px 高度, 自动滚动)
    │   │   └── ChatMessage.vue × N  #   单条消息 (marked 渲染 Markdown)
    │   ├── BrowserView.vue          #   实时浏览器截图 (headless 模式)
    │   ├── TaskInput.vue            #   任务/响应输入框 (v-model 双向绑定)
    │   ├── [Button Bar]             #   Stop / Pause / Clear / Submit
    │   └── TaskOutputs.vue          #   历史 JSON + GIF 下载
    ├── DeepResearchTab.vue          # 🎁 Tab 4
    │   (Research task, parallel agents, MCP, markdown 报告)
    └── LoadSaveConfigTab.vue        # 📁 Tab 5
        (JSON 文件选择, 保存/加载按钮, 状态显示)
```

### 5.3 Pinia Store 架构

```
agentSettings Store          browserSettings Store
     (23 fields)                 (14 fields)
          │                            │
          ├──────────┬─────────────────┘
                     │
              agentRun Store           deepResearch Store
          (chatHistory, screenshots,    (markdown, report,
           running/paused/stopped)       task_id, parallel_num)
                     │
              configIO Store
          (save/load/mcp parse)
```

### 5.4 数据流 (以运行 Agent 为例)

```
1. 用户输入任务 + 点击 "Submit Task"
2. TaskInput emit('submit', task) → RunAgentTab.handleSubmit(task)
3. handleSubmit 调用 useAgentStream().startStream(task, agentSettings, browserSettings)
4. startStream 创建 WebSocket 连接到 /ws/agent/run
5. WebSocket onopen → 发送 {"type":"start", "task":..., "agent_settings":{...}, "browser_settings":{...}}
6. 服务端 agent_service.run_agent_task() 开始执行:
   ├── 推送 {"type":"status", "running":true, "paused":false}
   ├── 推送 {"type":"step", "step_num":1, "message":..., "screenshot":"base64..."}
   ├── 推送 {"type":"screenshot", "data":"base64...", "format":"jpeg"}
   ├── (可能) 推送 {"type":"help_request", "query":"Solve this captcha..."}
   │     └── 客户端: isWaitingForHelp=true → 输入框解锁 → 用户输入 → 发送 help_response
   └── 最终 推送 {"type":"done", "summary":..., "history_file":"...", "gif_file":"..."}
7. 客户端 agentRunStore.handleServerMessage() 分发处理:
   ├── 'step'    → chatHistory.push(msg) + screenshot ref 更新
   ├── 'status'  → isRunning/isPaused 状态更新
   ├── 'done'    → historyFile/gifFile 设置
   └── 'error'   → 错误消息展示
8. Vue 响应式系统自动更新 → ChatWindow/BrowserView/TaskOutputs 重渲染
```

---

## 6. WebSocket 协议

### `/ws/agent/run` (Agent 执行流)

**Client → Server:**

```json
// 启动任务
{"type": "start", "task": "...", "agent_settings": {...}, "browser_settings": {...}}

// 控制指令 (运行中发送)
{"type": "stop"}
{"type": "pause"}
{"type": "resume"}
{"type": "help_response", "response": "The captcha says XK9P"}
```

**Server → Client:**

```json
// 状态更新
{"type": "status", "running": true, "paused": false, "stopped": false}

// Agent 步骤完成
{
  "type": "step",
  "step_num": 1,
  "message": {"role": "assistant", "content": "--- **Step 1** ---\n<pre><code>..."},
  "screenshot": "base64 JPEG data (optional)"
}

// 浏览器截图 (headless 模式, 高频推送)
{"type": "screenshot", "data": "base64...", "format": "jpeg"}

// 需要人工帮助
{"type": "help_request", "query": "Please solve this captcha..."}

// 任务完成
{
  "type": "done",
  "summary": "**Task Completed**\n- Duration: 12.3s\n...",
  "history_file": "./tmp/agent_history/uuid/uuid.json",
  "gif_file": "./tmp/agent_history/uuid/uuid.gif"
}

// 任务错误
{"type": "error", "message": "**Agent Execution Error:**\n..."}
```

### `/ws/browser/screenshot` (独立截图通道, ~2fps)

```json
{"type": "frame", "data": "base64...", "format": "jpeg", "timestamp": 1234567890.123}
```

---

## 7. 核心改造点详解

### 7.1 组件注册 → 配置存储

**原 (webui_manager.py)**:
```python
def add_components(self, tab_name, components_dict):
    for comp_name, component in components_dict.items():
        comp_id = f"{tab_name}.{comp_name}"
        self.id_to_component[comp_id] = component    # Gradio Component 对象
        self.component_to_id[component] = comp_id
```

**新 (state_manager.py)**:
```python
def set_setting(self, key: str, value: Any) -> None:
    self._settings[key] = value                      # 纯 Python 值

def get_namespace(self, namespace: str) -> dict:
    prefix = f"{namespace}."
    return {k[len(prefix):]: v for k, v in self._settings.items() if k.startswith(prefix)}
```

### 7.2 跨 Tab 读取组件 → REST API + Store

**原**: `browser_use_agent_tab.py` 中通过管理器查找其他 tab 的组件值:
```python
comp = webui_manager.id_to_component.get(f"agent_settings.llm_provider")
llm_provider = components.get(comp, default)
```

**新**: 通过 Pinia Store → REST API 获取:
```typescript
// 前端读取
const agentStore = useAgentSettingsStore()
agentStore.llmProvider  // 响应式

// 或通过 API
const { data } = await settingsApi.getAll()
```

### 7.3 异步 Generator → WebSocket Push

**原**: Python `async generator` yield Gradio update dicts:
```python
async def run_agent_task(webui_manager, components) -> AsyncGenerator[Dict[Component, Any], None]:
    yield {chatbot_comp: gr.update(value=history)}
    yield {browser_view_comp: gr.update(value=html)}
```

**新**: 函数参数化 + WebSocket JSON push:
```python
async def run_agent_task(state, task, agent_settings, browser_settings, ws) -> None:
    await ws.send_json({"type": "step", "message": msg})
    await ws.send_json({"type": "screenshot", "data": b64})
```

### 7.4 按钮状态管理 → Status 消息

**原**: 每个按钮单独 `gr.update(interactive=True/False)`:
```python
yield {
    run_button_comp: gr.update(value="⏳ Running...", interactive=False),
    stop_button_comp: gr.update(interactive=True),
    pause_resume_button_comp: gr.update(value="⏸️ Pause", interactive=True),
}
```

**新**: 统一的 status 消息，前端自行决定按钮状态:
```python
await ws.send_json({"type": "status", "running": True, "paused": False, "stopped": False})
```
```vue
<!-- 前端根据 status 响应式更新 -->
<button :disabled="!store.isRunning">Stop</button>
<button :disabled="!store.isRunning || store.isWaitingForHelp">Pause</button>
<button :disabled="store.isRunning && !store.isWaitingForHelp">Submit</button>
```

---

## 8. 启动指南

### 8.1 Vue 模式 (新)

```bash
# 1. 确保前端已构建
cd vue-webui
npm install
npm run build

# 2. 启动后端
cd ..
python webui.py --mode vue --ip 0.0.0.0 --port 7788

# 3. 浏览器访问
# http://localhost:7788/app
```

### 8.2 开发模式 (前后端分离)

```bash
# 终端 1: 启动后端
python webui.py --mode vue --port 7788

# 终端 2: 启动前端开发服务器 (HMR)
cd vue-webui
npm run dev
# Vite 代理 /api → localhost:7788, /ws → ws://localhost:7788
# 浏览器访问 http://localhost:5173/app
```

### 8.3 Gradio 模式 (回退)

```bash
python webui.py --mode gradio --theme Ocean --port 7788
```

### 8.4 Docker

```bash
# 构建 (需要在 Dockerfile 中添加 Node.js 构建步骤)
docker build -t browser-use-vue .
docker run -p 7788:7788 -p 6080:6080 browser-use-vue
```

---

## 9. 开发指南

### 9.1 添加新的 Agent 设置字段

1. **类型定义** (`vue-webui/src/types/settings.ts`):
   ```typescript
   export interface AgentSettings {
     // ... existing fields
     new_field_name: string
   }
   ```

2. **Pinia Store** (`vue-webui/src/stores/agentSettings.ts`):
   ```typescript
   const newFieldName = ref('')
   // 在 toObject() 和 fromObject() 中添加映射
   ```

3. **Vue 组件** (对应的 `.vue` 文件): 添加 `<input v-model="store.newFieldName">`

4. **后端默认值** (`src/server/state_manager.py`):
   ```python
   DEFAULT_SETTINGS["agent_settings.new_field_name"] = ""
   ```

5. **Agent Service** (`src/server/services/agent_service.py`): 在 `run_agent_task` 中读取:
   ```python
   new_field = _gs("new_field_name", "")
   ```

### 9.2 添加新 Tab

1. 创建 `.vue` 组件文件
2. 在 `AppTabs.vue` 中注册 tab 和路由
3. 如需后端数据 → 添加 REST 端点或 WebSocket 通道
4. 在 `src/server/api/router.py` 中注册路由

### 9.3 TypeScript 类型同步

后端 Pydantic 模型 (`src/server/schemas.py`) 与前端 TypeScript 类型 (`vue-webui/src/types/`) 需要手动保持同步。建议使用自动生成工具:

```bash
# 可选: 用 datamodel-code-generator 生成 TypeScript
pip install datamodel-code-generator
datamodel-codegen --input src/server/schemas.py --output vue-webui/src/types/generated.ts
```

---

## 10. 向后兼容

### 双模式架构

```
webui.py
  ├── --mode gradio  →  原 create_ui() → Gradio Blocks (完全不变)
  └── --mode vue     →  FastAPI + Vue 静态文件 (新架构)
```

### 共享代码

两种模式共享以下模块 (零改动):
- `src/agent/` — Agent 核心类
- `src/browser/` — 浏览器封装
- `src/controller/` — 自定义控制器
- `src/utils/` — LLM Provider、MCP Client、工具函数

### 默认模式

`--mode` 默认值为 `vue`。如需切换到 Gradio:

```bash
python webui.py --mode gradio
```

---

## 11. FAQ

**Q: 为什么用 WebSocket 而不是 SSE?**  
A: Agent 执行过程需要双向通信 — 客户端发送 stop/pause/help_response，服务端推送 step/screenshot。SSE 是单向的。

**Q: WebSocket 断连后任务会丢失吗?**  
A: 服务端检测到 WebSocket 断连后会优雅停止 Agent (设置 `stopped=True`)。前端使用 `useWebSocket` composable 支持自动重连。

**Q: 如何回退到 Gradio?**  
A: `python webui.py --mode gradio`，原 Gradio UI 代码完整保留。

**Q: 前后端类型同步怎么处理?**  
A: 当前手动维护 `src/server/schemas.py` (Pydantic) 和 `vue-webui/src/types/` (TypeScript) 两份类型定义。可引入 `datamodel-code-generator` 或 `openapi-typescript` 自动生成。

**Q: Vue 组件的 UI 组件库是什么?**  
A: 当前使用纯 CSS 自定义样式 (CSS 变量驱动暗色主题)。可根据需要引入 PrimeVue、Naive UI 或 Element Plus。

**Q: 截图的传输效率如何?**  
A: 截图以 base64 编码通过 WebSocket JSON 传输。当前 ~100ms 间隔 (10fps) 推送。可通过以下方式优化:
- 降低 JPEG 质量
- 使用 WebSocket 二进制帧 (需扩展协议)
- 降低推送频率到 2fps

---

## 附录: 文件清单

### 新增文件 (34 个)

```
vue-webui/                                   (20 个源文件 + package.json 等配置)
src/server/__init__.py
src/server/main.py
src/server/dependencies.py
src/server/state_manager.py
src/server/schemas.py
src/server/api/__init__.py
src/server/api/router.py
src/server/api/settings.py
src/server/api/agent.py
src/server/api/deep_research.py
src/server/api/config_io.py
src/server/api/mcp.py
src/server/api/download.py
src/server/ws/__init__.py
src/server/ws/agent_ws.py
src/server/ws/browser_ws.py
src/server/services/__init__.py
src/server/services/agent_service.py
src/server/services/deep_research_service.py
```

### 修改文件 (2 个)

```
webui.py              — 新增 --mode 参数
requirements.txt      — 新增 fastapi, uvicorn, python-multipart
```

### 未修改目录 (4 个)

```
src/agent/            — Agent 核心，零改动
src/browser/          — 浏览器封装，零改动
src/controller/       — 控制器，零改动
src/utils/            — 工具函数，零改动
```
