import { Link } from 'react-router-dom'

export function HomePage() {
  return (
    <>
      <section className="hero hero-home">
        <p className="eyebrow">Institutional research order</p>
        <h1>NiveshLens</h1>
        <p className="hero-lead">
          Find Indian stocks that are fundamentally strong for the next 1–3 years —
          starting from the economy and government priorities, not from random tickers.
        </p>
        <div className="cta-row">
          <Link className="btn btn-primary" to="/positive-stack">
            Macro → Technical stack
          </Link>
          <Link className="btn btn-ghost" to="/sectors">
            View booming sectors
          </Link>
          <Link className="btn btn-ghost" to="/screener">
            Open screener
          </Link>
        </div>
      </section>

      <section className="workflow-strip" aria-label="Research workflow">
        {[
          'Indian Economy',
          'Government Priorities',
          'Growth Sectors',
          'Industry Leaders',
          'Fundamentals',
          'Financial Quality',
          'Valuation',
          'Technical Entry',
        ].map((step, i) => (
          <div key={step} className="workflow-step">
            <span>0{i + 1}</span>
            <strong>{step}</strong>
          </div>
        ))}
      </section>

      <section className="panel warn-panel">
        <h2>Most investors reverse this process</h2>
        <p>
          They buy good companies in weak sectors. Over a 1–3 year horizon, sector
          tailwinds usually dominate stock-picking skill. Start with macro and policy,
          then narrow to industries, then stress-test company quality, then pay a fair
          price, then time entry.
        </p>
      </section>

      <div className="mandate-grid">
        <Link to="/screener?strategy=buy_hold" className="mandate-card">
          <div className="index">01</div>
          <h2>Buy &amp; Hold</h2>
          <div className="horizon">1–2 years</div>
          <p>Fundamentally strong compounders in policy-supported industries.</p>
        </Link>
        <Link to="/screener?strategy=multibagger" className="mandate-card">
          <div className="index">02</div>
          <h2>Multibagger</h2>
          <div className="horizon">1–2 years asymmetric</div>
          <p>Small/mid growth + ROCE + capacity/order-book runway. Higher miss-rate.</p>
        </Link>
        <Link to="/screener?strategy=swing" className="mandate-card">
          <div className="index">03</div>
          <h2>Swing Trade</h2>
          <div className="horizon">&lt; 12 months</div>
          <p>Quarterly momentum plus constructive technicals and liquidity.</p>
        </Link>
      </div>

      <section className="panel">
        <h2>What this desk includes</h2>
        <div className="feature-grid">
          <div>
            <h3>Research-backed sectors</h3>
            <p>
              Tier-1/2/3 map validated against Budget 2026-27, defence &amp; electronics
              outlays, data-centre tax holiday, and FY27 corporate capex themes.
            </p>
          </div>
          <div>
            <h3>100-point scorecard</h3>
            <p>
              Sector, government support, growth, ROE/ROCE, cash flow, debt, management
              proxy, valuation and technicals — weighted like an institutional checklist.
            </p>
          </div>
          <div>
            <h3>3-stage pipeline</h3>
            <p>
              Universe → ~100 → ~20 → ~5 high-conviction names, mirroring how pros narrow
              a large NSE universe into a focused book.
            </p>
          </div>
        </div>
      </section>
    </>
  )
}
