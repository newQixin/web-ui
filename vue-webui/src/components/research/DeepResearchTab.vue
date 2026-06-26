<script setup lang="ts">
import { useDeepResearchStore } from '../../stores/deepResearch'
import { useAgentSettingsStore } from '../../stores/agentSettings'
import { useBrowserSettingsStore } from '../../stores/browserSettings'
import { useConfigIOStore } from '../../stores/configIO'
import { useWebSocket } from '../../composables/useWebSocket'
import { buildResearchWsUrl } from '../../api/research'
import { researchApi } from '../../api/research'

const store = useDeepResearchStore()
const agentSettings = useAgentSettingsStore()
const browserSettings = useBrowserSettingsStore()
const configStore = useConfigIOStore()

let wsControl: ReturnType<typeof useWebSocket> | null = null

async function handleMcpFileChange(event: Event) {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  if (!file) return
  const config = await configStore.parseMcpFile(file)
  if (config) {
    store.mcpServerConfig = config
  }
}

function handleRun() {
  if (!store.researchTask.trim()) return

  store.setRunning(true)
  store.markdownContent = 'Starting research...'
  store.reportFile = null
  store.reportReady = false

  wsControl = useWebSocket({
    url: buildResearchWsUrl(),
    autoReconnect: false,

    onOpen: () => {
      wsControl?.send({
        type: 'start',
        topic: store.researchTask.trim(),
        resume_task_id: store.resumeTaskId || null,
        parallel_num: store.parallelNum,
        save_dir: store.saveDir,
        agent_settings: agentSettings.toObject(),
        browser_settings: browserSettings.toObject(),
        mcp_server_config: store.mcpServerConfig || null,
      })
    },

    onMessage: (event: MessageEvent) => {
      try {
        const msg = JSON.parse(event.data)
        switch (msg.type) {
          case 'progress':
            store.markdownContent = msg.content
            store.taskId = msg.task_id
            break
          case 'done':
            store.setRunning(false)
            store.markdownContent = msg.content
            store.reportFile = msg.report_file
            store.reportReady = true
            break
          case 'error':
            store.setRunning(false)
            store.markdownContent = `# Research Failed\n\n**Error:**\n\`\`\`\n${msg.message}\n\`\`\``
            break
        }
      } catch (e) {
        console.error('Failed to parse research WS message:', e)
      }
    },

    onClose: () => {
      if (store.isRunning) {
        store.setRunning(false)
      }
    },
  })

  wsControl.connect()
}

async function handleStop() {
  try {
    await researchApi.stop()
  } catch (e) {
    console.error('Error stopping research:', e)
  }
  wsControl?.disconnect()
  store.setRunning(false)
}
</script>

<template>
  <div class="deep-research-tab">
    <!-- MCP Config -->
    <div class="card">
      <div class="section-title">MCP Server Configuration</div>
      <div class="form-row">
        <div class="form-group flex-1">
          <label>MCP server JSON file</label>
          <input type="file" accept=".json" @change="handleMcpFileChange" />
        </div>
      </div>
      <div v-if="store.mcpServerConfig" class="form-group">
        <label>MCP server config</label>
        <textarea v-model="store.mcpServerConfig" rows="6" readonly class="code-area" />
      </div>
    </div>

    <!-- Research Task -->
    <div class="card">
      <div class="section-title">Research Task</div>
      <div class="form-group">
        <label>Research Task</label>
        <textarea v-model="store.researchTask" rows="5" :disabled="store.isRunning" />
      </div>
      <div class="form-row">
        <div class="form-group flex-1">
          <label>Resume Task ID</label>
          <input v-model="store.resumeTaskId" :disabled="store.isRunning" placeholder="Leave empty for new task" />
        </div>
        <div class="form-group" style="width: 120px">
          <label>Parallel Agent Num</label>
          <input type="number" v-model.number="store.parallelNum" :disabled="store.isRunning" min="1" max="10" />
        </div>
        <div class="form-group flex-1">
          <label>Research Save Dir</label>
          <input v-model="store.saveDir" :disabled="store.isRunning" />
        </div>
      </div>
    </div>

    <!-- Control Buttons -->
    <div class="control-row">
      <button class="btn-danger" :disabled="!store.isRunning" @click="handleStop">
        ⏹️ Stop
      </button>
      <button class="btn-primary" style="flex: 3" :disabled="store.isRunning" @click="handleRun">
        {{ store.isRunning ? '⏳ Running...' : '▶️ Run' }}
      </button>
    </div>

    <!-- Research Report -->
    <div class="card">
      <div class="section-title">Research Report</div>
      <div v-if="store.markdownContent" class="markdown-body" v-html="store.markdownContent" />
      <div v-if="store.reportReady" class="download-row">
        <span>Report is ready.</span>
        <a v-if="store.reportFile" :href="`/api/download/${encodeURIComponent(store.reportFile)}`" download class="btn-primary" style="text-decoration: none">
          Download Research Report
        </a>
      </div>
    </div>
  </div>
</template>

<style scoped>
.deep-research-tab {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.section-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 12px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.form-row {
  display: flex;
  gap: 12px;
  margin-bottom: 12px;
  align-items: flex-end;
}
.form-group { margin-bottom: 12px; }
.form-group.flex-1 { flex: 1; }
.form-group label {
  display: block;
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}
.form-group textarea, .form-group input {
  width: 100%;
  padding: 8px 12px;
  background-color: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius);
  font-size: 14px;
  font-family: var(--font-family);
}
.form-group textarea:focus, .form-group input:focus {
  outline: none;
  border-color: var(--accent-color);
}
.form-group textarea:disabled, .form-group input:disabled {
  opacity: 0.6;
}
.code-area {
  width: 100%;
  padding: 10px;
  background-color: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius);
  font-family: 'Courier New', monospace;
  font-size: 12px;
  resize: vertical;
}
.control-row {
  display: flex;
  gap: 8px;
}
.markdown-body {
  background-color: var(--bg-input);
  padding: 20px;
  border-radius: var(--radius);
  border: 1px solid var(--border-color);
  min-height: 200px;
  font-size: 14px;
  line-height: 1.7;
  overflow-x: auto;
}
.download-row {
  margin-top: 12px;
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 14px;
  color: var(--text-secondary);
}
</style>
