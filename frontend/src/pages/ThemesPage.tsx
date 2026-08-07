import { useEffect, useState } from 'react'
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
          <h2>Policy themes</h2>
          <p>
            Theme tags classify the screening universe for the policy-tailwind gate. Stocks are not
            pre-picked here — the live screen decides who qualifies.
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
            <div className="chip-row">
              {theme.structural_drivers.map((d) => (
                <span key={d} className="chip">
                  {d}
                </span>
              ))}
            </div>
          </article>
        ))}
      </div>
    </div>
  )
}
