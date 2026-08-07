import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { exportCsvUrl, fetchThemes, runScreen } from '../api'
import type { ScreenedStock, ThemeId } from '../types'
import { formatNumber, formatPct, gateClass, scoreTone, themeLabel } from '../utils'

export default function StressTestPage() {
  const [minScore, setMinScore] = useState(7)
  const [minPromoter, setMinPromoter] = useState(55)
  const [minFii, setMinFii] = useState(5)
  const [theme, setTheme] = useState('')
  const [requireGates, setRequireGates] = useState(true)
  const [policyOnly, setPolicyOnly] = useState(true)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [results, setResults] = useState<ScreenedStock[]>([])
  const [meta, setMeta] = useState({ fetched: 0, passed: 0, universe: 0, at: '' })
  const [themes, setThemes] = useState<Array<{ id: ThemeId; title: string }>>([])

  async function run(refresh = false) {
    setLoading(true)
    setError(null)
    try {
      const data = await runScreen({
        minScore,
        limit: 40,
        theme: theme || undefined,
        refresh,
        requireAllHardGates: requireGates,
        minPromoter,
        minFii,
        policyThemesOnly: policyOnly,
      })
      setResults(data.results)
      setMeta({
        fetched: data.fetched,
        passed: data.passed_gates,
        universe: data.universe_size,
        at: data.generated_at,
      })
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Screen failed')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchThemes()
      .then((res) => setThemes(res.themes.map((t) => ({ id: t.id, title: t.title }))))
      .catch(() => undefined)
    void run(false)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  return (
    <div className="shell section">
      <div className="section-head">
        <div>
          <h2>Live Q10 screen</h2>
          <p>
            Pulls Screener.in promoter/FII/DII + quarterly growth and Yahoo quotes, then applies
            your hard gates. Re-run anytime — output tracks fresh filings.
          </p>
        </div>
        <a className="btn btn-ghost" href={exportCsvUrl(minScore)}>
          Export CSV
        </a>
      </div>

      <div className="toolbar panel">
        <div className="field">
          <label htmlFor="minScore">Min score</label>
          <input
            id="minScore"
            type="number"
            min={0}
            max={10}
            step={0.5}
            value={minScore}
            onChange={(e) => setMinScore(Number(e.target.value))}
          />
        </div>
        <div className="field">
          <label htmlFor="minPromoter">Min promoter %</label>
          <input
            id="minPromoter"
            type="number"
            min={0}
            max={100}
            step={1}
            value={minPromoter}
            onChange={(e) => setMinPromoter(Number(e.target.value))}
          />
        </div>
        <div className="field">
          <label htmlFor="minFii">Min FII %</label>
          <input
            id="minFii"
            type="number"
            min={0}
            max={100}
            step={0.5}
            value={minFii}
            onChange={(e) => setMinFii(Number(e.target.value))}
          />
        </div>
        <div className="field">
          <label htmlFor="theme">Theme</label>
          <select id="theme" value={theme} onChange={(e) => setTheme(e.target.value)}>
            <option value="">All</option>
            {themes.map((t) => (
              <option key={t.id} value={t.id}>
                {t.title}
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label htmlFor="gates">Hard gates</label>
          <select
            id="gates"
            value={requireGates ? 'yes' : 'no'}
            onChange={(e) => setRequireGates(e.target.value === 'yes')}
          >
            <option value="yes">Require all (pass/soft)</option>
            <option value="no">Score only</option>
          </select>
        </div>
        <div className="field">
          <label htmlFor="policy">Policy themes</label>
          <select
            id="policy"
            value={policyOnly ? 'yes' : 'no'}
            onChange={(e) => setPolicyOnly(e.target.value === 'yes')}
          >
            <option value="yes">Core themes only</option>
            <option value="no">Any theme</option>
          </select>
        </div>
        <button className="btn btn-primary" type="button" disabled={loading} onClick={() => void run(false)}>
          {loading ? 'Running…' : 'Run screen'}
        </button>
        <button className="btn btn-ghost" type="button" disabled={loading} onClick={() => void run(true)}>
          Force refresh
        </button>
      </div>

      {meta.at && (
        <p className="muted">
          {new Date(meta.at).toLocaleString()} · universe {meta.universe} · fetched {meta.fetched} ·
          gate-passers {meta.passed} · shown {results.length}
        </p>
      )}
      {error && <div className="error">{error}</div>}

      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Company</th>
              <th>Theme</th>
              <th>Score</th>
              <th>Gates</th>
              <th>Promoter</th>
              <th>FII / Δ</th>
              <th>DII Δ</th>
              <th>Rev / PAT</th>
              <th>Price</th>
            </tr>
          </thead>
          <tbody>
            {results.map((row) => (
              <tr key={row.symbol}>
                <td>
                  <Link className="symbol-link" to={`/stock/${row.symbol}`}>
                    {row.symbol}
                  </Link>
                  <div className="muted" style={{ fontSize: '0.85rem' }}>
                    {row.name}
                  </div>
                </td>
                <td>{themeLabel(row.theme)}</td>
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
                <td>{formatPct(row.stock.promoter_pct)}</td>
                <td>
                  {formatPct(row.stock.fii_pct)} / {row.stock.fii_change_qoq?.toFixed(2) ?? '—'}
                </td>
                <td>{row.stock.dii_change_qoq?.toFixed(2) ?? '—'}</td>
                <td>
                  {formatPct(row.stock.revenue_growth_yoy)} / {formatPct(row.stock.pat_growth_yoy)}
                </td>
                <td>{formatNumber(row.stock.price, 2)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
