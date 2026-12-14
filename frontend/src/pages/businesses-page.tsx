import { useState } from 'react'
import type { FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { BriefcaseBusiness, Plus, Trash2 } from 'lucide-react'
import { apiRequest, ApiError } from '../lib/api'
import type { Business } from '../types/api'

const emptyBusiness = { business_name: '', industry: '', description: '', website_url: '', target_audience: '', location: '', products_or_services: '', social_links: '' }

export function BusinessesPage() {
  const queryClient = useQueryClient()
  const [formOpen, setFormOpen] = useState(false)
  const [editing, setEditing] = useState<Business | null>(null)
  const [form, setForm] = useState(emptyBusiness)
  const [error, setError] = useState('')

  const businesses = useQuery({ queryKey: ['businesses'], queryFn: () => apiRequest<Business[]>('/businesses/') })

  const save = useMutation({
    mutationFn: async () => {
      let social_links: Record<string, unknown> | null = null
      if (form.social_links.trim()) {
        try { social_links = JSON.parse(form.social_links) } catch { throw new Error('Social links must be valid JSON.') }
      }
      const payload = { ...form, website_url: form.website_url || null, location: form.location || null, social_links }
      if (editing) return apiRequest<Business>(`/businesses/${editing.id}`, { method: 'PATCH', body: JSON.stringify(payload) })
      return apiRequest<Business>('/businesses/', { method: 'POST', body: JSON.stringify(payload) })
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ['businesses'] })
      setFormOpen(false); setEditing(null); setForm(emptyBusiness); setError('')
    },
    onError: caught => setError(caught instanceof ApiError ? String(caught.detail) : caught instanceof Error ? caught.message : 'Unable to save business.')
  })

  const remove = useMutation({
    mutationFn: (id: string) => apiRequest<void>(`/businesses/${id}`, { method: 'DELETE' }),
    onSuccess: () => void queryClient.invalidateQueries({ queryKey: ['businesses'] }),
    onError: caught => setError(caught instanceof ApiError ? String(caught.detail) : 'Unable to delete business.')
  })

  const openEdit = (business: Business) => {
    setEditing(business)
    setForm({
      business_name: business.business_name,
      industry: business.industry,
      description: business.description,
      website_url: business.website_url ?? '',
      target_audience: business.target_audience,
      location: business.location ?? '',
      products_or_services: business.products_or_services,
      social_links: business.social_links ? JSON.stringify(business.social_links) : '',
    })
    setFormOpen(true)
  }

  const submit = (event: FormEvent) => { event.preventDefault(); save.mutate() }

  return (
    <div className="module-page">
      <header className="module-heading"><div><span>Workspace</span><h1>Businesses</h1><p>Manage the real business profiles connected to your account.</p></div><button className="ui-button ui-button-primary" type="button" onClick={() => { setEditing(null); setForm(emptyBusiness); setError(''); setFormOpen(true) }}><Plus size={16} />Create business</button></header>

      {businesses.isLoading && <div className="page-state"><span />Loading businesses...</div>}
      {businesses.isError && <div className="page-state error-state">{businesses.error instanceof ApiError ? String(businesses.error.detail) : 'Unable to load businesses.'}</div>}
      {businesses.data && businesses.data.length === 0 && <div className="empty-module"><div className="empty-module-icon"><BriefcaseBusiness size={22} /></div><h2>No businesses yet</h2><p>Create the first business profile for this workspace.</p><button className="ui-button ui-button-primary" type="button" onClick={() => setFormOpen(true)}><Plus size={16} />Create business</button></div>}

      {businesses.data && businesses.data.length > 0 && <div className="resource-grid">{businesses.data.map(business => (
        <article className="resource-card" key={business.id}>
          <div className="resource-card-top"><div className="resource-icon"><BriefcaseBusiness size={18} /></div><div><span>{business.industry}</span><h2>{business.business_name}</h2></div></div>
          <p>{business.description}</p>
          <dl><div><dt>Audience</dt><dd>{business.target_audience}</dd></div><div><dt>Location</dt><dd>{business.location || 'Not specified'}</dd></div></dl>
          <div className="resource-actions"><button type="button" className="ui-button ui-button-secondary" onClick={() => openEdit(business)}>Edit</button><button type="button" className="icon-button danger-button" aria-label={`Delete ${business.business_name}`} onClick={() => remove.mutate(business.id)}><Trash2 size={15} /></button></div>
        </article>
      ))}</div>}

      {formOpen && <div className="modal-backdrop" role="presentation" onMouseDown={e => { if (e.target === e.currentTarget) setFormOpen(false) }}><section className="modal-card" role="dialog" aria-modal="true" aria-labelledby="business-form-title"><div className="modal-heading"><div><span>Business profile</span><h2 id="business-form-title">{editing ? 'Edit business' : 'Create business'}</h2></div><button type="button" className="icon-button" onClick={() => setFormOpen(false)} aria-label="Close">×</button></div>{error && <div className="form-error" role="alert">{error}</div>}<form className="modal-form" onSubmit={submit}>{[
        ['business_name','Business name'],['industry','Industry'],['description','Description'],['website_url','Website URL'],['target_audience','Target audience'],['location','Location'],['products_or_services','Products or services'],['social_links','Social links JSON']
      ].map(([field,label]) => field === 'description' || field === 'target_audience' || field === 'products_or_services' || field === 'social_links' ? <label className="form-field wide" key={field}><span>{label}</span>{field === 'social_links' ? <textarea rows={3} value={(form as any)[field]} onChange={e => setForm(v => ({ ...v, [field]: e.target.value }))} placeholder='{"linkedin":"https://..."}' /> : <textarea rows={2} value={(form as any)[field]} onChange={e => setForm(v => ({ ...v, [field]: e.target.value }))} required />}</label> : <label className="form-field" key={field}><span>{label}</span><input type={field === 'website_url' ? 'url' : 'text'} value={(form as any)[field]} onChange={e => setForm(v => ({ ...v, [field]: e.target.value }))} required={field === 'business_name' || field === 'industry'} /></label>) }<div className="modal-actions"><button type="button" className="ui-button ui-button-secondary" onClick={() => setFormOpen(false)}>Cancel</button><button type="submit" className="ui-button ui-button-primary" disabled={save.isPending}>{save.isPending ? 'Saving...' : 'Save business'}</button></div></form></section></div>}
    </div>
  )
}
