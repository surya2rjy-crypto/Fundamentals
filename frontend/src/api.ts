import type {
  DeskSummary,
  ParameterCatalog,
  StockDetail,
  StressTestResponse,
  ThemeMeta,
  WatchlistItem,
} from './types'

async function getJson<T>(path: string): Promise<T> {
  const res = await fetch(path)
  if (!res.ok) {
    const text = await res.text()
    throw new Error(text || `Request failed: ${res.status}`)
  }
  return res.json() as Promise<T>
}

export function fetchDesk(): Promise<DeskSummary> {
  return getJson('/api/desk')
}

export function fetchWatchlist(top10Only = false): Promise<{ items: WatchlistItem[]; count: number }> {
  return getJson(`/api/watchlist?top10_only=${top10Only}`)
}

export function fetchThemes(): Promise<{ themes: ThemeMeta[] }> {
  return getJson('/api/themes')
}

export function fetchParameters(): Promise<ParameterCatalog> {
  return getJson('/api/parameters')
}

export function fetchStressTest(opts: {
  minScore?: number
  top10Only?: boolean
  refresh?: boolean
  theme?: string
}): Promise<StressTestResponse> {
  const params = new URLSearchParams()
  params.set('min_score', String(opts.minScore ?? 0))
  if (opts.top10Only) params.set('top10_only', 'true')
  if (opts.refresh) params.set('refresh', 'true')
  if (opts.theme) params.set('theme', opts.theme)
  return getJson(`/api/stress-test?${params.toString()}`)
}

export function fetchStock(symbol: string, refresh = false): Promise<StockDetail> {
  return getJson(`/api/stocks/${encodeURIComponent(symbol)}?refresh=${refresh}`)
}

export function exportCsvUrl(top10Only = false): string {
  return `/api/export.csv?top10_only=${top10Only}&min_score=0`
}
