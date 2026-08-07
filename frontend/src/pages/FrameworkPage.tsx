import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { fetchFramework } from '../api'
import type { FrameworkResponse } from '../types'

export function FrameworkPage() {
  const [data, setData] = useState<FrameworkResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchFramework()
      .then(setData)
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load'))
  }, [])

  if (error) return <div className="status-banner error">{error}</div>
  if (!data) return <div className="status-banner loading">Loading institutional framework…</div>

  return (
    <>
      <section className="hero">
        <p className="eyebrow">Part 1–8 · Institutional order</p>
        <h1>Selection framework</h1>
        <p className="hero-lead">{data.macro.thesis}</p>
      </section>

      <section className="panel">
        <h2>Horizon: {data.macro.horizon}</h2>
        <p className="objective">{data.macro.warning}</p>
        <div className="workflow-strip compact">
          {data.workflow.map((step, i) => (
            <div key={step} className="workflow-step">
              <span>{i + 1}</span>
              <strong>{step}</strong>
            </div>
          ))}
        </div>
      </section>

      <section className="panel">
        <h2>Macro validations</h2>
        <div className="macro-grid">
          {data.macro.macro_points.map((point) => (
            <article key={point.title} className="macro-card">
              <h3>{point.title}</h3>
              <p>{point.detail}</p>
              <div className="source">Source: {point.source}</div>
            </article>
          ))}
        </div>
      </section>

      <section className="panel">
        <h2>Government support map</h2>
        <p className="objective">
          Before buying any stock: is this industry getting policy support? If yes on
          multiple programmes, long-term probability improves.
        </p>
        <div className="policy-grid">
          {data.policies.map((policy) => (
            <article key={policy.id} className="policy-card">
              <h3>{policy.name}</h3>
              <p className="focus">{policy.focus}</p>
              <p>{policy.why}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="panel">
        <h2>3-stage professional pipeline</h2>
        <div className="pipeline-grid">
          {data.pipeline.map((stage) => (
            <article key={stage.stage} className="pipeline-card">
              <div className="index">Stage {stage.stage}</div>
              <h3>{stage.name}</h3>
              <div className="horizon">
                {stage.from_count} → {stage.to_count}
              </div>
              <p>{stage.focus}</p>
              <ul>
                {stage.actions.map((a) => (
                  <li key={a}>{a}</li>
                ))}
              </ul>
            </article>
          ))}
        </div>
        <div className="cta-row" style={{ marginTop: '1.25rem' }}>
          <Link className="btn btn-primary" to="/pipeline">
            Run live pipeline
          </Link>
          <Link className="btn btn-ghost" to="/sectors">
            Explore sectors
          </Link>
        </div>
      </section>
    </>
  )
}
