export type ThemeId =
  | 'defence'
  | 'power'
  | 'ems'
  | 'specialty_chem'
  | 'digital_gov'
  | 'export_mfg'
  | 'auto_ancillary'

export type GateStatus = 'pass' | 'soft_pass' | 'fail' | 'unknown'

export interface DeskSummary {
  product: string
  tagline: string
  criteria: string[]
  parameter_count: number
  watchlist_count: number
  theme_count: number
  highest_conviction: string[]
  top10: string[]
  disclaimer: string
}

export interface WatchlistItem {
  rank: number
  symbol: string
  name: string
  sector: string
  theme: ThemeId
  stars: number
  results_grade: string
  promoter_pct: number | null
  fii_pct: number | null
  dii_change: number | null
}

export interface ThemeMeta {
  id: ThemeId
  title: string
  headline: string
  policy_backdrop: string
  positive_points: string[]
  best_names: string[]
  structural_drivers: string[]
}

export interface HardGateResult {
  id: string
  label: string
  status: GateStatus
  value: string
  requirement: string
  detail?: string
}

export interface ParameterScore {
  id: string
  name: string
  category: string
  score: number
  weight: number
  note: string
  hard_gate: boolean
  gate_status: GateStatus
}

export interface CategoryScore {
  category: string
  label: string
  score: number
  max_score: number
  parameter_count: number
  parameters: ParameterScore[]
}

export interface LiveMetrics {
  price: number | null
  market_cap_cr: number | null
  pe: number | null
  pb: number | null
  roe: number | null
  debt_to_equity: number | null
  profit_margin: number | null
  revenue_growth: number | null
  earnings_growth: number | null
  free_cashflow_cr: number | null
  fetched: boolean
  error?: string | null
}

export interface StressTestResult {
  symbol: string
  name: string
  theme: ThemeId
  stars: number
  conviction: string
  overall_score: number
  grade: string
  gates_passed: number
  gates_total: number
  hard_gates: HardGateResult[]
  categories: CategoryScore[]
  parameter_count: number
  live: LiveMetrics
  thesis: string
  red_flags: string[]
  multibagger_probability: string
  summary: string
}

export interface StressTestResponse {
  generated_at: string
  criteria_summary: string[]
  parameter_count: number
  screened: number
  results: StressTestResult[]
  disclaimer: string
}

export interface StockDetail {
  profile: {
    symbol: string
    name: string
    sector: string
    theme: ThemeId
    stars: number
    thesis: string
    macro_tailwind: string
    policy_drivers: string[]
    ownership: {
      promoter_pct: number | null
      fii_pct: number | null
      dii_pct: number | null
      promoter_change_qoq: number | null
      fii_change_qoq: number | null
      dii_change_qoq: number | null
      notes: string
    }
    results: {
      quarter_label: string
      revenue_growth_yoy: number | null
      ebitda_growth_yoy: number | null
      pat_growth_yoy: number | null
      results_grade: string
      order_book_comment: string
      guidance_comment: string
    }
    management_quality: string
    con_call_outlook: string
    governance_note: string
    competitive_moat: string
    why_multibagger: string
    risks: string[]
    in_top10: boolean
    top10_rank: number | null
  }
  stress_test: StressTestResult
}

export interface ParameterCatalog {
  count: number
  categories: Array<{
    id: string
    label: string
    parameters: Array<{
      id: string
      name: string
      category: string
      description: string
      weight: number
      hard_gate: boolean
    }>
  }>
  hard_gates: Array<{ id: string; name: string; description: string }>
}
