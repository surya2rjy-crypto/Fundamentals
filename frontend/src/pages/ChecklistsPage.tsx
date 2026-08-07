import { useEffect, useState } from 'react'
import { fetchFramework } from '../api'
import type { FrameworkResponse } from '../types'

const ORDER = ['buy_hold', 'multibagger', 'swing', 'government', 'red_flags'] as const

export function ChecklistsPage() {
  const [data, setData] = useState<FrameworkResponse | null>(null)
  const [active, setActive] = useState<string>('buy_hold')
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchFramework()
      .then(setData)
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed'))
  }, [])

  if (error) return <div className="status-banner error">{error}</div>
  if (!data) return <div className="status-banner loading">Loading checklists…</div>

  const list = data.checklists[active]

  return (
    <>
      <section className="hero">
        <p className="eyebrow">Mandate-specific gates</p>
        <h1>Fundamental &amp; trading checklists</h1>
        <p className="hero-lead">
          Separate what to check for buy-&amp;-hold strength, multibagger asymmetry, and
          sub-12-month swings — plus government support and red flags.
        </p>
      </section>

      <div className="tier-filters">
        {ORDER.map((key) =>
          data.checklists[key] ? (
            <button
              key={key}
              type="button"
              className={`chip-btn ${active === key ? 'active' : ''}`}
              onClick={() => setActive(key)}
            >
              {data.checklists[key].title}
            </button>
          ) : null,
        )}
      </div>

      {list && (
        <section className={`panel checklist-panel ${active === 'red_flags' ? 'danger' : ''}`}>
          <h2>{list.title}</h2>
          <div className="horizon">{list.horizon}</div>
          <ul className="checklist">
            {list.items.map((item) => (
              <li key={item}>
                <span className="check-mark">{active === 'red_flags' ? '✕' : '✓'}</span>
                {item}
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  )
}
