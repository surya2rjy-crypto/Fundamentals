import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { fetchThemes } from '../api'
import type { ThemeMeta } from '../types'

export default function ThemesPage() {
  const [themes, setThemes] = useState<ThemeMeta[]>([])
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchThemes()
      .then((res) => setThemes(res.themes))
      .catch((err: Error) => setError(err.message))
  }, [])

  return (
    <div className="shell section">
      <div className="section-head">
        <div>
          <h2>Structural themes</h2>
          <p>
            Defence, power infrastructure, electronics manufacturing and battery materials —
            where government policy, capex and domestic manufacturing align.
          </p>
        </div>
      </div>

      {error && <div className="error">{error}</div>}

      <div className="grid-2">
        {themes.map((theme) => (
          <article key={theme.id} className="panel theme-card">
            <h3>{theme.title}</h3>
            <p>{theme.headline}</p>
            <p className="muted">{theme.policy_backdrop}</p>
            <h4 style={{ marginBottom: '0.4rem' }}>Positive points</h4>
            <ul className="criteria-list">
              {theme.positive_points.map((p) => (
                <li key={p}>
                  <span className="check">✓</span>
                  <span>{p}</span>
                </li>
              ))}
            </ul>
            <div className="chip-row" style={{ marginTop: '0.9rem' }}>
              {theme.best_names.map((sym) => (
                <Link key={sym} className="chip" to={`/stock/${sym}`}>
                  {sym}
                </Link>
              ))}
            </div>
          </article>
        ))}
      </div>
    </div>
  )
}
