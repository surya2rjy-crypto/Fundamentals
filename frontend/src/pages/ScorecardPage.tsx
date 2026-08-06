import { useEffect, useState } from 'react'
import { fetchFramework } from '../api'
import type { FrameworkResponse } from '../types'
import { SCORE_LABELS } from '../utils'

export function ScorecardPage() {
  const [data, setData] = useState<FrameworkResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchFramework()
      .then(setData)
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed'))
  }, [])

  if (error) return <div className="status-banner error">{error}</div>
  if (!data) return <div className="status-banner loading">Loading scorecard…</div>

  const { weights, thresholds, interpretation, note } = data.scorecard
  const totalWeight = Object.values(weights).reduce((a, b) => a + b, 0)

  return (
    <>
      <section className="hero">
        <p className="eyebrow">Institutional checklist · 100 points</p>
        <h1>The 100-point scorecard</h1>
        <p className="hero-lead">
          Build a scoring model rather than relying on a single metric. Weights sum to{' '}
          {totalWeight}.
        </p>
      </section>

      <section className="panel">
        <div className="weight-table-wrap">
          <table>
            <thead>
              <tr>
                <th>Category</th>
                <th>Weight</th>
                <th>Visual</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(weights).map(([key, weight]) => (
                <tr key={key}>
                  <td>{SCORE_LABELS[key] ?? key}</td>
                  <td>
                    <strong>{weight}</strong>
                  </td>
                  <td>
                    <div className="score-bar-track">
                      <div className="score-bar-fill" style={{ width: `${weight * 4}%` }} />
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <h2>Interpretation</h2>
        <div className="interpret-grid">
          {interpretation.map((row) => (
            <div key={row.range} className="interpret-card">
              <strong>{row.range}</strong>
              <p>{row.label}</p>
            </div>
          ))}
        </div>

        <h2>Fundamental thresholds baked into scoring</h2>
        <div className="threshold-grid">
          {Object.entries(thresholds).map(([key, bands]) => (
            <article key={key} className="threshold-card">
              <h3>{key.replaceAll('_', ' ')}</h3>
              <ul>
                {Object.entries(bands).map(([band, value]) => (
                  <li key={band}>
                    <span>{band}</span>
                    <strong>{value}</strong>
                  </li>
                ))}
              </ul>
            </article>
          ))}
        </div>

        <p className="disclaimer">{note}</p>
      </section>
    </>
  )
}
