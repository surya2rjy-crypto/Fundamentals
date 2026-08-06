import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { fetchStock } from '../api'
import type { StockDetail } from '../types'
import {
  formatDelta,
  formatNumber,
  formatPct,
  gateClass,
  scoreTone,
  starsLabel,
  themeLabel,
} from '../utils'

export default function StockPage() {
  const { symbol = '' } = useParams()
  const [data, setData] = useState<StockDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!symbol) return
    setLoading(true)
    fetchStock(symbol)
      .then(setData)
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false))
  }, [symbol])

  if (loading) return <div className="shell loading">Loading scorecard…</div>
  if (error) return <div className="shell error">{error}</div>
  if (!data) return null

  const { profile, stress_test: st } = data
  const o = profile.ownership
  const r = profile.results

  return (
    <div className="shell detail-hero">
      <Link className="muted" to="/watchlist">
        ← Back to watchlist
      </Link>
      <div className="muted" style={{ marginTop: '0.75rem' }}>
        {themeLabel(profile.theme)} · {profile.sector}
      </div>
      <h1>{profile.name}</h1>
      <p style={{ maxWidth: '46rem', color: 'var(--mist)' }}>{profile.thesis}</p>

      <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap' }}>
        <span className={`badge ${scoreTone(st.overall_score)}`}>
          Q10 {st.overall_score.toFixed(1)} · {st.grade}
        </span>
        <span className="badge strong">{starsLabel(profile.stars)}</span>
        <span className="badge elite">{st.multibagger_probability} multibagger odds</span>
        <span className={`gate ${gateClass(st.gates_passed === st.gates_total ? 'pass' : 'soft')}`}>
          Gates {st.gates_passed}/{st.gates_total}
        </span>
      </div>

      <div className="metric-strip">
        <div className="panel">
          <div className="label">Price</div>
          <div className="value">{formatNumber(st.live.price, 2)}</div>
        </div>
        <div className="panel">
          <div className="label">MCap Cr</div>
          <div className="value">{formatNumber(st.live.market_cap_cr, 0)}</div>
        </div>
        <div className="panel">
          <div className="label">PE</div>
          <div className="value">{formatNumber(st.live.pe, 1)}</div>
        </div>
        <div className="panel">
          <div className="label">ROE</div>
          <div className="value">{formatPct(st.live.roe)}</div>
        </div>
        <div className="panel">
          <div className="label">Promoter</div>
          <div className="value">{formatPct(o.promoter_pct)}</div>
        </div>
        <div className="panel">
          <div className="label">FII</div>
          <div className="value">{formatPct(o.fii_pct)}</div>
        </div>
      </div>

      <div className="grid-2" style={{ marginBottom: '1.25rem' }}>
        <article className="panel">
          <h3 style={{ marginTop: 0 }}>Ownership snapshot</h3>
          <div className="param-row">
            <span>Promoter</span>
            <strong>
              {formatPct(o.promoter_pct)} ({formatDelta(o.promoter_change_qoq)})
            </strong>
          </div>
          <div className="param-row">
            <span>FII</span>
            <strong>
              {formatPct(o.fii_pct)} ({formatDelta(o.fii_change_qoq)})
            </strong>
          </div>
          <div className="param-row">
            <span>DII</span>
            <strong>
              {formatPct(o.dii_pct)} ({formatDelta(o.dii_change_qoq)})
            </strong>
          </div>
          <p className="muted">{o.notes}</p>
        </article>

        <article className="panel">
          <h3 style={{ marginTop: 0 }}>{r.quarter_label} results</h3>
          <div className="param-row">
            <span>Grade</span>
            <strong>{r.results_grade}</strong>
          </div>
          <div className="param-row">
            <span>Revenue YoY</span>
            <strong>{formatPct(r.revenue_growth_yoy)}</strong>
          </div>
          <div className="param-row">
            <span>EBITDA YoY</span>
            <strong>{formatPct(r.ebitda_growth_yoy)}</strong>
          </div>
          <div className="param-row">
            <span>PAT YoY</span>
            <strong>{formatPct(r.pat_growth_yoy)}</strong>
          </div>
          <p className="muted">{r.order_book_comment}</p>
          <p className="muted">{r.guidance_comment}</p>
        </article>
      </div>

      <div className="grid-2" style={{ marginBottom: '1.25rem' }}>
        <article className="panel">
          <h3 style={{ marginTop: 0 }}>Hard research gates</h3>
          {st.hard_gates.map((g) => (
            <div key={g.id} className="param-row">
              <div>
                <div>{g.label}</div>
                <div className="muted" style={{ fontSize: '0.82rem' }}>
                  {g.value} · {g.requirement}
                </div>
              </div>
              <span className={`gate ${gateClass(g.status)}`}>{g.status.replace('_', ' ')}</span>
            </div>
          ))}
        </article>
        <article className="panel">
          <h3 style={{ marginTop: 0 }}>Qualitative desk notes</h3>
          <p>
            <strong>Macro:</strong> {profile.macro_tailwind}
          </p>
          <p>
            <strong>Management:</strong> {profile.management_quality}
          </p>
          <p>
            <strong>Con call:</strong> {profile.con_call_outlook}
          </p>
          <p>
            <strong>Governance:</strong> {profile.governance_note}
          </p>
          <p>
            <strong>Moat:</strong> {profile.competitive_moat}
          </p>
          <p>
            <strong>Why multibagger:</strong> {profile.why_multibagger}
          </p>
          <div className="chip-row">
            {profile.policy_drivers.map((d) => (
              <span key={d} className="chip">
                {d}
              </span>
            ))}
          </div>
          {profile.risks.length > 0 && (
            <>
              <h4>Risks</h4>
              <ul className="criteria-list">
                {profile.risks.map((risk) => (
                  <li key={risk}>
                    <span className="check" style={{ color: 'var(--danger)' }}>
                      !
                    </span>
                    <span>{risk}</span>
                  </li>
                ))}
              </ul>
            </>
          )}
        </article>
      </div>

      <section className="section" style={{ paddingTop: 0 }}>
        <div className="section-head">
          <div>
            <h2>Category scorecard</h2>
            <p>{st.summary}</p>
          </div>
        </div>
        <div className="cat-grid">
          {st.categories.map((cat) => (
            <article key={cat.category} className="panel cat-card">
              <h3>{cat.label}</h3>
              <div className="score">{cat.score.toFixed(1)}</div>
              <div className="score-bar" style={{ margin: '0.5rem 0 0.75rem' }}>
                <span style={{ width: `${cat.score * 10}%` }} />
              </div>
              <div className="muted" style={{ fontSize: '0.82rem', marginBottom: '0.4rem' }}>
                {cat.parameter_count} parameters
              </div>
              {cat.parameters.slice(0, 4).map((p) => (
                <div key={p.id} className="param-row">
                  <span>{p.name}</span>
                  <strong>{p.score.toFixed(1)}</strong>
                </div>
              ))}
            </article>
          ))}
        </div>
      </section>
    </div>
  )
}
