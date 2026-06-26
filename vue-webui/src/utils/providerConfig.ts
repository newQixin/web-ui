// Provider configuration — mirrors src/utils/config.py
// This is loaded dynamically from the backend API at runtime,
// but we provide static defaults for initial render.

export interface ProviderModels {
  [provider: string]: string[]
}

export const config: { model_names: ProviderModels } = {
  model_names: {
    openai: ['gpt-4o', 'gpt-4o-mini', 'gpt-4-turbo', 'o1', 'o1-mini', 'o3-mini'],
    anthropic: ['claude-sonnet-4-6', 'claude-opus-4-8', 'claude-haiku-4-5', 'claude-fable-5'],
    deepseek: ['deepseek-chat', 'deepseek-reasoner'],
    google: ['gemini-2.5-pro', 'gemini-2.5-flash', 'gemini-2.0-flash'],
    ollama: ['llama3.1', 'qwen2.5', 'deepseek-r1'],
    azure_openai: ['gpt-4o', 'gpt-4o-mini'],
    alibaba: ['qwen-max', 'qwen-plus'],
    mistral: ['mistral-large', 'mistral-medium', 'mistral-small'],
    moonshot: ['moonshot-v1-8k', 'moonshot-v1-32k'],
    unbound: [],
    siliconflow: ['deepseek-v3', 'qwen2.5-72b'],
    grok: ['grok-3'],
    ibm: ['granite-3-8b'],
    bedrock: ['claude', 'llama3'],
    modelscope: ['qwen-max'],
  },
}
