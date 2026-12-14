import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { BarChart3 } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { apiRequest } from '../lib/api'
import type { AnalyticsOverview, Business, CampaignAnalytics, ContentAnalytics } from '../types/api'

export function AnalyticsPage(){
 const [businessId,setBusinessId]=useState('')
 const businesses=useQuery({queryKey:['businesses'],queryFn:()=>apiRequest<Business[]>('/businesses/')})
 const overview=useQuery({queryKey:['analytics','overview',businessId],enabled:Boolean(businessId),queryFn:()=>apiRequest<AnalyticsOverview>(`/businesses/${businessId}/analytics/overview`)})
 const campaigns=useQuery({queryKey:['analytics','campaigns',businessId],enabled:Boolean(businessId),queryFn:()=>apiRequest<CampaignAnalytics>(`/businesses/${businessId}/analytics/campaigns`)})
 const content=useQuery({queryKey:['analytics','content',businessId],enabled:Boolean(businessId),queryFn:()=>apiRequest<ContentAnalytics>(`/businesses/${businessId}/analytics/content`)})

 const campaignData=Object.entries(campaigns.data?.counts_by_status??{}).map(([name,value])=>({name,value}))
 const platformData=Object.entries(content.data?.counts_by_platform??{}).map(([name,value])=>({name,value}))

 return <div className="module-page"><header className="module-heading"><div><span>Reporting</span><h1>Analytics</h1><p>Stored-data summaries from the selected business.</p></div></header>
 <label className="business-selector"><span>Business</span><select value={businessId} onChange={e=>setBusinessId(e.target.value)}><option value="">Select a business</option>{businesses.data?.map(b=><option value={b.id} key={b.id}>{b.business_name}</option>)}</select></label>
 {!businessId&&<div className="empty-module"><div className="empty-module-icon"><BarChart3 size={22}/></div><h2>Select a business</h2><p>Analytics are calculated only for the selected owned business.</p></div>}
 {businessId&&(overview.isLoading||campaigns.isLoading||content.isLoading)&&<div className="page-state"><span/>Loading analytics...</div>}
 {businessId&&overview.data&&<>
  <div className="analytics-grid"><div className="analytics-stat"><span>Total campaigns</span><strong>{overview.data.total_campaigns}</strong></div><div className="analytics-stat"><span>Active campaigns</span><strong>{overview.data.active_campaigns}</strong></div><div className="analytics-stat"><span>Completed campaigns</span><strong>{overview.data.completed_campaigns}</strong></div><div className="analytics-stat"><span>Total content</span><strong>{overview.data.total_content_items}</strong></div></div>
  <div className="analytics-charts"><section className="chart-card"><div className="chart-heading"><div><span>Campaigns</span><h2>Counts by status</h2></div></div>{campaignData.length?<div className="chart-area"><ResponsiveContainer width="100%" height="100%"><BarChart data={campaignData}><CartesianGrid stroke="var(--border)" strokeDasharray="3 3"/><XAxis dataKey="name"/><YAxis allowDecimals={false}/><Tooltip/><Bar dataKey="value" fill="var(--brand-secondary)" radius={[6,6,0,0]}/></BarChart></ResponsiveContainer></div>:<div className="chart-empty">No campaign records yet.</div>}</section>
  <section className="chart-card"><div className="chart-heading"><div><span>Content</span><h2>Counts by platform</h2></div></div>{platformData.length?<div className="chart-area"><ResponsiveContainer width="100%" height="100%"><BarChart data={platformData}><CartesianGrid stroke="var(--border)" strokeDasharray="3 3"/><XAxis dataKey="name"/><YAxis allowDecimals={false}/><Tooltip/><Bar dataKey="value" fill="var(--brand-accent)" radius={[6,6,0,0]}/></BarChart></ResponsiveContainer></div>:<div className="chart-empty">No content records yet.</div>}</section></div>
 </>}
 </div>
}
