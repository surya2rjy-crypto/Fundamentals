export function formatNumber(value: number | null | undefined, digits = 1): string {
  if (value === null || value === undefined || Number.isNaN(value)) return '—'
  return value.toLocaleString('en-IN', {
    maximumFractionDigits: digits,
    minimumFractionDigits: 0,
  })
}

export function formatPct(value: number | null | undefined, digits = 1): string {
  if (value === null || value === undefined || Number.isNaN(value)) return '—'
  return `${value.toFixed(digits)}%`
}

export function formatDelta(value: number | null | undefined): string {
  if (value === null || value === undefined || Number.isNaN(value)) return '—'
  const sign = value > 0 ? '+' : ''
  return `${sign}${value.toFixed(1)}pp`
}

export function starsLabel(stars: number): string {
  const full = Math.floor(stars)
  const half = stars - full >= 0.5
  return '★'.repeat(full) + (half ? '☆' : '') + ` ${stars.toFixed(1)}`
}

export function themeLabel(theme: string): string {
  const map: Record<string, string> = {
    defence: 'Defence',
    power: 'Power & Energy',
    ems: 'Electronics / EMS',
    specialty_chem: 'Specialty Chem',
    digital_gov: 'Digital Govt',
    export_mfg: 'Export Mfg',
    auto_ancillary: 'Auto Ancillary',
  }
  return map[theme] ?? theme
}

export function gateClass(status: string): string {
  if (status === 'pass') return 'pass'
  if (status === 'soft_pass') return 'soft'
  if (status === 'fail') return 'fail'
  return 'unknown'
}

export function scoreTone(score: number): string {
  if (score >= 8.5) return 'elite'
  if (score >= 7.5) return 'strong'
  if (score >= 6.5) return 'watch'
  return 'weak'
}
