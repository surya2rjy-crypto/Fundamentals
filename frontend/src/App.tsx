import { useEffect, useMemo, useState } from 'react'
import { fetchStrategies, runScreen } from './api'
import type { ScreenResponse, StrategyId, StrategyMeta } from './types'
import './index.css'

const FALLBACK_STRATEGIES: StrategyMeta[] = [
  {
    id: 'buy_hold',
    title: 'Buy & Hold Compounders',
    horizon: '3–5+ years',
    tagline: 'Businesses you can own through cycles',
    objective: '',
    key_filters: [],
    risk_note: '',
  },
  {
    id: 'multibagger',
    title: 'Multibagger Contenders',
    horizon: '3–7 years (asymmetric)',
    tagline: 'Growth + capital efficiency at a workable price',
    objective: '',
    key_filters: [],
    risk_note: '',
  },
  {
    id: 'swing',
    title: 'Swing Candidates',
    horizon: 'Under 12 months',
    tagline: 'Liquid strength with a tactical entry window',
    objective: '',
    key_filters: [],
    risk_note: '',
  },
]

function formatNumber(value: number | null | undefined, digits = 1): string {
  if (value === null || value === undefined || Number.isNaN(value)) return '—'
  return value.toLocaleString('en-IN', {
    maximumFractionDigits: digits,
    minimumFractionDigits: 0,
  })
}

function formatPct(value: number | null | undefined): string {
  if (value === null || value === undefined || Number.isNaN(value)) return '—'
  return `${value.toFixed(1)}%`
}

function verdictClass(verdict: string): string {
  if (verdict.startsWith('Strong')) return 'strong'
  if (verdict.startsWith('Good')) return 'good'
  if (verdict.startsWith('Watch')) return 'watch'
  return 'weak'
}

export default function App() {
  const [strategies, setStrategies] = useState<StrategyMeta[]>(FALLBACK_STRATEGIES)
  const [strategy, setStrategy] = useState<StrategyId>('buy_hold')
  const [limit, setLimit] = useState(20)
  const [minScore, setMinScore] = useState(60)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [data, setData] = useState<ScreenResponse | null>(null)

  useEffect(() => {
    fetchStrategies()
      .then((res) => {
        if (res.strategies?.length) setStrategies(res.strategies)
      })
      .catch(() => {
        /* offline fallback cards remain */
      })
  }, [])

  const activeMeta = useMemo(
    () => strategies.find((item) => item.id === strategy) ?? FALLBACK_STRATEGIES[0],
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
    // Initial load for default strategy only
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-mark">
            Nivesh<span>Lens</span>
          </div>
          <div className="brand-sub">Indian fundamentals screener · NSE</div>
        </div>
        <div className="market-chip">Three mandates · One research desk</div>
      </header>

      <section className="hero">
        <h1>Screen fundamentally strong Indian stocks — by purpose.</h1>
        <p>
          Separate long-term compounders, multibagger contenders, and sub-12-month
          swing candidates with transparent scoring — not a single blended ranking.
        </p>
      </section>

      <div className="strategy-grid">
        {strategies.map((item, index) => (
          <button
            key={item.id}
            type="button"
            className={`strategy-card ${strategy === item.id ? 'active' : ''}`}
            onClick={() => setStrategy(item.id)}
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
            <select
              id="limit"
              value={limit}
              onChange={(e) => setLimit(Number(e.target.value))}
            >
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
          <button
            className="btn btn-primary"
            type="button"
            disabled={loading}
            onClick={() => void handleScreen(false)}
          >
            {loading ? 'Screening…' : 'Run screen'}
          </button>
          <button
            className="btn btn-ghost"
            type="button"
            disabled={loading}
            onClick={() => void handleScreen(true)}
          >
            Refresh data
          </button>
        </div>

        <h2 style={{ fontFamily: 'var(--font-display)', marginTop: 0 }}>
          {activeMeta.title}
        </h2>
        <p className="objective">
          {data?.strategy.objective || activeMeta.tagline}
        </p>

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
            Fetching NSE fundamentals and scoring the universe…
          </div>
        )}
        {error && <div className="status-banner error">{error}</div>}

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>#</th>
                <th>Stock</th>
                <th>Price</th>
                <th>Mcap (₹ Cr)</th>
                <th>PE</th>
                <th>ROE</th>
                <th>Rev / EPS gr</th>
                <th>D/E</th>
                <th>Score</th>
                <th>Why it fits</th>
              </tr>
            </thead>
            <tbody>
              {!loading && data?.results.length === 0 && (
                <tr>
                  <td colSpan={10}>
                    <div className="empty">
                      No names cleared the filters. Lower the minimum score or refresh data.
                    </div>
                  </td>
                </tr>
              )}
              {data?.results.map((row) => (
                <tr key={row.metrics.symbol}>
                  <td>{row.rank}</td>
                  <td>
                    <div className="symbol">{row.metrics.symbol}</div>
                    <div className="muted">{row.metrics.name}</div>
                    <div className="muted">{row.metrics.sector}</div>
                  </td>
                  <td>{formatNumber(row.metrics.price, 2)}</td>
                  <td>{formatNumber(row.metrics.market_cap_cr, 0)}</td>
                  <td>{formatNumber(row.metrics.pe, 1)}</td>
                  <td>{formatPct(row.metrics.roe)}</td>
                  <td>
                    {formatPct(row.metrics.revenue_growth)}
                    <div className="muted">{formatPct(row.metrics.earnings_growth)} EPS</div>
                  </td>
                  <td>{formatNumber(row.metrics.debt_to_equity, 2)}</td>
                  <td>
                    <div className="score">{row.score.total.toFixed(1)}</div>
                    <span className={`verdict ${verdictClass(row.verdict)}`}>
                      {row.verdict}
                    </span>
                  </td>
                  <td>
                    <div className="reasons">
                      {row.score.reasons.map((reason) => (
                        <span key={reason}>{reason}</span>
                      ))}
                      {row.score.flags.map((flag) => (
                        <span key={flag} className="flags">
                          <span>{flag}</span>
                        </span>
                      ))}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <p className="disclaimer">
          {data?.disclaimer ??
            'Educational screening only — not investment advice. Verify with primary filings before acting.'}
          {data?.strategy.risk_note ? ` ${data.strategy.risk_note}` : ''}
        </p>
      </section>
    </div>
  )
}
