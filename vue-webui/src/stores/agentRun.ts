import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { ChatMessage, WsServerMessage } from '../types'

export const useAgentRunStore = defineStore('agentRun', () => {
  const isRunning = ref(false)
  const isPaused = ref(false)
  const isStopped = ref(false)
  const isWaitingForHelp = ref(false)
  const helpQuery = ref('')
  const taskId = ref<string | null>(null)
  const chatHistory = ref<ChatMessage[]>([])
  const screenshot = ref<string | null>(null)
  const stepNum = ref(0)
  const historyFile = ref<string | null>(null)
  const gifFile = ref<string | null>(null)
  const error = ref<string | null>(null)
  const summary = ref<string | null>(null)

  function addChatMessage(msg: ChatMessage) {
    chatHistory.value.push(msg)
  }

  function setRunning(val: boolean) {
    isRunning.value = val
    if (!val) {
      isPaused.value = false
      isStopped.value = false
    }
  }

  function handleServerMessage(msg: WsServerMessage) {
    switch (msg.type) {
      case 'status':
        isRunning.value = msg.running
        isPaused.value = msg.paused
        isStopped.value = msg.stopped
        break

      case 'step':
        stepNum.value = msg.step_num
        if (msg.screenshot) {
          screenshot.value = msg.screenshot
        }
        chatHistory.value.push(msg.message)
        break

      case 'help_request':
        isWaitingForHelp.value = true
        isPaused.value = true
        helpQuery.value = msg.query
        chatHistory.value.push({
          role: 'assistant',
          content: `**Need Help:** ${msg.query}\nPlease provide information or perform the required action, then type your response below.`,
        })
        break

      case 'done':
        setRunning(false)
        summary.value = msg.summary
        if (msg.history_file) historyFile.value = msg.history_file
        if (msg.gif_file) gifFile.value = msg.gif_file
        chatHistory.value.push({
          role: 'assistant',
          content: msg.summary,
        })
        break

      case 'error':
        setRunning(false)
        error.value = msg.message
        chatHistory.value.push({
          role: 'assistant',
          content: msg.message,
        })
        break

      case 'screenshot':
        screenshot.value = msg.data
        break
    }
  }

  function resetForNewTask(task: string) {
    error.value = null
    summary.value = null
    historyFile.value = null
    gifFile.value = null
    screenshot.value = null
    stepNum.value = 0
    isWaitingForHelp.value = false
    helpQuery.value = ''
    chatHistory.value.push({ role: 'user', content: task })
  }

  function reset() {
    setRunning(false)
    isWaitingForHelp.value = false
    helpQuery.value = ''
    taskId.value = null
    chatHistory.value = []
    screenshot.value = null
    stepNum.value = 0
    historyFile.value = null
    gifFile.value = null
    error.value = null
    summary.value = null
  }

  return {
    isRunning,
    isPaused,
    isStopped,
    isWaitingForHelp,
    helpQuery,
    taskId,
    chatHistory,
    screenshot,
    stepNum,
    historyFile,
    gifFile,
    error,
    summary,
    addChatMessage,
    setRunning,
    handleServerMessage,
    resetForNewTask,
    reset,
  }
})
