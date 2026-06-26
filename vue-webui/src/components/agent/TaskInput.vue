<script setup lang="ts">
import { computed } from 'vue'
import { useAgentRunStore } from '../../stores/agentRun'

const store = useAgentRunStore()

const taskText = defineModel<string>({ default: '' })

const placeholder = computed(() => {
  if (store.isWaitingForHelp) {
    return 'Agent needs help. Enter response and submit...'
  }
  if (store.isRunning) {
    return 'Agent is running...'
  }
  return 'Enter your task here or provide assistance when asked.'
})

const isInteractive = computed(() => {
  if (store.isWaitingForHelp) return true
  return !store.isRunning
})

const emit = defineEmits<{
  submit: [task: string]
}>()

function handleSubmit() {
  const text = taskText.value.trim()
  if (!text) return
  emit('submit', text)
  taskText.value = ''
}

function handleKeydown(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    handleSubmit()
  }
}
</script>

<template>
  <div class="task-input-area">
    <label>Your Task or Response</label>
    <textarea
      v-model="taskText"
      :placeholder="placeholder"
      :disabled="!isInteractive && !store.isWaitingForHelp"
      rows="3"
      @keydown="handleKeydown"
    />
  </div>
</template>

<style scoped>
.task-input-area {
  margin-bottom: 0;
}
.task-input-area label {
  display: block;
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 6px;
}
.task-input-area textarea {
  width: 100%;
  padding: 10px 14px;
  background-color: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius);
  font-size: 14px;
  font-family: var(--font-family);
  resize: vertical;
}
.task-input-area textarea:focus {
  outline: none;
  border-color: var(--accent-color);
  box-shadow: 0 0 0 1px var(--accent-color);
}
.task-input-area textarea:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>
