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
  universe_size: number
  theme_count: number
  mode: string
  disclaimer: string
}

export interface LiveStock {
  symbol: string
  name: string
  sector: string
  theme: ThemeId
  price: number | null
  market_cap_cr: number | null
  pe: number | null
  pb: number | null
  roe: number | null
  debt_to_equity: number | null
  profit_margin: number | null
  free_cashflow_cr: number | null
  revenue_growth_yoy: number | null
  ebitda_growth_yoy: number | null
  pat_growth_yoy: number | null
  ebitda_margin: number | null
  results_grade: string
  latest_quarter: string | null
  promoter_pct: number | null
  fii_pct: number | null
  dii_pct: number | null
  promoter_change_qoq: number | null
  fii_change_qoq: number | null
  dii_change_qoq: number | null
  shareholding_as_of: string | null
  data_ok: boolean
  data_notes: string[]
}

export interface HardGateResult {
  id: string
  label: string
  status: GateStatus
  value: string
  requirement: string
  detail?: string
  live?: boolean
}

export interface CategoryScore {
  category: string
  label: string
  score: number
  detail?: string
}

export interface ScreenedStock {
  rank: number
  symbol: string
  name: string
  sector: string
  theme: ThemeId
  overall_score: number
  grade: string
  gates_passed: number
  gates_total: number
  hard_gates: HardGateResult[]
  categories: CategoryScore[]
  stock: LiveStock
  multibagger_probability: string
  why: string
  fails: string[]
}

export type CriterionId =
  | 'results'
  | 'fii_dii'
  | 'promoter'
  | 'macro_policy'
  | 'con_call'
  | 'governance'
  | 'runway'

export interface CriterionDef {
  id: CriterionId
  title: string
  short_title: string
  description: string
  gate_ids: string[]
  require_all_gates: boolean
  sort_hint?: string
}

export interface ScreenResponse {
  generated_at: string
  universe_size: number
  fetched: number
  screened: number
  passed_gates: number
  criteria: string[]
  results: ScreenedStock[]
  disclaimer: string
  data_as_of_note: string
  mode?: 'individual' | 'combination'
  active_criterion?: CriterionId | null
  active_criterion_title?: string | null
}

export interface CriterionListBundle {
  generated_at: string
  universe_size: number
  fetched: number
  disclaimer: string
  data_as_of_note: string
  individual: Record<string, ScreenResponse>
  combination: ScreenResponse
  criterion_catalog: CriterionDef[]
}

export interface ThemeMeta {
  id: ThemeId
  title: string
  headline: string
  policy_backdrop: string
  structural_drivers: string[]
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
  note?: string
}

export interface StockDetail {
  profile: LiveStock
  stress_test: ScreenedStock
  mode: string
}
