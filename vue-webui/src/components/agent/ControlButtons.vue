<script setup lang="ts">
import { ref } from 'vue'
import { useAgentRunStore } from '../../stores/agentRun'
import { useAgentSettingsStore } from '../../stores/agentSettings'
import { useBrowserSettingsStore } from '../../stores/browserSettings'
import { useAgentStream } from '../../composables/useAgentStream'
import { agentApi } from '../../api/agent'

const runStore = useAgentRunStore()
const agentSettings = useAgentSettingsStore()
const browserSettings = useBrowserSettingsStore()
const { startStream, stop, pause, resume, sendHelpResponse, disconnect } = useAgentStream()

const taskInput = ref('')

function handleSubmit(task: string) {
  if (runStore.isWaitingForHelp) {
    // Submit help response
    sendHelpResponse(task)
    runStore.isWaitingForHelp = false
    taskInput.value = ''
    return
  }

  if (runStore.isRunning && !runStore.isWaitingForHelp) {
    console.warn('Agent already running')
    return
  }

  // Start new task
  startStream(task, agentSettings.toObject(), browserSettings.toObject())
}

async function handleStop() {
  stop()
}

async function handlePauseResume() {
  if (runStore.isPaused) {
    resume()
  } else {
    pause()
  }
}

async function handleClear() {
  disconnect()
  try {
    await agentApi.clear()
  } catch {
    // Ignore errors
  }
  runStore.reset()
}

defineExpose({ handleSubmit })
</script>

<template>
  <div class="control-buttons">
    <button
      class="btn-danger"
      :disabled="!runStore.isRunning"
      @click="handleStop"
    >
      {{ runStore.isStopped ? '⏹️ Stopping...' : '⏹️ Stop' }}
    </button>

    <button
      class="btn-secondary"
      :disabled="!runStore.isRunning || runStore.isWaitingForHelp"
      @click="handlePauseResume"
    >
      {{ runStore.isPaused ? '▶️ Resume' : '⏸️ Pause' }}
    </button>

    <button
      class="btn-secondary"
      :disabled="runStore.isRunning"
      @click="handleClear"
    >
      🗑️ Clear
    </button>

    <button
      class="btn-primary submit-btn"
      :disabled="runStore.isRunning && !runStore.isWaitingForHelp"
      @click="$emit('requestSubmit')"
    >
      {{
        runStore.isWaitingForHelp
          ? '✔️ Submit Response'
          : runStore.isRunning
            ? '⏳ Running...'
            : '▶️ Submit Task'
      }}
    </button>
  </div>
</template>

<style scoped>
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

.submit-btn {
  flex: 3;
}

.btn-danger {
  flex: 2;
}

.btn-secondary {
  flex: 2;
}
</style>
