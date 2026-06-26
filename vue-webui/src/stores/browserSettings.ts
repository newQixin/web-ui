import { defineStore } from 'pinia'
import { ref } from 'vue'
import { DEFAULT_BROWSER_SETTINGS } from '../types'
import type { BrowserSettings } from '../types'

export const useBrowserSettingsStore = defineStore('browserSettings', () => {
  const browserBinaryPath = ref(DEFAULT_BROWSER_SETTINGS.browser_binary_path)
  const browserUserDataDir = ref(DEFAULT_BROWSER_SETTINGS.browser_user_data_dir)
  const useOwnBrowser = ref(DEFAULT_BROWSER_SETTINGS.use_own_browser)
  const keepBrowserOpen = ref(DEFAULT_BROWSER_SETTINGS.keep_browser_open)
  const headless = ref(DEFAULT_BROWSER_SETTINGS.headless)
  const disableSecurity = ref(DEFAULT_BROWSER_SETTINGS.disable_security)
  const windowW = ref(DEFAULT_BROWSER_SETTINGS.window_w)
  const windowH = ref(DEFAULT_BROWSER_SETTINGS.window_h)
  const cdpUrl = ref(DEFAULT_BROWSER_SETTINGS.cdp_url)
  const wssUrl = ref(DEFAULT_BROWSER_SETTINGS.wss_url)
  const saveRecordingPath = ref(DEFAULT_BROWSER_SETTINGS.save_recording_path)
  const saveTracePath = ref(DEFAULT_BROWSER_SETTINGS.save_trace_path)
  const saveAgentHistoryPath = ref(DEFAULT_BROWSER_SETTINGS.save_agent_history_path)
  const saveDownloadPath = ref(DEFAULT_BROWSER_SETTINGS.save_download_path)

  function toObject(): BrowserSettings {
    return {
      browser_binary_path: browserBinaryPath.value,
      browser_user_data_dir: browserUserDataDir.value,
      use_own_browser: useOwnBrowser.value,
      keep_browser_open: keepBrowserOpen.value,
      headless: headless.value,
      disable_security: disableSecurity.value,
      window_w: windowW.value,
      window_h: windowH.value,
      cdp_url: cdpUrl.value,
      wss_url: wssUrl.value,
      save_recording_path: saveRecordingPath.value,
      save_trace_path: saveTracePath.value,
      save_agent_history_path: saveAgentHistoryPath.value,
      save_download_path: saveDownloadPath.value,
    }
  }

  function fromObject(settings: Partial<BrowserSettings>) {
    if (settings.browser_binary_path !== undefined) browserBinaryPath.value = settings.browser_binary_path
    if (settings.browser_user_data_dir !== undefined) browserUserDataDir.value = settings.browser_user_data_dir
    if (settings.use_own_browser !== undefined) useOwnBrowser.value = settings.use_own_browser
    if (settings.keep_browser_open !== undefined) keepBrowserOpen.value = settings.keep_browser_open
    if (settings.headless !== undefined) headless.value = settings.headless
    if (settings.disable_security !== undefined) disableSecurity.value = settings.disable_security
    if (settings.window_w !== undefined) windowW.value = settings.window_w
    if (settings.window_h !== undefined) windowH.value = settings.window_h
    if (settings.cdp_url !== undefined) cdpUrl.value = settings.cdp_url
    if (settings.wss_url !== undefined) wssUrl.value = settings.wss_url
    if (settings.save_recording_path !== undefined) saveRecordingPath.value = settings.save_recording_path
    if (settings.save_trace_path !== undefined) saveTracePath.value = settings.save_trace_path
    if (settings.save_agent_history_path !== undefined) saveAgentHistoryPath.value = settings.save_agent_history_path
    if (settings.save_download_path !== undefined) saveDownloadPath.value = settings.save_download_path
  }

  return {
    browserBinaryPath, browserUserDataDir,
    useOwnBrowser, keepBrowserOpen, headless, disableSecurity,
    windowW, windowH,
    cdpUrl, wssUrl,
    saveRecordingPath, saveTracePath, saveAgentHistoryPath, saveDownloadPath,
    toObject, fromObject,
  }
})
