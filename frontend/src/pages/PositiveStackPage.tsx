import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { fetchPositiveStack } from '../api'
import type { PositiveStackResponse, PositiveSectorCard } from '../types'
import { stars } from '../utils'

const STEP_IDS = ['macro', 'government', 'sector', 'fundamentals', 'valuation', 'technical'] as const

export function PositiveStackPage() {
  const [data, setData] = useState<PositiveStackResponse | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [activeStep, setActiveStep] = useState<(typeof STEP_IDS)[number]>('macro')
  const [selectedSector, setSelectedSector] = useState<PositiveSectorCard | null>(null)

  useEffect(() => {
    fetchPositiveStack()
      .then((res) => {
        setData(res)
        setSelectedSector(res.layers.sector.sectors[0] ?? null)
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load'))
  }, [])

  const stepMeta = useMemo(() => {
    if (!data) return null
    return data.steps.find((s) => s.id === activeStep) ?? data.steps[0]
  }, [data, activeStep])

  if (error) return <div className="status-banner error">{error}</div>
  if (!data) return <div className="status-banner loading">Loading positive research stack…</div>

  const layers = data.layers

  return (
    <>
      <section className="hero">
        <p className="eyebrow">Positive data only · {data.horizon}</p>
        <h1>{data.title}</h1>
        <p className="hero-lead">{data.thesis}</p>
        <p className="objective" style={{ marginTop: '0.85rem' }}>
          {data.rule}
        </p>
      </section>

      <div className="stack-stepper" role="tablist" aria-label="Research stack steps">
        {data.steps.map((step, index) => (
          <button
            key={step.id}
            type="button"
            role="tab"
            aria-selected={activeStep === step.id}
            className={`stack-step ${activeStep === step.id ? 'active' : ''}`}
            onClick={() => setActiveStep(step.id as (typeof STEP_IDS)[number])}
          >
            <span className="stack-step-num">{index + 1}</span>
            <span className="stack-step-label">{step.short}</span>
            {index < data.steps.length - 1 && <span className="stack-step-arrow" aria-hidden>→</span>}
          </button>
        ))}
      </div>

      {stepMeta && (
        <section className="panel stack-question">
          <div className="horizon">Step {stepMeta.order} · {stepMeta.title}</div>
          <h2>{stepMeta.question}</h2>
        </section>
      )}

      {activeStep === 'macro' && (
        <section className="panel">
          <div className="status-pill positive">Macro · Positive</div>
          <h2>{layers.macro.headline}</h2>
          <div className="macro-grid">
            {layers.macro.points.map((point) => (
              <article key={point.title} className="macro-card">
                <div className="check-inline">✓ Positive</div>
                <h3>{point.title}</h3>
                <p>{point.detail}</p>
                <div className="source">Source: {point.source}</div>
              </article>
            ))}
          </div>
          <p className="disclaimer">{layers.macro.warning}</p>
          <div className="cta-row">
            <button className="btn btn-primary" type="button" onClick={() => setActiveStep('government')}>
              Next: Government →
            </button>
          </div>
        </section>
      )}

      {activeStep === 'government' && (
        <section className="panel">
          <div className="status-pill positive">Government · Positive</div>
          <h2>{layers.government.headline}</h2>
          <div className="policy-grid">
            {layers.government.policies.map((policy) => (
              <article key={policy.id} className="policy-card">
                <div className="check-inline">✓ Active</div>
                <h3>{policy.name}</h3>
                <p className="focus">{policy.focus}</p>
                <p>{policy.why}</p>
              </article>
            ))}
          </div>
          <h3>Government support checklist</h3>
          <ul className="checklist">
            {layers.government.checklist.map((item) => (
              <li key={item}>
                <span className="check-mark">✓</span>
                {item}
              </li>
            ))}
          </ul>
          <div className="cta-row">
            <button className="btn btn-ghost" type="button" onClick={() => setActiveStep('macro')}>
              ← Macro
            </button>
            <button className="btn btn-primary" type="button" onClick={() => setActiveStep('sector')}>
              Next: Sector →
            </button>
          </div>
        </section>
      )}

      {activeStep === 'sector' && (
        <section className="panel">
          <div className="status-pill positive">Sector · Positive filter</div>
          <h2>{layers.sector.headline}</h2>
          <div className="meta-row">
            <span className="meta-pill">{layers.sector.count} positive sectors</span>
            <span className="meta-pill">Tier-1: {layers.sector.tier1_count}</span>
            <span className="meta-pill">Tier-2 (policy-linked): {layers.sector.tier2_count}</span>
          </div>

          <div className="sectors-layout">
            <div className="sector-list">
              {layers.sector.sectors.map((sector) => (
                <button
                  key={sector.id}
                  type="button"
                  className={`sector-row ${selectedSector?.id === sector.id ? 'active' : ''}`}
                  onClick={() => setSelectedSector(sector)}
                >
                  <div className="sector-row-top">
                    <span className={`tier-pill t${sector.tier}`}>T{sector.tier}</span>
                    <strong>{sector.name}</strong>
                  </div>
                  <div className="stars">{stars(sector.growth_probability)}</div>
                  <p>{sector.why_positive}</p>
                </button>
              ))}
            </div>

            {selectedSector && (
              <article className="sector-detail panel" style={{ marginBottom: 0 }}>
                <div className="sector-detail-head">
                  <span className={`tier-pill t${selectedSector.tier}`}>Tier {selectedSector.tier}</span>
                  <h2>{selectedSector.name}</h2>
                  <div className="stars">
                    {stars(selectedSector.growth_probability)} growth probability
                  </div>
                </div>
                <p className="objective">{selectedSector.why_positive}</p>

                <h3>Stack status</h3>
                <div className="tag-row">
                  {Object.entries(selectedSector.stack_status).map(([key, value]) => (
                    <span
                      key={key}
                      className={`meta-pill ${value === 'positive' ? 'pill-positive' : 'pill-pending'}`}
                    >
                      {key}: {value.replaceAll('_', ' ')}
                    </span>
                  ))}
                </div>

                <h3>Positive drivers</h3>
                <ul className="filters">
                  {selectedSector.drivers.map((d) => (
                    <li key={d}>{d}</li>
                  ))}
                </ul>

                <h3>Policy links</h3>
                <div className="tag-row">
                  {selectedSector.linked_policies.map((p) => (
                    <span key={p.id} className="meta-pill">
                      {p.name}
                    </span>
                  ))}
                </div>

                <h3>Validations</h3>
                <ul className="filters">
                  {selectedSector.validations.map((v) => (
                    <li key={v}>{v}</li>
                  ))}
                </ul>

                <h3>Example listed proxies</h3>
                <div className="tag-row">
                  {selectedSector.example_symbols.map((sym) => (
                    <Link key={sym} className="symbol-chip" to={`/stock/${sym}`}>
                      {sym}
                    </Link>
                  ))}
                </div>

                <h3>Next actions</h3>
                <ul className="filters">
                  {selectedSector.next_actions.map((a) => (
                    <li key={a}>{a}</li>
                  ))}
                </ul>
              </article>
            )}
          </div>

          <div className="cta-row" style={{ marginTop: '1.25rem' }}>
            <button className="btn btn-ghost" type="button" onClick={() => setActiveStep('government')}>
              ← Government
            </button>
            <button className="btn btn-primary" type="button" onClick={() => setActiveStep('fundamentals')}>
              Next: Fundamentals →
            </button>
            <Link className="btn btn-ghost" to="/screener?strategy=buy_hold&tier=2">
              Screen positive tiers
            </Link>
          </div>
        </section>
      )}

      {activeStep === 'fundamentals' && (
        <section className="panel">
          <div className="status-pill pending">Fundamentals · Company gates required</div>
          <h2>{layers.fundamentals.headline}</h2>
          <div className="gate-grid">
            {layers.fundamentals.gates.map((gate) => (
              <article key={gate.gate} className="gate-card">
                <div className="check-inline">✓ Must be positive</div>
                <h3>{gate.gate}</h3>
                <p className="focus">{gate.positive}</p>
                <p>{gate.why}</p>
              </article>
            ))}
          </div>
          <h3>Buy &amp; Hold positive checklist</h3>
          <ul className="checklist">
            {layers.fundamentals.buy_hold_checklist.map((item) => (
              <li key={item}>
                <span className="check-mark">✓</span>
                {item}
              </li>
            ))}
          </ul>
          <div className="cta-row">
            <button className="btn btn-ghost" type="button" onClick={() => setActiveStep('sector')}>
              ← Sector
            </button>
            <button className="btn btn-primary" type="button" onClick={() => setActiveStep('valuation')}>
              Next: Valuation →
            </button>
          </div>
        </section>
      )}

      {activeStep === 'valuation' && (
        <section className="panel">
          <div className="status-pill pending">Valuation · Discipline required</div>
          <h2>{layers.valuation.headline}</h2>
          <div className="gate-grid">
            {layers.valuation.gates.map((gate) => (
              <article key={gate.gate} className="gate-card">
                <div className="check-inline">✓ Must be positive</div>
                <h3>{gate.gate}</h3>
                <p className="focus">{gate.positive}</p>
                <p>{gate.why}</p>
              </article>
            ))}
          </div>
          <div className="cta-row">
            <button className="btn btn-ghost" type="button" onClick={() => setActiveStep('fundamentals')}>
              ← Fundamentals
            </button>
            <button className="btn btn-primary" type="button" onClick={() => setActiveStep('technical')}>
              Next: Technical →
            </button>
          </div>
        </section>
      )}

      {activeStep === 'technical' && (
        <section className="panel">
          <div className="status-pill pending">Technical · Entry timing only</div>
          <h2>{layers.technical.headline}</h2>
          <div className="gate-grid">
            {layers.technical.gates.map((gate) => (
              <article key={gate.gate} className="gate-card">
                <div className="check-inline">✓ Prefer positive</div>
                <h3>{gate.gate}</h3>
                <p className="focus">{gate.positive}</p>
                <p>{gate.why}</p>
              </article>
            ))}
          </div>
          <h3>Swing positive checklist</h3>
          <ul className="checklist">
            {layers.technical.swing_checklist.map((item) => (
              <li key={item}>
                <span className="check-mark">✓</span>
                {item}
              </li>
            ))}
          </ul>

          <h3>Decision flow</h3>
          <ol className="decision-flow">
            {data.decision_flow.map((step) => (
              <li key={step}>{step}</li>
            ))}
          </ol>

          <div className="cta-row">
            <button className="btn btn-ghost" type="button" onClick={() => setActiveStep('valuation')}>
              ← Valuation
            </button>
            <Link className="btn btn-primary" to="/pipeline">
              Run 3-stage pipeline
            </Link>
            <Link className="btn btn-ghost" to="/screener">
              Open screener
            </Link>
          </div>
          <p className="disclaimer">{data.disclaimer}</p>
        </section>
      )}
    </>
  )
}
