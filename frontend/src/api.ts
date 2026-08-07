import type {
  FrameworkResponse,
  PipelineResponse,
  PositiveStackResponse,
  ScreenResponse,
  SectorsResponse,
  StockDetailResponse,
  StrategyId,
  StrategyMeta,
} from './types'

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

export function fetchFramework() {
  return request<FrameworkResponse>('/api/framework')
}

export function fetchSectors(tier?: number) {
  const q = tier ? `?tier=${tier}` : ''
  return request<SectorsResponse>(`/api/sectors${q}`)
}

export function fetchSectorDetail(id: string) {
  return request<{ sector: import('./types').Sector; linked_policies: import('./types').Policy[] }>(
    `/api/sectors/${id}`,
  )
}

export function runScreen(params: {
  strategy: StrategyId
  limit?: number
  min_score?: number
  tier_max?: number | null
  refresh?: boolean
}) {
  return request<ScreenResponse>('/api/screen', {
    method: 'POST',
    body: JSON.stringify({
      strategy: params.strategy,
      limit: params.limit ?? 25,
      min_score: params.min_score ?? 55,
      tier_max: params.tier_max ?? null,
      refresh: params.refresh ?? false,
    }),
  })
}

export function runPipeline(strategy: StrategyId, refresh = false) {
  return request<PipelineResponse>(
    `/api/pipeline/${strategy}?refresh=${refresh ? 'true' : 'false'}`,
  )
}

export function fetchStock(symbol: string, strategy: StrategyId = 'buy_hold') {
  return request<StockDetailResponse>(`/api/stock/${symbol}?strategy=${strategy}`)
}

export function fetchPositiveStack() {
  return request<PositiveStackResponse>('/api/positive-stack')
}

export function csvUrl(strategy: StrategyId, limit = 25, minScore = 55) {
  return `${API_BASE}/api/screen/${strategy}/csv?limit=${limit}&min_score=${minScore}`
}
