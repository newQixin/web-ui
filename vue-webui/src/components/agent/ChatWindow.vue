<script setup lang="ts">
import { ref, watch, nextTick } from 'vue'
import { useAgentRunStore } from '../../stores/agentRun'
import ChatMessage from './ChatMessage.vue'

const store = useAgentRunStore()
const chatContainer = ref<HTMLElement | null>(null)

// Auto-scroll to bottom when new messages arrive
watch(
  () => store.chatHistory.length,
  async () => {
    await nextTick()
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  }
)
</script>

<template>
  <div class="chat-window">
    <div class="chat-header">Agent Interaction</div>
    <div ref="chatContainer" class="chat-messages">
      <div v-if="store.chatHistory.length === 0" class="empty-state">
        <p>Enter a task and click <strong>Submit Task</strong> to start an agent conversation.</p>
      </div>
      <ChatMessage
        v-for="(msg, idx) in store.chatHistory"
        :key="idx"
        :message="msg"
      />
    </div>
  </div>
</template>

<style scoped>
.chat-window {
  background-color: var(--bg-card);
  border-radius: var(--radius);
  border: 1px solid var(--border-color);
  overflow: hidden;
}

.chat-header {
  padding: 10px 16px;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-secondary);
  border-bottom: 1px solid var(--border-color);
  background-color: var(--bg-secondary);
}

.chat-messages {
  height: 600px;
  overflow-y: auto;
  padding: 16px;
}

.empty-state {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--text-muted);
  font-size: 14px;
}
</style>
