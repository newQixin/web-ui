<script setup lang="ts">
import { computed } from 'vue'
import { useAgentSettingsStore } from '../../stores/agentSettings'
import { config } from '../../utils/providerConfig'

const store = useAgentSettingsStore()

const providers = computed(() => Object.keys(config.model_names))

const isOllama = computed(() => store.plannerLlmProvider === 'ollama')
</script>

<template>
  <div class="card">
    <div class="section-title">Planner LLM Settings (Optional)</div>
    <div class="form-row">
      <div class="form-group flex-1">
        <label>Planner LLM Provider</label>
        <select v-model="store.plannerLlmProvider">
          <option value="">-- None --</option>
          <option v-for="p in providers" :key="p" :value="p">{{ p }}</option>
        </select>
      </div>
      <div class="form-group flex-1">
        <label>Planner LLM Model Name</label>
        <select v-model="store.plannerLlmModelName" :disabled="!store.plannerLlmProvider">
          <option v-for="m in store.plannerModelChoices" :key="m" :value="m">{{ m }}</option>
        </select>
      </div>
    </div>
    <div class="form-row">
      <div class="form-group flex-1">
        <label>Planner LLM Temperature ({{ store.plannerLlmTemperature }})</label>
        <input type="range" v-model.number="store.plannerLlmTemperature" min="0" max="2" step="0.1" />
      </div>
      <div class="form-group">
        <label class="checkbox-label">
          <input type="checkbox" v-model="store.plannerUseVision" />
          Use Vision (Planner LLM)
        </label>
      </div>
      <div v-if="isOllama" class="form-group flex-1">
        <label>Ollama Context Length ({{ store.plannerOllamaNumCtx }})</label>
        <input type="range" v-model.number="store.plannerOllamaNumCtx" min="256" max="65536" step="1" />
      </div>
    </div>
    <div class="form-row">
      <div class="form-group flex-1">
        <label>Base URL</label>
        <input v-model="store.plannerLlmBaseUrl" placeholder="API endpoint URL (if required)" />
      </div>
      <div class="form-group flex-1">
        <label>API Key</label>
        <input v-model="store.plannerLlmApiKey" type="password" placeholder="Your API key (leave blank to use .env)" />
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
.checkbox-label {
  display: flex !important;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  padding-top: 20px;
}
.checkbox-label input[type="checkbox"] {
  width: 16px;
  height: 16px;
  accent-color: var(--accent-color);
}
</style>
