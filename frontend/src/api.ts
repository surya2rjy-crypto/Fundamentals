import type { ScreenResponse, StrategyId, StrategyMeta } from './types'

const API_BASE = import.meta.env.VITE_API_BASE ?? ''

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(init?.headers ?? {}) },
    ...init,
  })
  if (!response.ok) {
    const text = await response.text()
    throw new Error(text || `Request failed (${response.status})`)
  }
  return response.json() as Promise<T>
}

export function fetchStrategies() {
  return request<{ strategies: StrategyMeta[] }>('/api/strategies')
}

export function runScreen(params: {
  strategy: StrategyId
  limit?: number
  min_score?: number
  refresh?: boolean
}) {
  return request<ScreenResponse>('/api/screen', {
    method: 'POST',
    body: JSON.stringify({
      strategy: params.strategy,
      limit: params.limit ?? 25,
      min_score: params.min_score ?? 55,
      refresh: params.refresh ?? false,
    }),
  })
}
