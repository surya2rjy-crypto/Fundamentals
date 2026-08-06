import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { exportCsvUrl, fetchStressTest, fetchThemes } from '../api'
import type { StressTestResult, ThemeId } from '../types'
import { formatNumber, formatPct, gateClass, scoreTone, themeLabel } from '../utils'

export default function StressTestPage() {
  const [minScore, setMinScore] = useState(7)
  const [theme, setTheme] = useState<string>('')
  const [refresh, setRefresh] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [results, setResults] = useState<StressTestResult[]>([])
  const [generatedAt, setGeneratedAt] = useState<string>('')
  const [themes, setThemes] = useState<Array<{ id: ThemeId; title: string }>>([])

  async function run(opts?: { refreshLive?: boolean }) {
    setLoading(true)
    setError(null)
    try {
      const data = await fetchStressTest({
        minScore,
        refresh: opts?.refreshLive ?? refresh,
        theme: theme || undefined,
      })
      setResults(data.results)
      setGeneratedAt(data.generated_at)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Stress-test failed')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchThemes()
      .then((res) => setThemes(res.themes.map((t) => ({ id: t.id, title: t.title }))))
      .catch(() => undefined)
    void run()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  return (
    <div className="shell section">
      <div className="section-head">
        <div>
          <h2>Q10 stress-test</h2>
          <p>
            Weighted score across 50+ parameters with hard gates for promoter, FII/DII,
            results, governance and policy alignment.
          </p>
        </div>
        <a className="btn btn-ghost" href={exportCsvUrl(false)}>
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
          <label htmlFor="theme">Theme</label>
          <select id="theme" value={theme} onChange={(e) => setTheme(e.target.value)}>
            <option value="">All themes</option>
            {themes.map((t) => (
              <option key={t.id} value={t.id}>
                {t.title}
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label htmlFor="refresh">Live quotes</label>
          <select
            id="refresh"
            value={refresh ? 'yes' : 'no'}
            onChange={(e) => setRefresh(e.target.value === 'yes')}
          >
            <option value="no">Cached / on-demand</option>
            <option value="yes">Force refresh</option>
          </select>
        </div>
        <button className="btn btn-primary" type="button" onClick={() => void run({ refreshLive: refresh })} disabled={loading}>
          {loading ? 'Running…' : 'Run stress-test'}
        </button>
      </div>

      {generatedAt && (
        <p className="muted" style={{ marginTop: 0 }}>
          Generated {new Date(generatedAt).toLocaleString()} · {results.length} names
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
              <th>Probability</th>
              <th>Price</th>
              <th>MCap (Cr)</th>
              <th>ROE</th>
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
                <td>{row.multibagger_probability}</td>
                <td>{formatNumber(row.live.price, 2)}</td>
                <td>{formatNumber(row.live.market_cap_cr, 0)}</td>
                <td>{formatPct(row.live.roe)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
