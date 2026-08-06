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
  research_sector_id?: string | null
  research_tier?: number | null
}

export interface ScoreBreakdown {
  total: number
  quality: number
  growth: number
  valuation: number
  balance_sheet: number
  momentum: number
  liquidity: number
  sector_outlook: number
  government_support: number
  revenue_growth_score: number
  profit_growth_score: number
  roe_roce_score: number
  cash_flow_score: number
  debt_score: number
  management_score: number
  technical_score: number
  category_scores: Record<string, number>
  weights_used: Record<string, number>
  reasons: string[]
  flags: string[]
}

export interface ScreenedStock {
  rank: number
  metrics: StockMetrics
  score: ScoreBreakdown
  verdict: string
  fit: string
  interpretation?: string
  pipeline_stage?: number | null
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

export interface MacroPoint {
  title: string
  detail: string
  source: string
}

export interface Policy {
  id: string
  name: string
  focus: string
  why: string
}

export interface Sector {
  id: string
  name: string
  tier: number
  growth_probability: number
  horizon: string
  why: string
  drivers: string[]
  policies: string[]
  validation: string[]
  risks: string[]
  universe_sectors: string[]
  example_symbols: string[]
}

export interface FrameworkResponse {
  macro: {
    horizon: string
    thesis: string
    macro_points: MacroPoint[]
    workflow: string[]
    warning: string
  }
  policies: Policy[]
  pipeline: Array<{
    stage: number
    name: string
    from_count: string
    to_count: string
    focus: string
    actions: string[]
  }>
  scorecard: {
    weights: Record<string, number>
    thresholds: Record<string, Record<string, number>>
    interpretation: Array<{ range: string; label: string }>
    note: string
  }
  checklists: Record<
    string,
    { title: string; horizon: string; items: string[] }
  >
  workflow: string[]
}

export interface SectorsResponse {
  count: number
  tiers: Record<string, string>
  sectors: Sector[]
  policies: Policy[]
}

export interface PipelineStageResult {
  stage: number
  name: string
  from_count: string
  to_count: string
  focus: string
  candidate_count: number
  results: ScreenedStock[]
}

export interface PipelineResponse {
  strategy: StrategyMeta
  generated_at: string
  universe_size: number
  stages: PipelineStageResult[]
  high_conviction: ScreenedStock[]
  disclaimer: string
}

export interface StockDetailResponse {
  metrics: StockMetrics
  score: ScoreBreakdown
  verdict: string
  interpretation: string
  fit: string
  research_sector: Sector | Record<string, unknown>
  strategy: StrategyMeta
  checklist_hints: Record<string, string[]>
}

export interface PositiveSectorCard {
  id: string
  name: string
  tier: number
  growth_probability: number
  horizon: string
  why_positive: string
  drivers: string[]
  validations: string[]
  risks_to_watch: string[]
  example_symbols: string[]
  linked_policies: Policy[]
  stack_status: Record<string, string>
  next_actions: string[]
}

export interface PositiveGate {
  gate: string
  positive: string
  why: string
}

export interface PositiveStackResponse {
  title: string
  subtitle: string
  horizon: string
  thesis: string
  rule: string
  steps: Array<{
    id: string
    order: number
    title: string
    short: string
    question: string
  }>
  layers: {
    macro: {
      status: string
      headline: string
      points: MacroPoint[]
      warning: string
    }
    government: {
      status: string
      headline: string
      policies: Policy[]
      checklist: string[]
    }
    sector: {
      status: string
      headline: string
      count: number
      tier1_count: number
      tier2_count: number
      sectors: PositiveSectorCard[]
    }
    fundamentals: {
      status: string
      headline: string
      gates: PositiveGate[]
      buy_hold_checklist: string[]
      multibagger_checklist: string[]
    }
    valuation: {
      status: string
      headline: string
      gates: PositiveGate[]
    }
    technical: {
      status: string
      headline: string
      gates: PositiveGate[]
      swing_checklist: string[]
    }
  }
  decision_flow: string[]
  disclaimer: string
}
