import { useEffect, useState } from 'react'
import { exportCsvUrl, runScreen } from '../api'
import ResultsTable from '../components/ResultsTable'
import type { ScreenedStock } from '../types'

export default function WatchlistPage() {
  const [items, setItems] = useState<ScreenedStock[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [generatedAt, setGeneratedAt] = useState('')

  function load(refresh = false) {
    setLoading(true)
    setError(null)
    runScreen({ minScore: 0, limit: 10, requireAllHardGates: true, refresh })
      .then((res) => {
        setItems(res.results)
        setGeneratedAt(res.generated_at)
      })
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    load(false)
  }, [])

  return (
    <div className="shell section">
      <div className="section-head">
        <div>
          <h2>Current gate-passers</h2>
          <p>
            Top names that clear the live hard gates right now. This is not a fixed Top 10 —
            re-run after new shareholding/results and the set will change.
          </p>
        </div>
        <div className="cta-row">
          <button className="btn btn-primary" type="button" onClick={() => load(true)} disabled={loading}>
            {loading ? 'Screening…' : 'Refresh live'}
          </button>
          <a className="btn btn-ghost" href={exportCsvUrl(0)}>
            Export CSV
          </a>
        </div>
      </div>

      {generatedAt && (
        <p className="muted">Generated {new Date(generatedAt).toLocaleString()}</p>
      )}
      {error && <div className="error">{error}</div>}
      {loading && <div className="loading">Fetching live shareholding + quarters…</div>}
      {!loading && !error && <ResultsTable rows={items} />}
    </div>
  )
}
