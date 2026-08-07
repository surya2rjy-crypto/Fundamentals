import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { fetchSectors } from '../api'
import type { Sector, SectorsResponse } from '../types'
import { stars } from '../utils'

export function SectorsPage() {
  const [data, setData] = useState<SectorsResponse | null>(null)
  const [tier, setTier] = useState<number | 'all'>('all')
  const [selected, setSelected] = useState<Sector | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchSectors()
      .then((res) => {
        setData(res)
        setSelected(res.sectors.find((s) => s.tier === 1) ?? res.sectors[0] ?? null)
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load'))
  }, [])

  const filtered = useMemo(() => {
    if (!data) return []
    if (tier === 'all') return data.sectors
    return data.sectors.filter((s) => s.tier === tier)
  }, [data, tier])

  const policyName = (id: string) => data?.policies.find((p) => p.id === id)?.name ?? id

  if (error) return <div className="status-banner error">{error}</div>
  if (!data) return <div className="status-banner loading">Loading sector research…</div>

  return (
    <>
      <section className="hero">
        <p className="eyebrow">FY26–FY28 · Micro + policy validated</p>
        <h1>Booming sectors for 1–3 years</h1>
        <p className="hero-lead">
          Highest conviction where government budgets, PLI/missions and corporate capex
          intersect — defence, electronics, data centres, power equipment, renewables,
          railways and capital goods.
        </p>
      </section>

      <div className="tier-filters">
        {(['all', 1, 2, 3] as const).map((t) => (
          <button
            key={String(t)}
            type="button"
            className={`chip-btn ${tier === t ? 'active' : ''}`}
            onClick={() => setTier(t)}
          >
            {t === 'all' ? 'All tiers' : `Tier ${t}`}
          </button>
        ))}
      </div>

      <div className="tier-legend">
        {Object.entries(data.tiers).map(([k, v]) => (
          <div key={k}>
            <strong>Tier {k}</strong> — {v}
          </div>
        ))}
      </div>

      <div className="sectors-layout">
        <div className="sector-list">
          {filtered.map((sector) => (
            <button
              key={sector.id}
              type="button"
              className={`sector-row ${selected?.id === sector.id ? 'active' : ''}`}
              onClick={() => setSelected(sector)}
            >
              <div className="sector-row-top">
                <span className={`tier-pill t${sector.tier}`}>T{sector.tier}</span>
                <strong>{sector.name}</strong>
              </div>
              <div className="stars">{stars(sector.growth_probability)}</div>
              <p>{sector.why}</p>
            </button>
          ))}
        </div>

        {selected && (
          <article className="sector-detail panel">
            <div className="sector-detail-head">
              <span className={`tier-pill t${selected.tier}`}>Tier {selected.tier}</span>
              <h2>{selected.name}</h2>
              <div className="stars">{stars(selected.growth_probability)} growth probability</div>
            </div>
            <p className="objective">{selected.why}</p>

            <h3>Growth drivers</h3>
            <ul className="filters">
              {selected.drivers.map((d) => (
                <li key={d}>{d}</li>
              ))}
            </ul>

            <h3>Government / policy links</h3>
            <div className="tag-row">
              {selected.policies.length === 0 && <span className="muted">Limited direct scheme link</span>}
              {selected.policies.map((pid) => (
                <span key={pid} className="meta-pill">
                  {policyName(pid)}
                </span>
              ))}
            </div>

            <h3>Validations</h3>
            <ul className="filters">
              {selected.validation.map((v) => (
                <li key={v}>{v}</li>
              ))}
            </ul>

            <h3>Key risks</h3>
            <ul className="filters risk">
              {selected.risks.map((r) => (
                <li key={r}>{r}</li>
              ))}
            </ul>

            <h3>Example listed proxies</h3>
            <div className="tag-row">
              {selected.example_symbols.map((sym) => (
                <Link key={sym} className="symbol-chip" to={`/stock/${sym}`}>
                  {sym}
                </Link>
              ))}
            </div>

            <div className="cta-row" style={{ marginTop: '1.25rem' }}>
              <Link
                className="btn btn-primary"
                to={`/screener?strategy=buy_hold&tier=${selected.tier}`}
              >
                Screen this tier
              </Link>
            </div>
          </article>
        )}
      </div>
    </>
  )
}
