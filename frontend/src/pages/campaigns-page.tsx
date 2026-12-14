import { useState } from 'react'
import type { FormEvent } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { Megaphone, Plus, Trash2 } from 'lucide-react'
import { apiRequest, ApiError } from '../lib/api'
import type { Business, Campaign } from '../types/api'

const empty = { name:'', description:'', campaign_type:'', objective:'', target_audience:'', budget:'', start_date:'', end_date:'', status:'draft' }

export function CampaignsPage() {
  const qc = useQueryClient()
  const [businessId, setBusinessId] = useState('')
  const [open, setOpen] = useState(false)
  const [editing, setEditing] = useState<Campaign|null>(null)
  const [form, setForm] = useState(empty)
  const [error, setError] = useState('')
  const businesses = useQuery({ queryKey:['businesses'], queryFn:()=>apiRequest<Business[]>('/businesses/') })
  const campaigns = useQuery({ queryKey:['campaigns',businessId], enabled:Boolean(businessId), queryFn:()=>apiRequest<Campaign[]>(`/businesses/${businessId}/campaigns/`) })

  const save = useMutation({ mutationFn:()=>{
    const payload:any = { ...form, budget: form.budget ? Number(form.budget) : null, start_date: form.start_date || null, end_date: form.end_date || null }
    return editing ? apiRequest<Campaign>(`/campaigns/${editing.id}`,{method:'PATCH',body:JSON.stringify(payload)}) : apiRequest<Campaign>(`/businesses/${businessId}/campaigns/`,{method:'POST',body:JSON.stringify(payload)})
  },onSuccess:()=>{void qc.invalidateQueries({queryKey:['campaigns',businessId]});setOpen(false);setEditing(null);setForm(empty);setError('')},onError:c=>setError(c instanceof ApiError?String(c.detail):'Unable to save campaign.') })
  const remove = useMutation({mutationFn:(id:string)=>apiRequest<void>(`/campaigns/${id}`,{method:'DELETE'}),onSuccess:()=>void qc.invalidateQueries({queryKey:['campaigns',businessId]}),onError:c=>setError(c instanceof ApiError?String(c.detail):'Unable to delete campaign.')})

  const edit=(campaign:Campaign)=>{setEditing(campaign);setForm({name:campaign.name,description:campaign.description,campaign_type:campaign.campaign_type,objective:campaign.objective,target_audience:campaign.target_audience,budget:campaign.budget?.toString()??'',start_date:campaign.start_date??'',end_date:campaign.end_date??'',status:campaign.status});setOpen(true)}

  return <div className="module-page">
    <header className="module-heading"><div><span>Marketing</span><h1>Campaigns</h1><p>Organize campaigns for one of your businesses.</p></div><button className="ui-button ui-button-primary" type="button" disabled={!businessId} onClick={()=>{setEditing(null);setForm(empty);setError('');setOpen(true)}}><Plus size={16}/>Create campaign</button></header>
    <label className="business-selector"><span>Business</span><select value={businessId} onChange={e=>setBusinessId(e.target.value)}><option value="">Select a business</option>{businesses.data?.map(b=><option value={b.id} key={b.id}>{b.business_name}</option>)}</select></label>
    {!businessId&&<div className="empty-module"><div className="empty-module-icon"><Megaphone size={22}/></div><h2>Select a business</h2><p>Campaigns are managed within a specific business workspace.</p></div>}
    {businessId&&campaigns.isLoading&&<div className="page-state"><span/>Loading campaigns...</div>}
    {businessId&&campaigns.isError&&<div className="page-state error-state">Unable to load campaigns.</div>}
    {businessId&&campaigns.data&&campaigns.data.length===0&&<div className="empty-module"><div className="empty-module-icon"><Megaphone size={22}/></div><h2>No campaigns yet</h2><p>Create the first campaign for this business.</p></div>}
    {campaigns.data&&campaigns.data.length>0&&<div className="resource-grid">{campaigns.data.map(c=><article className="resource-card" key={c.id}><div className="resource-card-top"><div className="resource-icon"><Megaphone size={18}/></div><div><span>{c.campaign_type}</span><h2>{c.name}</h2></div><b className={`resource-status ${c.status}`}>{c.status}</b></div><p>{c.description}</p><dl><div><dt>Objective</dt><dd>{c.objective}</dd></div><div><dt>Budget</dt><dd>{c.budget==null?'Not set':`${c.budget}`}</dd></div></dl><div className="resource-actions"><button type="button" className="ui-button ui-button-secondary" onClick={()=>edit(c)}>Edit</button><button type="button" className="icon-button danger-button" aria-label={`Delete ${c.name}`} onClick={()=>remove.mutate(c.id)}><Trash2 size={15}/></button></div></article>)}</div>}

    {open&&<div className="modal-backdrop" onMouseDown={e=>{if(e.target===e.currentTarget)setOpen(false)}}><section className="modal-card" role="dialog" aria-modal="true"><div className="modal-heading"><div><span>Campaign</span><h2>{editing?'Edit campaign':'Create campaign'}</h2></div><button type="button" className="icon-button" onClick={()=>setOpen(false)} aria-label="Close">×</button></div>{error&&<div className="form-error">{error}</div>}<form className="modal-form" onSubmit={(event:FormEvent)=>{event.preventDefault();save.mutate()}}>
      {['name','campaign_type','objective','target_audience'].map(field=><label className="form-field" key={field}><span>{field.replace('_',' ')}</span><input value={(form as any)[field]} onChange={e=>setForm(v=>({...v,[field]:e.target.value}))} required /></label>)}
      <label className="form-field wide"><span>Description</span><textarea rows={3} value={form.description} onChange={e=>setForm(v=>({...v,description:e.target.value}))} required /></label>
      <label className="form-field"><span>Budget</span><input type="number" min="0" step="0.01" value={form.budget} onChange={e=>setForm(v=>({...v,budget:e.target.value}))}/></label>
      <label className="form-field"><span>Status</span><select value={form.status} onChange={e=>setForm(v=>({...v,status:e.target.value}))}><option value="draft">Draft</option><option value="active">Active</option><option value="paused">Paused</option><option value="completed">Completed</option></select></label>
      <label className="form-field"><span>Start date</span><input type="date" value={form.start_date} onChange={e=>setForm(v=>({...v,start_date:e.target.value}))}/></label>
      <label className="form-field"><span>End date</span><input type="date" value={form.end_date} onChange={e=>setForm(v=>({...v,end_date:e.target.value}))}/></label>
      <div className="modal-actions"><button type="button" className="ui-button ui-button-secondary" onClick={()=>setOpen(false)}>Cancel</button><button type="submit" className="ui-button ui-button-primary" disabled={save.isPending}>{save.isPending?'Saving...':'Save campaign'}</button></div>
    </form></section></div>}
  </div>
}
