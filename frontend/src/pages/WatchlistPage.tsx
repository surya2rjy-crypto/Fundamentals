import { useEffect, useState } from 'react'
import { exportCsvUrl, fetchStressTest, fetchWatchlist } from '../api'
import ResultsTable from '../components/ResultsTable'
import type { StressTestResult, WatchlistItem } from '../types'

export default function WatchlistPage() {
  const [items, setItems] = useState<Array<WatchlistItem & Partial<StressTestResult>>>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    setLoading(true)
    Promise.all([fetchWatchlist(true), fetchStressTest({ minScore: 0, top10Only: true })])
      .then(([wl, st]) => {
        const bySym = new Map(st.results.map((r) => [r.symbol, r]))
        const merged: Array<WatchlistItem & Partial<StressTestResult>> = wl.items.map((item) => {
          const scored = bySym.get(item.symbol)
          return scored ? { ...item, ...scored } : item
        })
        merged.sort((a, b) => (a.rank || 99) - (b.rank || 99))
        setItems(merged)
      })
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="shell section">
      <div className="section-head">
        <div>
          <h2>Top 10 watchlist</h2>
          <p>
            1–3 year high-conviction set across defence, power, EMS and specialty chemicals —
            stress-tested against the Q10 mandate.
          </p>
        </div>
        <a className="btn btn-ghost" href={exportCsvUrl(true)}>
          Export CSV
        </a>
      </div>

      {loading && <div className="loading">Loading watchlist…</div>}
      {error && <div className="error">{error}</div>}
      {!loading && !error && <ResultsTable rows={items} showScore />}
    </div>
  )
}
