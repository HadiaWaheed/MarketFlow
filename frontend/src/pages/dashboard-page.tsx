import { lazy, useEffect, useState, Suspense } from 'react'
import { motion } from 'framer-motion'
import { Activity, BriefcaseBusiness, CheckCircle2, Database, RefreshCw, ShieldCheck } from 'lucide-react'
import { useQuery } from '@tanstack/react-query'

import { Surface } from '../components/ui/surface'
import { apiRequest } from '../lib/api'
import type { AnalyticsOverview, Business } from '../types/api'

const MarketFlowOrb = lazy(() => import('../components/layout/marketflow-orb').then(module => ({ default: module.MarketFlowOrb })))

type HealthState = 'checking' | 'connected' | 'unavailable'

export function DashboardPage() {
  const [apiHealth, setApiHealth] = useState<HealthState>('checking')
  const [databaseHealth, setDatabaseHealth] = useState<HealthState>('checking')

  const checkHealth = async () => {
    setApiHealth('checking')
    setDatabaseHealth('checking')
    try { await apiRequest<{ status: string }>('/health'); setApiHealth('connected') } catch { setApiHealth('unavailable') }
    try { await apiRequest<{ status: string }>('/health/database'); setDatabaseHealth('connected') } catch { setDatabaseHealth('unavailable') }
  }

  useEffect(() => {
    apiRequest<{ status: string }>('/health').then(() => setApiHealth('connected')).catch(() => setApiHealth('unavailable'))
    apiRequest<{ status: string }>('/health/database').then(() => setDatabaseHealth('connected')).catch(() => setDatabaseHealth('unavailable'))
  }, [])

  const statusLabel = (status: HealthState) => status === 'connected' ? 'Connected' : status === 'unavailable' ? 'Unavailable' : 'Checking'

  const businesses = useQuery({ queryKey: ['businesses'], queryFn: () => apiRequest<Business[]>('/businesses/') })
  const selectedBusiness = businesses.data?.[0]
  const overview = useQuery({
    queryKey: ['analytics', 'overview', selectedBusiness?.id],
    enabled: Boolean(selectedBusiness?.id),
    queryFn: () => apiRequest<AnalyticsOverview>(`/businesses/${selectedBusiness!.id}/analytics/overview`),
  })

  return (
    <div className="dashboard-grid">
      <header className="dashboard-heading">
        <div>
          <motion.span initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="dashboard-kicker">Welcome to MarketFlow</motion.span>
          <motion.h1 initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}>Your marketing workspace</motion.h1>
          <motion.p initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.08 }}>Plan, organize and understand your marketing work from one connected workspace.</motion.p>
        </div>
        <button className="icon-button health-refresh" onClick={() => void checkHealth()} aria-label="Refresh API status"><RefreshCw size={17} /></button>
      </header>

      <section className="dashboard-hero">
        <div className="hero-copy">
          <span className="hero-eyebrow"><span /> MarketFlow platform</span>
          <h2>Turn strategy into<br /><strong>clear action.</strong></h2>
          <p>Businesses, campaigns, content and stored-data analytics will appear here as the workspace modules become available.</p>
          <div className="hero-actions">
            <button className="ui-button ui-button-primary" type="button" onClick={() => document.querySelector('.workspace-grid')?.scrollIntoView({ behavior: 'smooth' })}>View workspace</button>
            <span className="hero-phase"><CheckCircle2 size={15} /> Core foundation ready</span>
          </div>
        </div>
        <div className="workspace-orb-wrap">
          <div className="orb-glow" />
          <Suspense fallback={<div className="orb-fallback" />}><MarketFlowOrb /></Suspense>
        </div>
      </section>

      <section className="status-strip" aria-label="Platform status">
        <Surface className="status-mini-card"><div className="status-mini-icon teal"><Activity size={18} /></div><div className="status-mini-copy"><strong>Backend status</strong><small>FastAPI service</small></div><span className={`status-mini-badge ${apiHealth}`}><i />{statusLabel(apiHealth)}</span></Surface>
        <Surface className="status-mini-card"><div className="status-mini-icon navy"><Database size={18} /></div><div className="status-mini-copy"><strong>Database</strong><small>Supabase through API</small></div><span className={`status-mini-badge ${databaseHealth}`}><i />{statusLabel(databaseHealth)}</span></Surface>
        <Surface className="status-mini-card"><div className="status-mini-icon teal"><ShieldCheck size={18} /></div><div className="status-mini-copy"><strong>Security</strong><small>Ownership enforced</small></div><span className="status-mini-badge connected"><i />Ready</span></Surface>
        <Surface className="status-mini-card"><div className="status-mini-icon gold"><BriefcaseBusiness size={18} /></div><div className="status-mini-copy"><strong>Real records</strong><small>{overview.data ? `${overview.data.total_campaigns} campaigns · ${overview.data.total_content_items} content` : 'Select a business in Analytics'}</small></div><span className="status-mini-badge connected"><i />{overview.data ? 'Available' : 'Ready'}</span></Surface>
      </section>

      <section className="workspace-grid">
        <Surface className="workspace-empty-card business-card">
          <div className="empty-card-heading"><div><span>Business workspace</span><h2>{businesses.data?.length ? `${businesses.data.length} ${businesses.data.length === 1 ? 'business' : 'businesses'} connected` : 'No businesses yet'}</h2></div><button className="ui-button ui-button-primary compact-button" type="button" onClick={() => window.location.assign('/businesses')}>{businesses.data?.length ? 'View businesses' : 'Create business'}</button></div>
          <div className="business-empty-visual" aria-hidden="true"><div className="building building-back" /><div className="building building-main" /><div className="building building-front" /><div className="building-ground" /></div>
          <p>{businesses.data?.length ? `Primary workspace: ${businesses.data[0].business_name}.` : 'Create a business profile to begin using the workspace.'}</p>
        </Surface>
        <Surface className="workspace-empty-card activity-card">
          <div className="empty-card-heading"><div><span>Recent activity</span><h2>No activity yet</h2></div><button className="text-link" type="button" disabled>View all</button></div>
          <div className="activity-empty"><div className="activity-empty-icon"><Activity size={21} /></div><strong>No recent activity</strong><p>Workspace activity will appear here after real actions are connected.</p></div>
        </Surface>
      </section>
    </div>
  )
}
