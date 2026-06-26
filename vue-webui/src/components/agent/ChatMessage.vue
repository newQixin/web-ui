<script setup lang="ts">
import { computed } from 'vue'
import { marked } from 'marked'
import type { ChatMessage as ChatMessageType } from '../../types'

const props = defineProps<{
  message: ChatMessageType
}>()

const isUser = computed(() => props.message.role === 'user')

const renderedContent = computed(() => {
  try {
    // Configure marked for safe rendering
    marked.setOptions({ breaks: true, gfm: true })
    return marked.parse(props.message.content) as string
  } catch {
    return props.message.content
  }
})
</script>

<template>
  <div :class="['chat-message', { user: isUser, assistant: !isUser }]">
    <div class="message-role">
      {{ isUser ? 'You' : '🤖 Agent' }}
    </div>
    <div class="message-content" v-html="renderedContent" />
  </div>
</template>

<style scoped>
.chat-message {
  margin-bottom: 16px;
  padding: 12px 16px;
  border-radius: var(--radius);
}

.chat-message.user {
  background-color: rgba(59, 130, 246, 0.1);
  border: 1px solid rgba(59, 130, 246, 0.2);
}

.chat-message.assistant {
  background-color: var(--bg-input);
  border: 1px solid var(--border-color);
}

.message-role {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-muted);
  margin-bottom: 6px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.message-content {
  font-size: 14px;
  line-height: 1.6;
  color: var(--text-primary);
  word-wrap: break-word;
}

.message-content :deep(pre) {
  background-color: #0d1117;
  border-radius: 6px;
  padding: 12px;
  overflow-x: auto;
  margin: 8px 0;
  font-size: 12px;
  border: 1px solid var(--border-color);
}

.message-content :deep(code) {
  font-family: 'Courier New', monospace;
  font-size: 12px;
}

.message-content :deep(img) {
  max-width: 800px;
  max-height: 600px;
  object-fit: contain;
  border-radius: 4px;
  margin: 8px 0;
  border: 1px solid var(--border-color);
}

.message-content :deep(p) {
  margin: 4px 0;
}

.message-content :deep(strong) {
  color: var(--accent-color);
}
</style>
