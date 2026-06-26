<script setup lang="ts">
import { ref } from 'vue'
import AgentSettingsTab from '../settings/AgentSettingsTab.vue'
import BrowserSettingsTab from '../browser/BrowserSettingsTab.vue'
import RunAgentTab from '../agent/RunAgentTab.vue'
import DeepResearchTab from '../research/DeepResearchTab.vue'
import LoadSaveConfigTab from '../config/LoadSaveConfigTab.vue'

const tabs = [
  { id: 'agent-settings', label: '⚙️ Agent Settings', component: 'agent-settings' },
  { id: 'browser-settings', label: '🌐 Browser Settings', component: 'browser-settings' },
  { id: 'run-agent', label: '🤖 Run Agent', component: 'run-agent' },
  { id: 'agent-marketplace', label: '🎁 Agent Marketplace', component: 'agent-marketplace' },
  { id: 'config-io', label: '📁 Load & Save Config', component: 'config-io' },
]

const activeTab = ref('agent-settings')
const marketplaceSubTab = ref('deep-research')
</script>

<template>
  <div class="tabs-wrapper">
    <!-- Tab bar -->
    <div class="tab-bar">
      <button
        v-for="tab in tabs"
        :key="tab.id"
        :class="['tab-btn', { active: activeTab === tab.id }]"
        @click="activeTab = tab.id"
      >
        {{ tab.label }}
      </button>
    </div>

    <!-- Tab content -->
    <div class="tab-content">
      <div v-show="activeTab === 'agent-settings'">
        <AgentSettingsTab />
      </div>

      <div v-show="activeTab === 'browser-settings'">
        <BrowserSettingsTab />
      </div>

      <div v-show="activeTab === 'run-agent'">
        <RunAgentTab />
      </div>

      <div v-show="activeTab === 'agent-marketplace'">
        <h3 class="tab-header">Agents built on Browser-Use</h3>
        <div class="sub-tab-bar">
          <button
            :class="['sub-tab-btn', { active: marketplaceSubTab === 'deep-research' }]"
            @click="marketplaceSubTab = 'deep-research'"
          >
            Deep Research
          </button>
        </div>
        <div class="sub-tab-content">
          <div v-show="marketplaceSubTab === 'deep-research'">
            <DeepResearchTab />
          </div>
        </div>
      </div>

      <div v-show="activeTab === 'config-io'">
        <LoadSaveConfigTab />
      </div>
    </div>
  </div>
</template>

<style scoped>
.tabs-wrapper {
  background-color: var(--bg-secondary);
  border-radius: var(--radius);
  overflow: hidden;
}

.tab-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 2px;
  padding: 8px 8px 0 8px;
  background-color: var(--bg-primary);
  border-bottom: 1px solid var(--border-color);
}

.tab-btn {
  padding: 10px 18px;
  background-color: transparent;
  color: var(--text-secondary);
  border: none;
  border-radius: 6px 6px 0 0;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.15s ease;
  cursor: pointer;
}

.tab-btn:hover {
  color: var(--text-primary);
  background-color: rgba(255, 255, 255, 0.05);
}

.tab-btn.active {
  color: var(--text-primary);
  background-color: var(--bg-secondary);
  border-bottom: 2px solid var(--accent-color);
}

.tab-content {
  padding: 20px;
}

.tab-header {
  text-align: center;
  margin-bottom: 15px;
  font-size: 1.1em;
  color: var(--text-secondary);
}

.sub-tab-bar {
  display: flex;
  gap: 4px;
  margin-bottom: 15px;
}

.sub-tab-btn {
  padding: 6px 14px;
  background-color: transparent;
  color: var(--text-secondary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius);
  font-size: 13px;
  cursor: pointer;
}

.sub-tab-btn.active {
  color: var(--text-primary);
  background-color: var(--bg-card);
  border-color: var(--accent-color);
}

.sub-tab-content {
  padding: 10px 0;
}
</style>
