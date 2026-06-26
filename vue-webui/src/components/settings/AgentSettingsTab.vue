<script setup lang="ts">
import { useAgentSettingsStore } from '../../stores/agentSettings'
import LlmConfigSection from './LlmConfigSection.vue'
import PlannerLlmSection from './PlannerLlmSection.vue'
import McpConfigSection from './McpConfigSection.vue'
import AgentLimitsSection from './AgentLimitsSection.vue'

const store = useAgentSettingsStore()
</script>

<template>
  <div class="agent-settings-tab">
    <!-- System Prompt -->
    <div class="card">
      <div class="section-title">System Prompt</div>
      <div class="form-group">
        <label>Override system prompt</label>
        <textarea
          v-model="store.overrideSystemPrompt"
          rows="4"
          placeholder="Override the default system prompt..."
        />
      </div>
      <div class="form-group">
        <label>Extend system prompt</label>
        <textarea
          v-model="store.extendSystemPrompt"
          rows="4"
          placeholder="Extend the default system prompt..."
        />
      </div>
    </div>

    <!-- MCP Config -->
    <McpConfigSection />

    <!-- LLM Config -->
    <LlmConfigSection />

    <!-- Planner LLM Config -->
    <PlannerLlmSection />

    <!-- Agent Limits -->
    <AgentLimitsSection />
  </div>
</template>

<style scoped>
.agent-settings-tab {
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

.form-group textarea,
.form-group input,
.form-group select {
  width: 100%;
  padding: 8px 12px;
  background-color: var(--bg-input);
  color: var(--text-primary);
  border: 1px solid var(--border-color);
  border-radius: var(--radius);
  font-size: 14px;
  font-family: var(--font-family);
}

.form-group textarea:focus,
.form-group input:focus,
.form-group select:focus {
  outline: none;
  border-color: var(--accent-color);
}
</style>
