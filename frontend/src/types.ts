export type StrategyId = 'buy_hold' | 'multibagger' | 'swing'

export interface StrategyMeta {
  id: StrategyId
  title: string
  horizon: string
  tagline: string
  objective: string
  key_filters: string[]
  risk_note: string
}

export interface StockMetrics {
  symbol: string
  name: string
  sector: string
  exchange: string
  price: number | null
  market_cap_cr: number | null
  pe: number | null
  pb: number | null
  roe: number | null
  roa: number | null
  debt_to_equity: number | null
  profit_margin: number | null
  revenue_growth: number | null
  earnings_growth: number | null
  dividend_yield: number | null
  beta: number | null
  avg_volume: number | null
  week52_high: number | null
  week52_low: number | null
  distance_from_high_pct: number | null
  position_in_52w_range: number | null
  free_cashflow_cr: number | null
}

export interface ScoreBreakdown {
  total: number
  quality: number
  growth: number
  valuation: number
  balance_sheet: number
  momentum: number
  liquidity: number
  reasons: string[]
  flags: string[]
}

export interface ScreenedStock {
  rank: number
  metrics: StockMetrics
  score: ScoreBreakdown
  verdict: string
  fit: string
}

export interface ScreenResponse {
  strategy: StrategyMeta
  generated_at: string
  universe_size: number
  screened: number
  results: ScreenedStock[]
  methodology_summary: string[]
  disclaimer: string
}
