import { useEffect, useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router-dom'
import { fetchStock } from '../api'
import { ScoreBars } from '../components/ResultsTable'
import type { StockDetailResponse, StrategyId } from '../types'
import { formatNumber, formatPct, stars, verdictClass } from '../utils'

export function StockPage() {
  const { symbol = '' } = useParams()
  const [params] = useSearchParams()
  const strategy = (params.get('strategy') as StrategyId) || 'buy_hold'
  const [data, setData] = useState<StockDetailResponse | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    setLoading(true)
    fetchStock(symbol, strategy)
      .then(setData)
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed'))
      .finally(() => setLoading(false))
  }, [symbol, strategy])

  if (loading) return <div className="status-banner loading">Loading {symbol}…</div>
  if (error) return <div className="status-banner error">{error}</div>
  if (!data) return null

  const m = data.metrics
  const research = data.research_sector as {
    name?: string
    tier?: number
    growth_probability?: number
    why?: string
    validation?: string[]
    risks?: string[]
  }

  return (
    <>
      <section className="hero stock-hero">
        <p className="eyebrow">
          <Link to="/screener">← Screener</Link>
        </p>
        <h1>
          {m.symbol} <span className="muted-title">{m.name}</span>
        </h1>
        <p className="hero-lead">
          {m.sector}
          {research.name ? ` · Research map: ${research.name}` : ''}
          {research.tier ? ` · Tier ${research.tier}` : ''}
        </p>
        <div className="meta-row">
          <span className="meta-pill">₹ {formatNumber(m.price, 2)}</span>
          <span className="meta-pill">Mcap ₹ {formatNumber(m.market_cap_cr, 0)} Cr</span>
          <span className="meta-pill">PE {formatNumber(m.pe, 1)}</span>
          <span className="meta-pill">ROE {formatPct(m.roe)}</span>
          <span className={`verdict ${verdictClass(data.verdict)}`}>{data.verdict}</span>
        </div>
      </section>

      <div className="stock-layout">
        <section className="panel">
          <div className="score-hero">
            <div>
              <div className="muted">Institutional score</div>
              <div className="score xl">{data.score.total.toFixed(1)}</div>
              <div>{data.interpretation}</div>
              <div className="muted">{data.fit}</div>
            </div>
            <div className="metric-mini-grid">
              <div>
                <span>Rev growth</span>
                <strong>{formatPct(m.revenue_growth)}</strong>
              </div>
              <div>
                <span>EPS growth</span>
                <strong>{formatPct(m.earnings_growth)}</strong>
              </div>
              <div>
                <span>D/E</span>
                <strong>{formatNumber(m.debt_to_equity, 2)}</strong>
              </div>
              <div>
                <span>FCF (₹ Cr)</span>
                <strong>{formatNumber(m.free_cashflow_cr, 0)}</strong>
              </div>
              <div>
                <span>Margin</span>
                <strong>{formatPct(m.profit_margin)}</strong>
              </div>
              <div>
                <span>52w position</span>
                <strong>{formatNumber(m.position_in_52w_range, 0)}%</strong>
              </div>
            </div>
          </div>

          <h2>100-point breakdown</h2>
          <ScoreBars scores={data.score.category_scores} weights={data.score.weights_used} />

          <div className="reasons" style={{ marginTop: '1rem' }}>
            {data.score.reasons.map((r) => (
              <span key={r}>{r}</span>
            ))}
            {data.score.flags.map((f) => (
              <span key={f} className="flag-chip">
                {f}
              </span>
            ))}
          </div>
        </section>

        <aside className="panel">
          <h2>Sector thesis</h2>
          {research.growth_probability != null && (
            <div className="stars">{stars(research.growth_probability)}</div>
          )}
          <p>{research.why ?? 'Not mapped to a high-conviction research sector.'}</p>
          {research.validation && (
            <>
              <h3>Validations</h3>
              <ul className="filters">
                {research.validation.map((v) => (
                  <li key={v}>{v}</li>
                ))}
              </ul>
            </>
          )}
          {research.risks && (
            <>
              <h3>Risks</h3>
              <ul className="filters risk">
                {research.risks.map((r) => (
                  <li key={r}>{r}</li>
                ))}
              </ul>
            </>
          )}

          <h3>Reminders</h3>
          <ul className="filters">
            {(data.checklist_hints.buy_hold ?? []).map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </aside>
      </div>
    </>
  )
}
