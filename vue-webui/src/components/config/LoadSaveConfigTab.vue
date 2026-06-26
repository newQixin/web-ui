<script setup lang="ts">
import { ref } from 'vue'
import { useConfigIOStore } from '../../stores/configIO'

const store = useConfigIOStore()

const fileInput = ref<HTMLInputElement | null>(null)

async function handleSave() {
  await store.saveConfig()
}

async function handleLoad() {
  const file = fileInput.value?.files?.[0]
  if (!file) {
    store.status = 'Please select a JSON file first.'
    return
  }
  await store.loadConfig(file)
}
</script>

<template>
  <div class="config-tab">
    <div class="card">
      <div class="section-title">Configuration Management</div>

      <div class="form-group">
        <label>Load UI Settings from JSON</label>
        <input ref="fileInput" type="file" accept=".json" />
      </div>

      <div class="button-row">
        <button class="btn-primary" @click="handleLoad" :disabled="store.isProcessing">
          Load Config
        </button>
        <button class="btn-primary" @click="handleSave" :disabled="store.isProcessing">
          Save UI Settings
        </button>
      </div>

      <div class="form-group">
        <label>Status</label>
        <textarea
          :value="store.status"
          rows="2"
          readonly
          class="status-area"
          placeholder="Status messages will appear here..."
        />
      </div>
    </div>
  </div>
</template>

<style scoped>
.config-tab {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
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
.button-row {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}
.status-area {
  width: 100%;
  padding: 10px;
  background-color: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius);
  font-size: 13px;
  resize: none;
}
</style>
