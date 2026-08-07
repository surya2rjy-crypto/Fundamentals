import { NavLink, Outlet } from 'react-router-dom'

const links = [
  { to: '/', label: 'Home' },
  { to: '/lists', label: 'Lists' },
  { to: '/watchlist', label: 'Gate-passers' },
  { to: '/stress-test', label: 'Live Screen' },
  { to: '/themes', label: 'Themes' },
  { to: '/gates', label: '50+ Params' },
]

export default function Layout() {
  return (
    <>
      <header className="topnav">
        <div className="shell topnav-inner">
          <NavLink to="/" className="brand">
            <span className="brand-mark">Q10</span>
            <span className="brand-sub">Multibagger Desk</span>
          </NavLink>
          <nav className="nav-links">
            {links.map((link) => (
              <NavLink
                key={link.to}
                to={link.to}
                end={link.to === '/'}
                className={({ isActive }) => (isActive ? 'active' : undefined)}
              >
                {link.label}
              </NavLink>
            ))}
          </nav>
        </div>
      </header>
      <main>
        <Outlet />
      </main>
      <footer className="shell footer">
        Q10 Desk · Educational research aid only · Verify NSE/BSE filings before acting
      </footer>
    </>
  )
}
