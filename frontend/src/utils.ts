export function formatNumber(value: number | null | undefined, digits = 1): string {
  if (value === null || value === undefined || Number.isNaN(value)) return '—'
  return value.toLocaleString('en-IN', {
    maximumFractionDigits: digits,
    minimumFractionDigits: 0,
  })
}

export function formatPct(value: number | null | undefined): string {
  if (value === null || value === undefined || Number.isNaN(value)) return '—'
  return `${value.toFixed(1)}%`
}

export function verdictClass(verdict: string): string {
  if (verdict.startsWith('Exceptional') || verdict.startsWith('Strong')) return 'strong'
  if (verdict.startsWith('Good')) return 'good'
  if (verdict.startsWith('Watch')) return 'watch'
  return 'weak'
}

export function stars(n: number): string {
  return '★'.repeat(Math.max(0, Math.min(5, n))) + '☆'.repeat(Math.max(0, 5 - n))
}

export const SCORE_LABELS: Record<string, string> = {
  sector_outlook: 'Sector Outlook',
  government_support: 'Govt Support',
  revenue_growth: 'Revenue Growth',
  profit_growth: 'Profit Growth',
  roe_roce: 'ROE / ROCE',
  cash_flow: 'Cash Flow',
  debt: 'Debt',
  management_quality: 'Management',
  valuation: 'Valuation',
  technical_strength: 'Technical',
}
