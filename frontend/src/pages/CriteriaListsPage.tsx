import { useEffect, useMemo, useState } from 'react'
import { exportCsvUrl, fetchCriteria, fetchScreenLists, runCombinationScreen } from '../api'
import ResultsTable from '../components/ResultsTable'
import type { CriterionDef, CriterionId, CriterionListBundle, ScreenResponse } from '../types'

type TabId = 'combination' | CriterionId

export default function CriteriaListsPage() {
  const [catalog, setCatalog] = useState<CriterionDef[]>([])
  const [bundle, setBundle] = useState<CriterionListBundle | null>(null)
  const [comboOverride, setComboOverride] = useState<ScreenResponse | null>(null)
  const [active, setActive] = useState<TabId>('combination')
  const [selected, setSelected] = useState<Set<CriterionId>>(new Set())
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [minPromoter, setMinPromoter] = useState(55)
  const [minFii, setMinFii] = useState(5)
  const [minDii, setMinDii] = useState(5)
  const [comboMinScore, setComboMinScore] = useState(7)
  const [policyOnly, setPolicyOnly] = useState(true)

  async function load(refresh = false) {
    setLoading(true)
    setError(null)
    try {
      const data = await fetchScreenLists({
        minScore: 0,
        combinationMinScore: comboMinScore,
        limit: 50,
        refresh,
        minPromoter,
        minFii,
        minDii,
        policyThemesOnly: policyOnly,
      })
      setBundle(data)
      setComboOverride(null)
      if (data.criterion_catalog?.length) {
        setCatalog(data.criterion_catalog)
        if (selected.size === 0) {
          setSelected(new Set(data.criterion_catalog.map((c) => c.id)))
        }
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load lists')
    } finally {
      setLoading(false)
    }
  }

  async function runSelectedCombination() {
    if (selected.size === 0) {
      setError('Select at least one criterion for the combination list')
      return
    }
    setLoading(true)
    setError(null)
    try {
      const resp = await runCombinationScreen({
        criteria: Array.from(selected),
        minScore: comboMinScore,
        limit: 50,
        minPromoter,
        minFii,
        minDii,
        policyThemesOnly: policyOnly,
      })
      setComboOverride(resp)
      setActive('combination')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Combination failed')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchCriteria()
      .then((res) => {
        setCatalog(res.criteria)
        setSelected(new Set(res.combination_default as CriterionId[]))
      })
      .catch(() => undefined)
    void load(false)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const activeResponse: ScreenResponse | null = useMemo(() => {
    if (!bundle) return null
    if (active === 'combination') return comboOverride ?? bundle.combination
    return bundle.individual[active] ?? null
  }, [bundle, active, comboOverride])

  const counts = useMemo(() => {
    if (!bundle) return {} as Record<string, number>
    const out: Record<string, number> = {
      combination: (comboOverride ?? bundle.combination).results.length,
    }
    for (const [id, resp] of Object.entries(bundle.individual)) {
      out[id] = resp.results.length
    }
    return out
  }, [bundle, comboOverride])

  function toggleCriterion(id: CriterionId) {
    setSelected((prev) => {
      const next = new Set(prev)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })
  }

  const csvMode =
    active === 'combination' ? 'combination' : `individual:${active}`

  return (
    <div className="shell section">
      <div className="section-head">
        <div>
          <h2>Individual + Combination Lists</h2>
          <p>
            Run each mandate pillar as its own stock list, then see the AND combination —
            names that clear Results, FII/DII, Promoter &gt;55%, Macro/Policy, Con-call outlook,
            Governance, and Runway together.
          </p>
        </div>
        <a className="btn btn-ghost" href={exportCsvUrl(0, csvMode)}>
          Export active CSV
        </a>
      </div>

      <div className="toolbar panel">
        <div className="field">
          <label htmlFor="minPromoter">Min promoter %</label>
          <input
            id="minPromoter"
            type="number"
            min={0}
            max={100}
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
          <label htmlFor="minDii">Min DII %</label>
          <input
            id="minDii"
            type="number"
            min={0}
            max={100}
            step={0.5}
            value={minDii}
            onChange={(e) => setMinDii(Number(e.target.value))}
          />
        </div>
        <div className="field">
          <label htmlFor="comboScore">Combination min score</label>
          <input
            id="comboScore"
            type="number"
            min={0}
            max={10}
            step={0.5}
            value={comboMinScore}
            onChange={(e) => setComboMinScore(Number(e.target.value))}
          />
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
        <button className="btn btn-primary" type="button" disabled={loading} onClick={() => void load(false)}>
          {loading ? 'Screening…' : 'Run all lists'}
        </button>
        <button className="btn btn-ghost" type="button" disabled={loading} onClick={() => void load(true)}>
          Force refresh
        </button>
      </div>

      {error && <div className="error">{error}</div>}

      {bundle && (
        <p className="muted">
          Fetched {bundle.fetched}/{bundle.universe_size} · generated{' '}
          {new Date(bundle.generated_at).toLocaleString()}
        </p>
      )}

      <div className="criteria-chips panel">
        <button
          type="button"
          className={`chip ${active === 'combination' ? 'chip-active' : ''}`}
          onClick={() => setActive('combination')}
        >
          Combination
          <span className="chip-count">{counts.combination ?? '—'}</span>
        </button>
        {catalog.map((c) => (
          <button
            key={c.id}
            type="button"
            className={`chip ${active === c.id ? 'chip-active' : ''}`}
            onClick={() => setActive(c.id)}
            title={c.description}
          >
            {c.short_title}
            <span className="chip-count">{counts[c.id] ?? '—'}</span>
          </button>
        ))}
      </div>

      {active === 'combination' && catalog.length > 0 && (
        <div className="panel combo-picker">
          <div className="section-head" style={{ marginBottom: '0.75rem' }}>
            <div>
              <h3 style={{ margin: 0, fontSize: '1.05rem' }}>Build combination (AND)</h3>
              <p style={{ margin: '0.25rem 0 0' }}>
                Tick criteria to include, then rebuild. Individual tabs above stay available for
                each pillar alone.
              </p>
            </div>
            <button
              className="btn btn-primary"
              type="button"
              disabled={loading || selected.size === 0}
              onClick={() => void runSelectedCombination()}
            >
              Rebuild combination
            </button>
          </div>
          <div className="check-grid">
            {catalog.map((c) => (
              <label key={c.id} className="check-item">
                <input
                  type="checkbox"
                  checked={selected.has(c.id)}
                  onChange={() => toggleCriterion(c.id)}
                />
                <span>
                  <strong>{c.short_title}</strong>
                  <span className="muted" style={{ display: 'block', fontSize: '0.82rem' }}>
                    {c.title}
                  </span>
                </span>
              </label>
            ))}
          </div>
        </div>
      )}

      {activeResponse && (
        <section className="section" style={{ paddingTop: '1rem' }}>
          <div className="section-head">
            <div>
              <h3 style={{ margin: 0 }}>{activeResponse.active_criterion_title ?? 'List'}</h3>
              <p>
                {activeResponse.mode === 'individual'
                  ? activeResponse.criteria[0]
                  : `AND of: ${activeResponse.criteria.join(' · ')}`}
              </p>
            </div>
            <div className="panel stat" style={{ minWidth: '7rem', padding: '0.75rem 1rem' }}>
              <div className="label">Names</div>
              <div className="value">{activeResponse.results.length}</div>
            </div>
          </div>
          <ResultsTable rows={activeResponse.results} />
          <p className="muted" style={{ marginTop: '1rem' }}>
            {activeResponse.disclaimer}
          </p>
        </section>
      )}

      {!bundle && loading && (
        <div className="empty">Pulling Screener.in shareholding + quarterly results…</div>
      )}
    </div>
  )
}
