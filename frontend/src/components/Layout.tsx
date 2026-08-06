import { NavLink, Outlet } from 'react-router-dom'

const LINKS = [
  { to: '/', label: 'Home', end: true },
  { to: '/positive-stack', label: 'Macro→Technical' },
  { to: '/framework', label: 'Framework' },
  { to: '/sectors', label: 'Sectors 1–3Y' },
  { to: '/screener', label: 'Screener' },
  { to: '/pipeline', label: '3-Stage Pipeline' },
  { to: '/scorecard', label: '100-Pt Scorecard' },
  { to: '/checklists', label: 'Checklists' },
]

export function Layout() {
  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <NavLink to="/" className="brand-mark">
            Nivesh<span>Lens</span>
          </NavLink>
          <div className="brand-sub">Institutional Indian stock selection · NSE</div>
        </div>
        <div className="market-chip">Macro → Sector → Fundamentals → Entry</div>
      </header>

      <nav className="main-nav" aria-label="Primary">
        {LINKS.map((link) => (
          <NavLink
            key={link.to}
            to={link.to}
            end={link.end}
            className={({ isActive }) => (isActive ? 'nav-link active' : 'nav-link')}
          >
            {link.label}
          </NavLink>
        ))}
      </nav>

      <Outlet />

      <footer className="site-footer">
        <p>
          Educational research desk only — not SEBI-registered advice. Verify NSE/BSE
          filings, annual reports and your risk policy before acting. Sector theses
          reference Union Budget 2026-27 / PIB and industry capex reports.
        </p>
      </footer>
    </div>
  )
}
