import { useEffect, useState } from 'react'
import { fetchParameters } from '../api'
import type { ParameterCatalog } from '../types'

export default function GatesPage() {
  const [data, setData] = useState<ParameterCatalog | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchParameters()
      .then(setData)
      .catch((err: Error) => setError(err.message))
  }, [])

  return (
    <div className="shell section">
      <div className="section-head">
        <div>
          <h2>50+ parameter framework</h2>
          <p>
            Eleven categories spanning results, ownership, macro, management, governance,
            balance sheet, quality, runway, valuation, moat and multibagger probability.
          </p>
        </div>
      </div>

      {error && <div className="error">{error}</div>}

      {data && (
        <>
          <div className="panel" style={{ marginBottom: '1rem' }}>
            <strong>{data.count} parameters</strong>
            <span className="muted"> · {data.hard_gates.length} hard research gates</span>
            <div className="chip-row" style={{ marginTop: '0.75rem' }}>
              {data.hard_gates.map((g) => (
                <span key={g.id} className="chip">
                  {g.name}
                </span>
              ))}
            </div>
          </div>

          <div className="grid-2">
            {data.categories.map((cat) => (
              <article key={cat.id} className="panel">
                <h3 style={{ fontFamily: 'var(--font-display)', marginTop: 0 }}>{cat.label}</h3>
                <p className="muted" style={{ marginTop: 0 }}>
                  {cat.parameters.length} parameters
                </p>
                {cat.parameters.map((p) => (
                  <div key={p.id} className="param-row">
                    <div>
                      {p.name}
                      {p.hard_gate && (
                        <span className="gate soft" style={{ marginLeft: '0.4rem' }}>
                          hard gate
                        </span>
                      )}
                      <div className="muted" style={{ fontSize: '0.82rem' }}>
                        {p.description}
                      </div>
                    </div>
                    <div className="muted">w {p.weight.toFixed(1)}</div>
                  </div>
                ))}
              </article>
            ))}
          </div>
        </>
      )}
    </div>
  )
}
