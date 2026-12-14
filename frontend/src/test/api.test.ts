import { afterEach, describe, expect, it, vi } from 'vitest'
import { apiRequest, getAccessToken, setAccessToken } from '../lib/api'

describe('API authentication error handling', () => {
  afterEach(() => {
    vi.restoreAllMocks()
    setAccessToken(null)
  })

  it('clears the session and dispatches unauthorized on 401', async () => {
    setAccessToken('test-session-token')
    const unauthorized = vi.fn()
    window.addEventListener('marketflow:unauthorized', unauthorized)

    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(
      JSON.stringify({ detail: 'Authentication required' }),
      { status: 401, headers: { 'Content-Type': 'application/json' } },
    )))

    await expect(apiRequest('/protected')).rejects.toMatchObject({ status: 401 })
    expect(getAccessToken()).toBeNull()
    expect(unauthorized).toHaveBeenCalledOnce()

    window.removeEventListener('marketflow:unauthorized', unauthorized)
  })

  it('maps malformed or unavailable transport responses safely', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new Error('network failure')))

    await expect(apiRequest('/health')).rejects.toMatchObject({
      status: 503,
      message: 'The API is unavailable.',
    })
  })

  it('returns decoded API payloads', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response(
      JSON.stringify({ status: 'healthy' }),
      { status: 200, headers: { 'Content-Type': 'application/json' } },
    )))

    await expect(apiRequest<{ status: string }>('/health')).resolves.toEqual({ status: 'healthy' })
  })
})
