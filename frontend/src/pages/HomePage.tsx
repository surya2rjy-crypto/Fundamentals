import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { fetchDesk, fetchStressTest } from '../api'
import type { DeskSummary, StressTestResult } from '../types'
import { scoreTone, starsLabel } from '../utils'

export default function HomePage() {
  const [desk, setDesk] = useState<DeskSummary | null>(null)
  const [top, setTop] = useState<StressTestResult[]>([])
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    Promise.all([fetchDesk(), fetchStressTest({ minScore: 0, top10Only: true })])
      .then(([d, s]) => {
        setDesk(d)
        setTop(s.results.slice(0, 5))
      })
      .catch((err: Error) => setError(err.message))
  }, [])

  return (
    <>
      <section className="hero">
        <div className="shell hero-copy">
          <h1>
            <span>Q10</span> Desk
          </h1>
          <p>
            Stress-test Indian growth equities across 50+ parameters — results, FII/DII,
            promoter skin-in-the-game, policy tailwinds, governance, and 2–5 year compound runway.
          </p>
          <div className="cta-row">
            <Link className="btn btn-primary" to="/stress-test">
              Run Q10 Stress-Test
            </Link>
            <Link className="btn btn-ghost" to="/watchlist">
              Open Top 10 Watchlist
            </Link>
          </div>
        </div>
      </section>

      <div className="shell">
        {error && <div className="error">{error}</div>}

        <section className="section">
          <div className="grid-3">
            <div className="panel stat">
              <div className="label">Parameters</div>
              <div className="value">{desk?.parameter_count ?? '—'}</div>
            </div>
            <div className="panel stat">
              <div className="label">Curated names</div>
              <div className="value">{desk?.watchlist_count ?? '—'}</div>
            </div>
            <div className="panel stat">
              <div className="label">Structural themes</div>
              <div className="value">{desk?.theme_count ?? '—'}</div>
            </div>
          </div>
        </section>

        <section className="section">
          <div className="section-head">
            <div>
              <h2>Research mandate</h2>
              <p>Every candidate must clear this checklist — not just a good quarter.</p>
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
              <h2>Highest conviction</h2>
              <p>Five-star names where results, ownership, policy and governance align.</p>
            </div>
            <Link className="btn btn-ghost" to="/watchlist">
              Full Top 10
            </Link>
          </div>
          <div className="grid-2">
            {top.map((item) => (
              <Link key={item.symbol} to={`/stock/${item.symbol}`} className="panel">
                <div className="muted">{starsLabel(item.stars)}</div>
                <h3 style={{ fontFamily: 'var(--font-display)', margin: '0.25rem 0' }}>
                  {item.name}
                </h3>
                <p className="muted" style={{ marginTop: 0 }}>
                  {item.thesis}
                </p>
                <span className={`badge ${scoreTone(item.overall_score)}`}>
                  {item.overall_score.toFixed(1)} / 10 · {item.multibagger_probability}
                </span>
              </Link>
            ))}
          </div>
        </section>

        <p className="disclaimer">{desk?.disclaimer}</p>
      </div>
    </>
  )
}
