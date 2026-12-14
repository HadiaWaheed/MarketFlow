export type User = {
  id: string
  full_name: string
  email: string
  is_active: boolean
  is_verified: boolean
  created_at: string
}

export type Business = {
  id: string
  user_id: string
  business_name: string
  industry: string
  description: string
  website_url: string | null
  target_audience: string
  location: string | null
  products_or_services: string
  social_links: Record<string, unknown> | null
  created_at: string
  updated_at: string
}

export type Campaign = {
  id: string
  business_id: string
  name: string
  description: string
  campaign_type: string
  objective: string
  target_audience: string
  budget: number | null
  start_date: string | null
  end_date: string | null
  status: 'draft' | 'active' | 'paused' | 'completed'
  created_at: string
  updated_at: string
}

export type ContentItem = {
  id: string
  business_id: string
  campaign_id: string | null
  title: string
  body: string
  content_type: 'post' | 'reel' | 'story' | 'video' | 'article'
  platform: 'Instagram' | 'Facebook' | 'LinkedIn' | 'TikTok' | 'other'
  status: 'draft' | 'scheduled' | 'published'
  scheduled_at: string | null
  created_at: string
  updated_at: string
}

export type AnalyticsOverview = {
  total_campaigns: number
  active_campaigns: number
  completed_campaigns: number
  total_content_items: number
  draft_content: number
  scheduled_content: number
  published_content: number
}

export type CampaignAnalytics = {
  total_campaigns: number
  counts_by_status: Record<string, number>
}

export type ContentAnalytics = {
  total_content_items: number
  counts_by_platform: Record<string, number>
  counts_by_type: Record<string, number>
}
