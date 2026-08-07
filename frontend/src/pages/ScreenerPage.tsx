import { useEffect, useMemo, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { csvUrl, fetchStrategies, runScreen } from '../api'
import { ResultsTable } from '../components/ResultsTable'
import type { ScreenResponse, StrategyId, StrategyMeta } from '../types'

const FALLBACK: StrategyMeta[] = [
  {
    id: 'buy_hold',
    title: 'Buy & Hold — Fundamentally Strong',
    horizon: '1–2 years (core)',
    tagline: 'Own quality businesses riding sector tailwinds',
    objective: '',
    key_filters: [],
    risk_note: '',
  },
  {
    id: 'multibagger',
    title: 'Multibagger Contenders',
    horizon: '1–2 years (asymmetric)',
    tagline: 'High growth + efficiency where runway still exists',
    objective: '',
    key_filters: [],
    risk_note: '',
  },
  {
    id: 'swing',
    title: 'Swing Candidates',
    horizon: 'Under 12 months',
    tagline: 'Fundamentals + improving technicals',
    objective: '',
    key_filters: [],
    risk_note: '',
  },
]

export function ScreenerPage() {
  const [params, setParams] = useSearchParams()
  const initialStrategy = (params.get('strategy') as StrategyId) || 'buy_hold'
  const initialTier = params.get('tier') ? Number(params.get('tier')) : null

  const [strategies, setStrategies] = useState<StrategyMeta[]>(FALLBACK)
  const [strategy, setStrategy] = useState<StrategyId>(initialStrategy)
  const [limit, setLimit] = useState(20)
  const [minScore, setMinScore] = useState(60)
  const [tierMax, setTierMax] = useState<number | null>(initialTier)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [data, setData] = useState<ScreenResponse | null>(null)

  useEffect(() => {
    fetchStrategies()
      .then((res) => {
        if (res.strategies?.length) setStrategies(res.strategies)
      })
      .catch(() => undefined)
  }, [])

  const activeMeta = useMemo(
    () => strategies.find((item) => item.id === strategy) ?? FALLBACK[0],
    [strategies, strategy],
  )

  async function handleScreen(refresh = false) {
    setLoading(true)
    setError(null)
    try {
      const response = await runScreen({
        strategy,
        limit,
        min_score: minScore,
        tier_max: tierMax,
        refresh,
      })
      setData(response)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Screening failed')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    void handleScreen(false)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  function selectStrategy(id: StrategyId) {
    setStrategy(id)
    const next = new URLSearchParams(params)
    next.set('strategy', id)
    setParams(next)
  }

  return (
    <>
      <section className="hero">
        <p className="eyebrow">Live NSE fundamentals · Yahoo-sourced</p>
        <h1>Stock screener</h1>
        <p className="hero-lead">
          Three mandates, one institutional scorecard. Filter by purpose — then open any
          symbol for the full 100-point breakdown.
        </p>
      </section>

      <div className="strategy-grid">
        {strategies.map((item, index) => (
          <button
            key={item.id}
            type="button"
            className={`strategy-card ${strategy === item.id ? 'active' : ''}`}
            onClick={() => selectStrategy(item.id)}
          >
            <div className="index">0{index + 1}</div>
            <h2>{item.title}</h2>
            <div className="horizon">{item.horizon}</div>
            <p className="tagline">{item.tagline}</p>
          </button>
        ))}
      </div>

      <section className="panel">
        <div className="controls">
          <div className="field">
            <label htmlFor="limit">Results</label>
            <select id="limit" value={limit} onChange={(e) => setLimit(Number(e.target.value))}>
              {[10, 15, 20, 25, 40].map((n) => (
                <option key={n} value={n}>
                  Top {n}
                </option>
              ))}
            </select>
          </div>
          <div className="field">
            <label htmlFor="minScore">Min score</label>
            <input
              id="minScore"
              type="number"
              min={40}
              max={90}
              value={minScore}
              onChange={(e) => setMinScore(Number(e.target.value))}
            />
          </div>
          <div className="field">
            <label htmlFor="tierMax">Max sector tier</label>
            <select
              id="tierMax"
              value={tierMax ?? ''}
              onChange={(e) => setTierMax(e.target.value ? Number(e.target.value) : null)}
            >
              <option value="">All tiers</option>
              <option value="1">Tier 1 only</option>
              <option value="2">Tier 1–2</option>
              <option value="3">Tier 1–3</option>
            </select>
          </div>
          <button className="btn btn-primary" type="button" disabled={loading} onClick={() => void handleScreen(false)}>
            {loading ? 'Screening…' : 'Run screen'}
          </button>
          <button className="btn btn-ghost" type="button" disabled={loading} onClick={() => void handleScreen(true)}>
            Refresh data
          </button>
          <a className="btn btn-ghost" href={csvUrl(strategy, limit, minScore)}>
            Export CSV
          </a>
        </div>

        <h2 style={{ fontFamily: 'var(--font-display)', marginTop: 0 }}>{activeMeta.title}</h2>
        <p className="objective">{data?.strategy.objective || activeMeta.tagline}</p>

        {(data?.methodology_summary?.length || activeMeta.key_filters.length) > 0 && (
          <ul className="filters">
            {(data?.methodology_summary ?? activeMeta.key_filters).map((line) => (
              <li key={line}>{line}</li>
            ))}
          </ul>
        )}

        {data && (
          <div className="meta-row">
            <span className="meta-pill">Universe {data.universe_size}</span>
            <span className="meta-pill">Evaluated {data.screened}</span>
            <span className="meta-pill">
              Generated {new Date(data.generated_at).toLocaleString('en-IN')}
            </span>
            <span className="meta-pill">Horizon {data.strategy.horizon}</span>
          </div>
        )}

        {loading && (
          <div className="status-banner loading">
            Fetching NSE fundamentals and scoring with the 100-point model…
          </div>
        )}
        {error && <div className="status-banner error">{error}</div>}

        {data && <ResultsTable rows={data.results} strategy={strategy} />}

        <p className="disclaimer">
          {data?.disclaimer ??
            'Educational screening only — not investment advice. Verify with primary filings before acting.'}
          {data?.strategy.risk_note ? ` ${data.strategy.risk_note}` : ''}
        </p>
      </section>
    </>
  )
}
