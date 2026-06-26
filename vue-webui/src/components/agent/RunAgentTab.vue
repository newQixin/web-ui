<script setup lang="ts">
import { ref } from 'vue'
import ChatWindow from './ChatWindow.vue'
import BrowserView from './BrowserView.vue'
import TaskInput from './TaskInput.vue'
import TaskOutputs from './TaskOutputs.vue'
import { useAgentRunStore } from '../../stores/agentRun'
import { useAgentSettingsStore } from '../../stores/agentSettings'
import { useBrowserSettingsStore } from '../../stores/browserSettings'
import { useAgentStream } from '../../composables/useAgentStream'
import { agentApi } from '../../api/agent'

const store = useAgentRunStore()
const agentSettings = useAgentSettingsStore()
const browserSettings = useBrowserSettingsStore()
const { startStream, stop, pause, resume, sendHelpResponse, disconnect } = useAgentStream()

const taskText = ref('')

function handleSubmit(task: string) {
  if (store.isWaitingForHelp) {
    sendHelpResponse(task)
    store.isWaitingForHelp = false
    return
  }

  if (store.isRunning) {
    console.warn('Agent already running, cannot start new task')
    return
  }

  startStream(task, agentSettings.toObject(), browserSettings.toObject())
}

async function handleStop() {
  stop()
}

async function handlePauseResume() {
  if (store.isPaused) {
    resume()
  } else {
    pause()
  }
}

async function handleClear() {
  disconnect()
  try { await agentApi.clear() } catch { /* ignore */ }
  store.reset()
  taskText.value = ''
}

function handleSubmitClick() {
  handleSubmit(taskText.value)
}
</script>

<template>
  <div class="run-agent-tab">
    <ChatWindow />
    <BrowserView />
    <TaskInput v-model="taskText" @submit="handleSubmit" />

    <div class="control-buttons">
      <button class="btn-danger" :disabled="!store.isRunning" @click="handleStop">
        {{ store.isStopped ? '⏹️ Stopping...' : '⏹️ Stop' }}
      </button>
      <button class="btn-secondary" :disabled="!store.isRunning || store.isWaitingForHelp" @click="handlePauseResume">
        {{ store.isPaused ? '▶️ Resume' : '⏸️ Pause' }}
      </button>
      <button class="btn-secondary" :disabled="store.isRunning" @click="handleClear">
        🗑️ Clear
      </button>
      <button
        class="btn-primary submit-btn"
        :disabled="store.isRunning && !store.isWaitingForHelp"
        @click="handleSubmitClick"
      >
        {{
          store.isWaitingForHelp
            ? '✔️ Submit Response'
            : store.isRunning
              ? '⏳ Running...'
              : '▶️ Submit Task'
        }}
      </button>
    </div>

    <TaskOutputs />
  </div>
</template>

<style scoped>
.run-agent-tab {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.control-buttons {
  display: flex;
  gap: 8px;
  align-items: center;
}
.control-buttons button {
  padding: 10px 20px;
  font-size: 14px;
  white-space: nowrap;
}
.submit-btn { flex: 3; }
.btn-danger { flex: 2; }
.btn-secondary { flex: 2; }
</style>
