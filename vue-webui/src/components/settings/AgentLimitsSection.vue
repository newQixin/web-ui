<script setup lang="ts">
import { useAgentSettingsStore } from '../../stores/agentSettings'

const store = useAgentSettingsStore()

const toolCallingMethods = ['function_calling', 'json_mode', 'raw', 'auto', 'tools', 'None']
</script>

<template>
  <div class="card">
    <div class="section-title">Agent Limits</div>
    <div class="form-row">
      <div class="form-group flex-1">
        <label>Max Run Steps ({{ store.maxSteps }})</label>
        <input type="range" v-model.number="store.maxSteps" min="1" max="1000" step="1" />
      </div>
      <div class="form-group flex-1">
        <label>Max Number of Actions ({{ store.maxActions }})</label>
        <input type="range" v-model.number="store.maxActions" min="1" max="100" step="1" />
      </div>
    </div>
    <div class="form-row">
      <div class="form-group flex-1">
        <label>Max Input Tokens</label>
        <input type="number" v-model.number="store.maxInputTokens" />
      </div>
      <div class="form-group flex-1">
        <label>Tool Calling Method</label>
        <select v-model="store.toolCallingMethod">
          <option v-for="m in toolCallingMethods" :key="m" :value="m">{{ m }}</option>
        </select>
      </div>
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
.form-row {
  display: flex;
  gap: 12px;
  margin-bottom: 12px;
  align-items: flex-end;
}
.form-group { margin-bottom: 0; }
.form-group.flex-1 { flex: 1; }
.form-group label {
  display: block;
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}
.form-group select, .form-group input {
  width: 100%;
  padding: 8px 12px;
  background-color: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius);
  font-size: 14px;
}
.form-group select:focus, .form-group input:focus {
  outline: none;
  border-color: var(--accent-color);
}
</style>
