<script setup lang="ts">
import { useBrowserSettingsStore } from '../../stores/browserSettings'
import { agentApi } from '../../api/agent'

const store = useBrowserSettingsStore()

async function onBrowserConfigChange() {
  // Close browser when critical settings change
  try {
    await agentApi.stop()
  } catch {
    // Agent may not be running, that's fine
  }
}
</script>

<template>
  <div class="browser-settings-tab">
    <!-- Browser Path -->
    <div class="card">
      <div class="section-title">Browser Path</div>
      <div class="form-row">
        <div class="form-group flex-1">
          <label>Browser Binary Path</label>
          <input v-model="store.browserBinaryPath" placeholder="e.g. '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'" />
        </div>
        <div class="form-group flex-1">
          <label>Browser User Data Dir</label>
          <input v-model="store.browserUserDataDir" placeholder="Leave empty for default user data" />
        </div>
      </div>
    </div>

    <!-- Browser Behavior -->
    <div class="card">
      <div class="section-title">Browser Behavior</div>
      <div class="form-row checkboxes">
        <label class="checkbox-label">
          <input type="checkbox" v-model="store.useOwnBrowser" @change="onBrowserConfigChange" />
          Use Own Browser
        </label>
        <label class="checkbox-label">
          <input type="checkbox" v-model="store.keepBrowserOpen" @change="onBrowserConfigChange" />
          Keep Browser Open
        </label>
        <label class="checkbox-label">
          <input type="checkbox" v-model="store.headless" @change="onBrowserConfigChange" />
          Headless Mode
        </label>
        <label class="checkbox-label">
          <input type="checkbox" v-model="store.disableSecurity" @change="onBrowserConfigChange" />
          Disable Security
        </label>
      </div>
    </div>

    <!-- Window Size -->
    <div class="card">
      <div class="section-title">Window Size</div>
      <div class="form-row">
        <div class="form-group flex-1">
          <label>Window Width</label>
          <input type="number" v-model.number="store.windowW" />
        </div>
        <div class="form-group flex-1">
          <label>Window Height</label>
          <input type="number" v-model.number="store.windowH" />
        </div>
      </div>
    </div>

    <!-- Remote Debugging -->
    <div class="card">
      <div class="section-title">Remote Debugging</div>
      <div class="form-row">
        <div class="form-group flex-1">
          <label>CDP URL</label>
          <input v-model="store.cdpUrl" placeholder="CDP URL for remote debugging" />
        </div>
        <div class="form-group flex-1">
          <label>WSS URL</label>
          <input v-model="store.wssUrl" placeholder="WSS URL for remote debugging" />
        </div>
      </div>
    </div>

    <!-- Save Paths -->
    <div class="card">
      <div class="section-title">Save Paths</div>
      <div class="form-row">
        <div class="form-group flex-1">
          <label>Recording Path</label>
          <input v-model="store.saveRecordingPath" placeholder="e.g. ./tmp/record_videos" />
        </div>
        <div class="form-group flex-1">
          <label>Trace Path</label>
          <input v-model="store.saveTracePath" placeholder="e.g. ./tmp/traces" />
        </div>
      </div>
      <div class="form-row">
        <div class="form-group flex-1">
          <label>Agent History Save Path</label>
          <input v-model="store.saveAgentHistoryPath" />
        </div>
        <div class="form-group flex-1">
          <label>Save Directory for browser downloads</label>
          <input v-model="store.saveDownloadPath" />
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.browser-settings-tab {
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
.form-row {
  display: flex;
  gap: 12px;
  margin-bottom: 12px;
  align-items: flex-end;
}
.form-row.checkboxes {
  flex-wrap: wrap;
  gap: 16px;
}
.form-group { margin-bottom: 0; }
.form-group.flex-1 { flex: 1; }
.form-group label {
  display: block;
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}
.form-group input {
  width: 100%;
  padding: 8px 12px;
  background-color: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius);
  font-size: 14px;
}
.form-group input:focus {
  outline: none;
  border-color: var(--accent-color);
}
.checkbox-label {
  display: flex !important;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  font-size: 14px;
  color: var(--text-primary);
}
.checkbox-label input[type="checkbox"] {
  width: 16px;
  height: 16px;
  accent-color: var(--accent-color);
}
</style>
