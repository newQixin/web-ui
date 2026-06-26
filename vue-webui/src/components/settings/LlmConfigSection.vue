<script setup lang="ts">
import { computed } from 'vue'
import { useAgentSettingsStore } from '../../stores/agentSettings'
import { config } from '../../utils/providerConfig'

const store = useAgentSettingsStore()

const providers = computed(() => Object.keys(config.model_names))

const isOllama = computed(() => store.llmProvider === 'ollama')
</script>

<template>
  <div class="card">
    <div class="section-title">LLM Settings</div>
    <div class="form-row">
      <div class="form-group flex-1">
        <label>LLM Provider</label>
        <select v-model="store.llmProvider">
          <option v-for="p in providers" :key="p" :value="p">{{ p }}</option>
        </select>
      </div>
      <div class="form-group flex-1">
        <label>LLM Model Name</label>
        <select v-model="store.llmModelName">
          <option v-if="store.modelChoicesLoading" disabled>Loading...</option>
          <option v-for="m in store.modelChoices" :key="m" :value="m">{{ m }}</option>
        </select>
        <small v-if="!store.modelChoices.length && !store.modelChoicesLoading" class="hint">
          Type a custom model name in the dropdown or select a provider first
        </small>
      </div>
    </div>
    <div class="form-row">
      <div class="form-group flex-1">
        <label>LLM Temperature ({{ store.llmTemperature }})</label>
        <input
          type="range"
          v-model.number="store.llmTemperature"
          min="0"
          max="2"
          step="0.1"
        />
      </div>
      <div class="form-group">
        <label class="checkbox-label">
          <input type="checkbox" v-model="store.useVision" />
          Use Vision
        </label>
      </div>
      <div v-if="isOllama" class="form-group flex-1">
        <label>Ollama Context Length ({{ store.ollamaNumCtx }})</label>
        <input
          type="range"
          v-model.number="store.ollamaNumCtx"
          min="256"
          max="65536"
          step="1"
        />
      </div>
    </div>
    <div class="form-row">
      <div class="form-group flex-1">
        <label>Base URL</label>
        <input v-model="store.llmBaseUrl" placeholder="API endpoint URL (if required)" />
      </div>
      <div class="form-group flex-1">
        <label>API Key</label>
        <input v-model="store.llmApiKey" type="password" placeholder="Your API key (leave blank to use .env)" />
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

.form-group {
  margin-bottom: 0;
}

.form-group.flex-1 {
  flex: 1;
}

.form-group label {
  display: block;
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

.form-group select,
.form-group input {
  width: 100%;
  padding: 8px 12px;
  background-color: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius);
  font-size: 14px;
}

.form-group select:focus,
.form-group input:focus {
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

.hint {
  color: var(--text-muted);
  font-size: 12px;
}
</style>
