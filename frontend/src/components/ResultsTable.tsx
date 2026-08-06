import { Link } from 'react-router-dom'
import type { ScreenedStock } from '../types'
import { formatDelta, formatPct, gateClass, scoreTone, themeLabel } from '../utils'

type Props = {
  rows: ScreenedStock[]
}

export default function ResultsTable({ rows }: Props) {
  if (!rows.length) {
    return (
      <div className="empty">
        No names currently clear every live gate. Relax filters or refresh after new filings.
      </div>
    )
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
            <th>Rev YoY</th>
            <th>Score</th>
            <th>Gates</th>
            <th>Odds</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => {
            const s = row.stock
            return (
              <tr key={row.symbol}>
                <td>{row.rank}</td>
                <td>
                  <Link className="symbol-link" to={`/stock/${row.symbol}`}>
                    {row.symbol}
                  </Link>
                  <div className="muted" style={{ fontSize: '0.85rem' }}>
                    {row.name}
                  </div>
                </td>
                <td>{themeLabel(row.theme)}</td>
                <td>{s.results_grade}</td>
                <td>{formatPct(s.promoter_pct)}</td>
                <td>
                  {formatPct(s.fii_pct)}
                  <div className="muted" style={{ fontSize: '0.75rem' }}>
                    {formatDelta(s.fii_change_qoq)}
                  </div>
                </td>
                <td>{formatDelta(s.dii_change_qoq)}</td>
                <td>{formatPct(s.revenue_growth_yoy)}</td>
                <td>
                  <span className={`badge ${scoreTone(row.overall_score)}`}>
                    {row.overall_score.toFixed(1)} · {row.grade}
                  </span>
                </td>
                <td>
                  <span
                    className={`gate ${gateClass(row.gates_passed === row.gates_total ? 'pass' : 'soft')}`}
                  >
                    {row.gates_passed}/{row.gates_total}
                  </span>
                </td>
                <td>{row.multibagger_probability}</td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}
