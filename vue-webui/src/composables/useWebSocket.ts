import { ref, onUnmounted } from 'vue'

export interface UseWebSocketOptions {
  url: string | (() => string)
  onMessage: (event: MessageEvent) => void
  onOpen?: (event: Event) => void
  onClose?: (event: CloseEvent) => void
  onError?: (event: Event) => void
  autoReconnect?: boolean
  reconnectDelay?: number
  maxReconnectAttempts?: number
}

export function useWebSocket(options: UseWebSocketOptions) {
  const ws = ref<WebSocket | null>(null)
  const isConnected = ref(false)
  const reconnectAttempts = ref(0)

  const {
    url,
    onMessage,
    onOpen,
    onClose,
    onError,
    autoReconnect = false,
    reconnectDelay = 3000,
    maxReconnectAttempts = 5,
  } = options

  let reconnectTimeout: ReturnType<typeof setTimeout> | null = null

  function connect() {
    const resolvedUrl = typeof url === 'function' ? url() : url

    try {
      ws.value = new WebSocket(resolvedUrl)
    } catch (e) {
      console.error('WebSocket creation failed:', e)
      return
    }

    ws.value.onopen = (event: Event) => {
      isConnected.value = true
      reconnectAttempts.value = 0
      onOpen?.(event)
    }

    ws.value.onmessage = (event: MessageEvent) => {
      onMessage(event)
    }

    ws.value.onclose = (event: CloseEvent) => {
      isConnected.value = false
      ws.value = null

      onClose?.(event)

      if (autoReconnect && reconnectAttempts.value < maxReconnectAttempts) {
        reconnectAttempts.value++
        console.log(
          `WebSocket closed. Reconnecting (${reconnectAttempts.value}/${maxReconnectAttempts}) in ${reconnectDelay}ms...`
        )
        reconnectTimeout = setTimeout(() => {
          connect()
        }, reconnectDelay)
      }
    }

    ws.value.onerror = (event: Event) => {
      console.error('WebSocket error:', event)
      onError?.(event)
    }
  }

  function send(data: string | Record<string, unknown>) {
    if (ws.value && isConnected.value) {
      const payload = typeof data === 'string' ? data : JSON.stringify(data)
      ws.value.send(payload)
    } else {
      console.warn('WebSocket not connected, cannot send message')
    }
  }

  function disconnect() {
    if (reconnectTimeout) {
      clearTimeout(reconnectTimeout)
      reconnectTimeout = null
    }
    if (ws.value) {
      ws.value.close(1000, 'Client disconnect')
      ws.value = null
    }
    isConnected.value = false
    reconnectAttempts.value = 0
  }

  onUnmounted(() => {
    disconnect()
  })

  return {
    ws,
    isConnected,
    reconnectAttempts,
    connect,
    send,
    disconnect,
  }
}
