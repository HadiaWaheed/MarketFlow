import { motion } from 'framer-motion'
import {
  BarChart3,
  BriefcaseBusiness,
  LayoutDashboard,
  Menu,
  Moon,
  PenTool,
  Search,
  Settings,
  Sun,
  X,
} from 'lucide-react'
import { useState, type ReactNode } from 'react'
import { NavLink } from 'react-router-dom'
import { useTheme } from '../theme/use-theme'
import { useAuth } from '../../features/auth/use-auth'

const workspaceLinks = [
  { label: 'Overview', to: '/', icon: LayoutDashboard, upcoming: false },
  { label: 'Businesses', to: '/businesses', icon: BriefcaseBusiness, upcoming: false },
  { label: 'Campaigns', to: '/campaigns', icon: BarChart3, upcoming: false },
  { label: 'Content Studio', to: '/content', icon: PenTool, upcoming: false },
  { label: 'Analytics', to: '/analytics', icon: BarChart3, upcoming: false },
  { label: 'Settings', to: '/settings', icon: Settings, upcoming: false },
]

export function AppShell({ children }: { children: ReactNode }) {
  const { theme, toggleTheme } = useTheme()
  const { user, logout } = useAuth()
  const [menuOpen, setMenuOpen] = useState(false)
  const [navigationQuery, setNavigationQuery] = useState('')
  const filteredLinks = workspaceLinks.filter(({ label }) => label.toLowerCase().includes(navigationQuery.trim().toLowerCase()))

  return (
    <div className="app-shell">
      <aside className={menuOpen ? 'sidebar is-open' : 'sidebar'}>
        <div className="brand-row">
          <div className="brand-mark"><span>MF</span></div>
          <div>
            <strong>MarketFlow</strong>
            <small>Marketing workspace</small>
          </div>
          <button className="icon-button sidebar-close" onClick={() => setMenuOpen(false)} aria-label="Close navigation">
            <X size={18} />
          </button>
        </div>

        <div className="workspace-search">
          <Search size={16} aria-hidden="true" />
          <input
            type="search"
            placeholder="Search workspace..."
            value={navigationQuery}
            onChange={e => setNavigationQuery(e.target.value)}
            aria-label="Search workspace"
          />
        </div>

        <nav className="sidebar-nav" aria-label="Primary navigation">
          <span className="nav-section-label">Workspace</span>
          {filteredLinks.length > 0 ? (
            filteredLinks.map(({ label, to, icon: Icon, upcoming }) => (
              <NavLink
                key={to}
                to={to}
                onClick={() => setMenuOpen(false)}
                className={({ isActive }) => isActive ? 'nav-link is-active' : 'nav-link'}
              >
                <Icon size={17} />
                <span>{label}</span>
                {!upcoming && <span className="nav-active-dot" />}
              </NavLink>
            ))
          ) : (
            <div className="no-results">
              <Search size={16} />
              <span>No results found</span>
            </div>
          )}
        </nav>

        <div className="profile-area">
          <div className="profile-avatar" aria-hidden="true">{user?.full_name?.slice(0, 2).toUpperCase() || 'MF'}</div>
          <div className="profile-copy">
            <strong>{user?.full_name || 'Workspace profile'}</strong>
            <small>{user?.email || 'Authenticated account'}</small>
          </div>
          <button type="button" className="profile-signout" onClick={logout} aria-label="Sign out"><X size={14} /></button>
        </div>
      </aside>

      {menuOpen && <button className="mobile-overlay" aria-label="Close navigation" onClick={() => setMenuOpen(false)} />}

      <main className="main-area">
        <header className="topbar">
          <button className="icon-button menu-button" onClick={() => setMenuOpen(true)} aria-label="Open navigation">
            <Menu size={19} />
          </button>
          <div className="topbar-context">
            <span>MarketFlow</span>
            <strong>Workspace</strong>
          </div>
          <label className="topbar-search">
            <Search size={15} aria-hidden="true" />
            <input
              type="search"
              placeholder="Search workspace"
              value={navigationQuery}
              onChange={e => setNavigationQuery(e.target.value)}
              aria-label="Search workspace"
            />
            <kbd>⌘ K</kbd>
          </label>
          <motion.button
            whileTap={{ scale: 0.92 }}
            className="theme-toggle"
            onClick={toggleTheme}
            aria-label={`Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`}
          >
            <Sun className={theme === 'light' ? 'theme-icon is-visible' : 'theme-icon'} size={16} />
            <Moon className={theme === 'dark' ? 'theme-icon is-visible' : 'theme-icon'} size={16} />
          </motion.button>
        </header>
        <motion.div className="page-content" initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.45 }}>
          {children}
        </motion.div>
      </main>
    </div>
  )
}
