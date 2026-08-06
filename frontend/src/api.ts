import type {
  DeskSummary,
  ParameterCatalog,
  ScreenResponse,
  StockDetail,
  ThemeMeta,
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

export function fetchThemes(): Promise<{ themes: ThemeMeta[] }> {
  return getJson('/api/themes')
}

export function fetchParameters(): Promise<ParameterCatalog> {
  return getJson('/api/parameters')
}

export function runScreen(opts: {
  minScore?: number
  limit?: number
  theme?: string
  refresh?: boolean
  requireAllHardGates?: boolean
  allowSoftPass?: boolean
  minPromoter?: number
  minFii?: number
  policyThemesOnly?: boolean
}): Promise<ScreenResponse> {
  const params = new URLSearchParams()
  params.set('min_score', String(opts.minScore ?? 7))
  params.set('limit', String(opts.limit ?? 25))
  params.set('require_all_hard_gates', String(opts.requireAllHardGates ?? true))
  params.set('allow_soft_pass', String(opts.allowSoftPass ?? true))
  params.set('min_promoter', String(opts.minPromoter ?? 55))
  params.set('min_fii', String(opts.minFii ?? 5))
  params.set('policy_themes_only', String(opts.policyThemesOnly ?? true))
  if (opts.refresh) params.set('refresh', 'true')
  if (opts.theme) params.set('theme', opts.theme)
  return getJson(`/api/screen?${params.toString()}`)
}

export function fetchStock(symbol: string, refresh = false): Promise<StockDetail> {
  return getJson(`/api/stocks/${encodeURIComponent(symbol)}?refresh=${refresh}`)
}

export function exportCsvUrl(minScore = 0): string {
  return `/api/export.csv?min_score=${minScore}&require_all_hard_gates=true`
}
