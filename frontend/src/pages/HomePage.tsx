import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { fetchDesk, runScreen } from '../api'
import type { DeskSummary, ScreenedStock } from '../types'
import { scoreTone } from '../utils'

export default function HomePage() {
  const [desk, setDesk] = useState<DeskSummary | null>(null)
  const [top, setTop] = useState<ScreenedStock[]>([])
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    setLoading(true)
    Promise.all([fetchDesk(), runScreen({ minScore: 7, limit: 5, requireAllHardGates: true })])
      .then(([d, s]) => {
        setDesk(d)
        setTop(s.results)
      })
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  return (
    <>
      <section className="hero">
        <div className="shell hero-copy">
          <h1>
            <span>Q10</span> Desk
          </h1>
          <p>
            Live Indian equity screener — individual lists for each mandate pillar, plus a full
            combination list. Promoter, FII/DII, results, policy themes, outlook, and governance.
            Rankings change when filings and quotes update.
          </p>
          <div className="cta-row">
            <Link className="btn btn-primary" to="/lists">
              Individual + Combination
            </Link>
            <Link className="btn btn-ghost" to="/stress-test">
              Full live screen
            </Link>
          </div>
        </div>
      </section>

      <div className="shell">
        {error && <div className="error">{error}</div>}

        <section className="section">
          <div className="grid-3">
            <div className="panel stat">
              <div className="label">Live mode</div>
              <div className="value" style={{ fontSize: '1.4rem' }}>
                {desk?.mode ?? '…'}
              </div>
            </div>
            <div className="panel stat">
              <div className="label">Universe</div>
              <div className="value">{desk?.universe_size ?? '—'}</div>
            </div>
            <div className="panel stat">
              <div className="label">Score framework</div>
              <div className="value">{desk?.parameter_count ?? '—'}</div>
            </div>
          </div>
        </section>

        <section className="section">
          <div className="section-head">
            <div>
              <h2>Hard requirements</h2>
              <p>A name must clear these gates on live data — not because it was on a sample list.</p>
            </div>
          </div>
          <div className="panel">
            <ul className="criteria-list">
              {(desk?.criteria ?? []).map((item) => (
                <li key={item}>
                  <span className="check">✓</span>
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </div>
        </section>

        <section className="section">
          <div className="section-head">
            <div>
              <h2>Current screen leaders</h2>
              <p>
                {loading
                  ? 'Pulling Screener.in + Yahoo Finance…'
                  : 'Computed now from live shareholding and quarterly results.'}
              </p>
            </div>
            <Link className="btn btn-ghost" to="/stress-test">
              Full screen
            </Link>
          </div>
          <div className="grid-2">
            {top.map((item) => (
              <Link key={item.symbol} to={`/stock/${item.symbol}`} className="panel">
                <div className="muted">
                  {item.stock.shareholding_as_of || item.stock.latest_quarter || 'live'}
                </div>
                <h3 style={{ fontFamily: 'var(--font-display)', margin: '0.25rem 0' }}>
                  {item.name}
                </h3>
                <p className="muted" style={{ marginTop: 0 }}>
                  Promoter {item.stock.promoter_pct ?? '—'}% · FII {item.stock.fii_pct ?? '—'}% · DII
                  Δ {item.stock.dii_change_qoq ?? '—'}pp · Rev {item.stock.revenue_growth_yoy ?? '—'}%
                </p>
                <span className={`badge ${scoreTone(item.overall_score)}`}>
                  {item.overall_score.toFixed(1)} / 10 · {item.multibagger_probability}
                </span>
              </Link>
            ))}
            {!loading && top.length === 0 && (
              <div className="panel muted">No names currently clear every gate at min score 7.</div>
            )}
          </div>
        </section>

        <p className="disclaimer">{desk?.disclaimer}</p>
      </div>
    </>
  )
}
