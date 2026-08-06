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
  themeLabel,
} from '../utils'

export default function StockPage() {
  const { symbol = '' } = useParams()
  const [data, setData] = useState<StockDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  function load(refresh = false) {
    if (!symbol) return
    setLoading(true)
    fetchStock(symbol, refresh)
      .then(setData)
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    load(false)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [symbol])

  if (loading) return <div className="shell loading">Loading live scorecard…</div>
  if (error) return <div className="shell error">{error}</div>
  if (!data) return null

  const s = data.profile
  const st = data.stress_test

  return (
    <div className="shell detail-hero">
      <Link className="muted" to="/stress-test">
        ← Back to live screen
      </Link>
      <div className="muted" style={{ marginTop: '0.75rem' }}>
        {themeLabel(s.theme)} · {s.sector} · mode {data.mode}
      </div>
      <h1>{s.name}</h1>
      <p style={{ maxWidth: '46rem', color: 'var(--mist)' }}>{st.why}</p>

      <div style={{ display: 'flex', gap: '0.6rem', flexWrap: 'wrap', marginBottom: '0.75rem' }}>
        <span className={`badge ${scoreTone(st.overall_score)}`}>
          Q10 {st.overall_score.toFixed(1)} · {st.grade}
        </span>
        <span className="badge elite">{st.multibagger_probability}</span>
        <span className={`gate ${gateClass(st.gates_passed === st.gates_total ? 'pass' : 'soft')}`}>
          Gates {st.gates_passed}/{st.gates_total}
        </span>
        <button className="btn btn-ghost" type="button" onClick={() => load(true)}>
          Refresh live
        </button>
      </div>

      <div className="metric-strip">
        <div className="panel">
          <div className="label">Price</div>
          <div className="value">{formatNumber(s.price, 2)}</div>
        </div>
        <div className="panel">
          <div className="label">MCap Cr</div>
          <div className="value">{formatNumber(s.market_cap_cr, 0)}</div>
        </div>
        <div className="panel">
          <div className="label">Promoter</div>
          <div className="value">{formatPct(s.promoter_pct)}</div>
        </div>
        <div className="panel">
          <div className="label">FII</div>
          <div className="value">{formatPct(s.fii_pct)}</div>
        </div>
        <div className="panel">
          <div className="label">DII Δ</div>
          <div className="value">{formatDelta(s.dii_change_qoq)}</div>
        </div>
        <div className="panel">
          <div className="label">Rev YoY</div>
          <div className="value">{formatPct(s.revenue_growth_yoy)}</div>
        </div>
      </div>

      <div className="grid-2" style={{ marginBottom: '1.25rem' }}>
        <article className="panel">
          <h3 style={{ marginTop: 0 }}>Live ownership</h3>
          <div className="param-row">
            <span>As of</span>
            <strong>{s.shareholding_as_of || '—'}</strong>
          </div>
          <div className="param-row">
            <span>Promoter</span>
            <strong>
              {formatPct(s.promoter_pct)} ({formatDelta(s.promoter_change_qoq)})
            </strong>
          </div>
          <div className="param-row">
            <span>FII</span>
            <strong>
              {formatPct(s.fii_pct)} ({formatDelta(s.fii_change_qoq)})
            </strong>
          </div>
          <div className="param-row">
            <span>DII</span>
            <strong>
              {formatPct(s.dii_pct)} ({formatDelta(s.dii_change_qoq)})
            </strong>
          </div>
          {s.data_notes?.length > 0 && (
            <p className="muted">{s.data_notes.join(' · ')}</p>
          )}
        </article>
        <article className="panel">
          <h3 style={{ marginTop: 0 }}>Live results</h3>
          <div className="param-row">
            <span>Quarter</span>
            <strong>{s.latest_quarter || '—'}</strong>
          </div>
          <div className="param-row">
            <span>Grade</span>
            <strong>{s.results_grade}</strong>
          </div>
          <div className="param-row">
            <span>Revenue YoY</span>
            <strong>{formatPct(s.revenue_growth_yoy)}</strong>
          </div>
          <div className="param-row">
            <span>EBITDA YoY</span>
            <strong>{formatPct(s.ebitda_growth_yoy)}</strong>
          </div>
          <div className="param-row">
            <span>PAT YoY</span>
            <strong>{formatPct(s.pat_growth_yoy)}</strong>
          </div>
        </article>
      </div>

      <div className="grid-2" style={{ marginBottom: '1.25rem' }}>
        <article className="panel">
          <h3 style={{ marginTop: 0 }}>Hard gates (live)</h3>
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
          <h3 style={{ marginTop: 0 }}>Category scores</h3>
          {st.categories.map((cat) => (
            <div key={cat.category} className="param-row">
              <div>
                <div>{cat.label}</div>
                <div className="muted" style={{ fontSize: '0.82rem' }}>
                  {cat.detail}
                </div>
              </div>
              <strong>{cat.score.toFixed(1)}</strong>
            </div>
          ))}
        </article>
      </div>
    </div>
  )
}
