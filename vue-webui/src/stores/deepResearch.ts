import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useDeepResearchStore = defineStore('deepResearch', () => {
  const isRunning = ref(false)
  const taskId = ref<string | null>(null)
  const resumeTaskId = ref('')
  const researchTask = ref('Give me a detailed travel plan to Switzerland from June 1st to 10th.')
  const parallelNum = ref(1)
  const saveDir = ref('./tmp/deep_research')
  const markdownContent = ref('# Report will appear here...')
  const reportFile = ref<string | null>(null)
  const reportReady = ref(false)
  const mcpServerConfig = ref('')

  function setRunning(val: boolean) {
    isRunning.value = val
  }

  function reset() {
    isRunning.value = false
    taskId.value = null
    reportFile.value = null
    reportReady.value = false
  }

  return {
    isRunning,
    taskId,
    resumeTaskId,
    researchTask,
    parallelNum,
    saveDir,
    markdownContent,
    reportFile,
    reportReady,
    mcpServerConfig,
    setRunning,
    reset,
  }
})
