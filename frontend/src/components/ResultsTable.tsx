import { Link } from 'react-router-dom'
import type { StressTestResult, WatchlistItem } from '../types'
import { formatDelta, formatPct, gateClass, scoreTone, starsLabel, themeLabel } from '../utils'

type Props = {
  rows: Array<WatchlistItem & Partial<StressTestResult>>
  showScore?: boolean
}

export default function ResultsTable({ rows, showScore = false }: Props) {
  if (!rows.length) {
    return <div className="empty">No names match the current filters.</div>
  }

  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>#</th>
            <th>Company</th>
            <th>Theme</th>
            <th>Results</th>
            <th>Promoter</th>
            <th>FII</th>
            <th>DII Δ</th>
            <th>Conviction</th>
            {showScore && <th>Q10 Score</th>}
            {showScore && <th>Gates</th>}
            {showScore && <th>Multibagger</th>}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, idx) => (
            <tr key={row.symbol}>
              <td>{row.rank < 99 ? row.rank : idx + 1}</td>
              <td>
                <Link className="symbol-link" to={`/stock/${row.symbol}`}>
                  {row.symbol}
                </Link>
                <div className="muted" style={{ fontSize: '0.85rem' }}>
                  {row.name}
                </div>
              </td>
              <td>{themeLabel(row.theme)}</td>
              <td>{row.results_grade}</td>
              <td>{formatPct(row.promoter_pct)}</td>
              <td>{formatPct(row.fii_pct)}</td>
              <td>{formatDelta(row.dii_change)}</td>
              <td>{starsLabel(row.stars)}</td>
              {showScore && (
                <td>
                  {row.overall_score != null ? (
                    <span className={`badge ${scoreTone(row.overall_score)}`}>
                      {row.overall_score.toFixed(1)} · {row.grade}
                    </span>
                  ) : (
                    '—'
                  )}
                </td>
              )}
              {showScore && (
                <td>
                  {row.gates_passed != null ? (
                    <span className={`gate ${gateClass((row.gates_passed / (row.gates_total || 1)) >= 0.8 ? 'pass' : 'soft')}`}>
                      {row.gates_passed}/{row.gates_total}
                    </span>
                  ) : (
                    '—'
                  )}
                </td>
              )}
              {showScore && <td>{row.multibagger_probability ?? '—'}</td>}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
