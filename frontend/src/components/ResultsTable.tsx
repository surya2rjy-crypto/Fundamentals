import { Link } from 'react-router-dom'
import type { ScreenedStock } from '../types'
import { formatNumber, formatPct, verdictClass } from '../utils'

export function ScoreBars({
  scores,
  weights,
}: {
  scores: Record<string, number>
  weights?: Record<string, number>
}) {
  const entries = Object.entries(scores)
  if (!entries.length) return null
  return (
    <div className="score-bars">
      {entries.map(([key, value]) => (
        <div key={key} className="score-bar-row">
          <div className="score-bar-label">
            <span>{key.replaceAll('_', ' ')}</span>
            {weights?.[key] != null && <em>{weights[key]} pts</em>}
          </div>
          <div className="score-bar-track">
            <div className="score-bar-fill" style={{ width: `${Math.min(100, value)}%` }} />
          </div>
          <div className="score-bar-value">{value.toFixed(0)}</div>
        </div>
      ))}
    </div>
  )
}

export function ResultsTable({
  rows,
  strategy,
}: {
  rows: ScreenedStock[]
  strategy: string
}) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>#</th>
            <th>Stock</th>
            <th>Tier</th>
            <th>Price</th>
            <th>Mcap (₹ Cr)</th>
            <th>PE</th>
            <th>ROE</th>
            <th>Rev / EPS</th>
            <th>D/E</th>
            <th>Score</th>
            <th>Why</th>
          </tr>
        </thead>
        <tbody>
          {rows.length === 0 && (
            <tr>
              <td colSpan={11}>
                <div className="empty">No names cleared filters. Lower min score or refresh.</div>
              </td>
            </tr>
          )}
          {rows.map((row) => (
            <tr key={row.metrics.symbol}>
              <td>{row.rank}</td>
              <td>
                <Link className="symbol" to={`/stock/${row.metrics.symbol}?strategy=${strategy}`}>
                  {row.metrics.symbol}
                </Link>
                <div className="muted">{row.metrics.name}</div>
                <div className="muted">{row.metrics.sector}</div>
              </td>
              <td>
                {row.metrics.research_tier ? (
                  <span className={`tier-pill t${row.metrics.research_tier}`}>
                    T{row.metrics.research_tier}
                  </span>
                ) : (
                  '—'
                )}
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
                <span className={`verdict ${verdictClass(row.verdict)}`}>{row.verdict}</span>
              </td>
              <td>
                <div className="reasons">
                  {row.score.reasons.map((reason) => (
                    <span key={reason}>{reason}</span>
                  ))}
                  {row.score.flags.map((flag) => (
                    <span key={flag} className="flag-chip">
                      {flag}
                    </span>
                  ))}
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
