import { useAgentRunStore } from '../stores/agentRun'
import { useWebSocket } from './useWebSocket'
import { buildAgentWsUrl } from '../api/agent'
import type { WsServerMessage, AgentSettings, BrowserSettings } from '../types'

/**
 * Composable for managing the agent execution WebSocket stream.
 * Handles connecting, disconnecting, and processing incoming messages.
 */
export function useAgentStream() {
  const store = useAgentRunStore()

  let wsControl: ReturnType<typeof useWebSocket> | null = null

  function startStream(task: string, agentSettings: AgentSettings, browserSettings: BrowserSettings) {
    // Close any existing connection
    if (wsControl) {
      wsControl.disconnect()
    }

    store.resetForNewTask(task)

    wsControl = useWebSocket({
      url: buildAgentWsUrl(),
      autoReconnect: false,

      onOpen: () => {
        // Send the start message with task and settings
        wsControl?.send({
          type: 'start',
          task,
          agent_settings: agentSettings as unknown as Record<string, unknown>,
          browser_settings: browserSettings as unknown as Record<string, unknown>,
        })
      },

      onMessage: (event: MessageEvent) => {
        try {
          const msg: WsServerMessage = JSON.parse(event.data)
          store.handleServerMessage(msg)
        } catch (e) {
          console.error('Failed to parse WebSocket message:', e)
        }
      },

      onClose: (_event: CloseEvent) => {
        // Only set not running if it wasn't a normal completion
        if (store.isRunning) {
          store.setRunning(false)
        }
      },

      onError: (_event: Event) => {
        store.setRunning(false)
        store.addChatMessage({
          role: 'assistant',
          content: '**Connection Error:** WebSocket connection failed.',
        })
      },
    })

    wsControl.connect()
    store.setRunning(true)
  }

  function stop() {
    wsControl?.send({ type: 'stop' })
  }

  function pause() {
    wsControl?.send({ type: 'pause' })
  }

  function resume() {
    wsControl?.send({ type: 'resume' })
  }

  function sendHelpResponse(response: string) {
    wsControl?.send({ type: 'help_response', response })
  }

  function disconnect() {
    wsControl?.disconnect()
    store.reset()
  }

  return {
    startStream,
    stop,
    pause,
    resume,
    sendHelpResponse,
    disconnect,
  }
}
