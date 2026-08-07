import { useEffect, useState } from 'react'
import { runPipeline } from '../api'
import { ResultsTable } from '../components/ResultsTable'
import type { PipelineResponse, StrategyId } from '../types'

export function PipelinePage() {
  const [strategy, setStrategy] = useState<StrategyId>('buy_hold')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [data, setData] = useState<PipelineResponse | null>(null)

  async function run(refresh = false) {
    setLoading(true)
    setError(null)
    try {
      setData(await runPipeline(strategy, refresh))
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Pipeline failed')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void run(false)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [strategy])

  return (
    <>
      <section className="hero">
        <p className="eyebrow">Professional narrowing · 100 → 20 → 5</p>
        <h1>3-stage investment pipeline</h1>
        <p className="hero-lead">
          Mirror how institutional desks shrink a large universe into a high-conviction
          book — without reversing the macro → sector → company order.
        </p>
      </section>

      <section className="panel">
        <div className="controls">
          <div className="field">
            <label htmlFor="pipeStrategy">Mandate</label>
            <select
              id="pipeStrategy"
              value={strategy}
              onChange={(e) => setStrategy(e.target.value as StrategyId)}
            >
              <option value="buy_hold">Buy &amp; Hold</option>
              <option value="multibagger">Multibagger</option>
              <option value="swing">Swing</option>
            </select>
          </div>
          <button className="btn btn-primary" type="button" disabled={loading} onClick={() => void run(false)}>
            {loading ? 'Running…' : 'Run pipeline'}
          </button>
          <button className="btn btn-ghost" type="button" disabled={loading} onClick={() => void run(true)}>
            Refresh data
          </button>
        </div>

        {loading && <div className="status-banner loading">Running stage gates across the NSE universe…</div>}
        {error && <div className="status-banner error">{error}</div>}

        {data && (
          <>
            <div className="pipeline-live">
              {data.stages.map((stage) => (
                <div key={stage.stage} className="pipeline-live-card">
                  <div className="index">Stage {stage.stage}</div>
                  <h3>{stage.name}</h3>
                  <div className="horizon">
                    {stage.from_count} → {stage.to_count}
                  </div>
                  <p>{stage.focus}</p>
                  <div className="score">{stage.candidate_count}</div>
                  <div className="muted">candidates passed</div>
                </div>
              ))}
            </div>

            <h2 style={{ fontFamily: 'var(--font-display)' }}>High conviction (Stage 3)</h2>
            <ResultsTable rows={data.high_conviction} strategy={strategy} />

            {data.stages[1] && (
              <>
                <h2 style={{ fontFamily: 'var(--font-display)' }}>Stage 2 deep list</h2>
                <ResultsTable rows={data.stages[1].results} strategy={strategy} />
              </>
            )}

            <p className="disclaimer">{data.disclaimer}</p>
          </>
        )}
      </section>
    </>
  )
}
