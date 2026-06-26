<script setup lang="ts">
import { useAgentRunStore } from '../../stores/agentRun'
import { configApi } from '../../api/config'

const store = useAgentRunStore()
</script>

<template>
  <div v-if="store.historyFile || store.gifFile" class="task-outputs">
    <h3>Task Outputs</h3>
    <div class="output-items">
      <div v-if="store.historyFile" class="output-item">
        <span class="output-label">Agent History JSON</span>
        <a :href="configApi.getDownloadUrl(store.historyFile)" download class="btn-primary download-btn">
          Download History
        </a>
      </div>
      <div v-if="store.gifFile" class="output-item">
        <span class="output-label">Task Recording GIF</span>
        <a :href="configApi.getDownloadUrl(store.gifFile)" download class="btn-primary download-btn">
          Download GIF
        </a>
        <img
          v-if="store.gifFile"
          :src="configApi.getDownloadUrl(store.gifFile)"
          alt="Task Recording"
          class="gif-preview"
        />
      </div>
    </div>
  </div>
</template>

<style scoped>
.task-outputs {
  background-color: var(--bg-card);
  border-radius: var(--radius);
  padding: 16px;
  border: 1px solid var(--border-color);
}

.task-outputs h3 {
  font-size: 15px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 12px;
}

.output-items {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.output-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
  align-items: flex-start;
}

.output-label {
  font-size: 13px;
  color: var(--text-secondary);
}

.download-btn {
  text-decoration: none;
  display: inline-block;
}

.gif-preview {
  max-width: 400px;
  max-height: 300px;
  border-radius: 4px;
  border: 1px solid var(--border-color);
}
</style>
