<script setup lang="ts">
import { useAgentRunStore } from '../../stores/agentRun'

const store = useAgentRunStore()
</script>

<template>
  <div v-if="store.screenshot" class="browser-view">
    <div class="browser-header">Browser Live View (Headless Mode)</div>
    <div class="browser-content">
      <img
        :src="'data:image/jpeg;base64,' + store.screenshot"
        alt="Browser Screenshot"
        class="screenshot-img"
      />
    </div>
  </div>
</template>

<style scoped>
.browser-view {
  background-color: var(--bg-card);
  border-radius: var(--radius);
  border: 1px solid var(--border-color);
  overflow: hidden;
}

.browser-header {
  padding: 8px 16px;
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  border-bottom: 1px solid var(--border-color);
  background-color: var(--bg-secondary);
}

.browser-content {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 200px;
  background-color: #000;
  padding: 10px;
}

.screenshot-img {
  max-width: 100%;
  max-height: 60vh;
  border: 1px solid #333;
  border-radius: 4px;
  object-fit: contain;
}
</style>
