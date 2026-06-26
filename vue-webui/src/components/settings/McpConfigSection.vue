<script setup lang="ts">
import { useAgentSettingsStore } from '../../stores/agentSettings'
import { useConfigIOStore } from '../../stores/configIO'

const agentStore = useAgentSettingsStore()
const configStore = useConfigIOStore()

async function handleMcpFileChange(event: Event) {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  if (!file) return

  const config = await configStore.parseMcpFile(file)
  if (config) {
    agentStore.mcpServerConfig = config
  }
}
</script>

<template>
  <div class="card">
    <div class="section-title">MCP Server Configuration</div>
    <div class="form-group">
      <label>MCP server JSON file</label>
      <input
        type="file"
        accept=".json"
        @change="handleMcpFileChange"
      />
    </div>
    <div v-if="agentStore.mcpServerConfig" class="form-group">
      <label>MCP server config</label>
      <textarea
        v-model="agentStore.mcpServerConfig"
        rows="6"
        readonly
        class="code-area"
      />
    </div>
  </div>
</template>

<style scoped>
.section-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 12px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.form-group {
  margin-bottom: 12px;
}
.form-group label {
  display: block;
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}
.form-group input[type="file"] {
  width: 100%;
  padding: 8px;
  background-color: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius);
  font-size: 14px;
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
</style>
