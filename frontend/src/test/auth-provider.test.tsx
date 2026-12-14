import { act, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import type { ReactNode } from 'react'
import { AuthProvider } from '../features/auth/auth-provider'
import { useAuth } from '../features/auth/use-auth'
import { setAccessToken } from '../lib/api'

vi.mock('../lib/api', () => ({
  apiRequest: vi.fn(),
  getAccessToken: vi.fn(() => window.sessionStorage.getItem('marketflow.access-token')),
  setAccessToken: vi.fn((token: string | null) => {
    if (token) window.sessionStorage.setItem('marketflow.access-token', token)
    else window.sessionStorage.removeItem('marketflow.access-token')
  }),
}))

import { apiRequest } from '../lib/api'

function Harness({ children }: { children?: ReactNode }) {
  const auth = useAuth()
  return (
    <div>
      <span>{auth.isLoading ? 'loading' : auth.user ? auth.user.full_name : 'signed-out'}</span>
      <button onClick={auth.logout}>logout</button>
      {children}
    </div>
  )
}

describe('AuthProvider session handling', () => {
  beforeEach(() => {
    window.sessionStorage.clear()
    vi.mocked(apiRequest).mockReset()
  })

  it('starts signed out without a session token', async () => {
    render(<AuthProvider><Harness /></AuthProvider>)
    await waitFor(() => expect(screen.getByText('signed-out')).toBeInTheDocument())
  })

  it('clears the session on logout', async () => {
    setAccessToken('test-session-token')
    vi.mocked(apiRequest).mockResolvedValue({ id: '1', full_name: 'Test User', email: 'test@example.com', is_active: true, is_verified: false, created_at: '' })

    render(<AuthProvider><Harness /></AuthProvider>)
    await waitFor(() => expect(screen.getByText('Test User')).toBeInTheDocument())

    await userEvent.click(screen.getByRole('button', { name: 'logout' }))
    expect(screen.getByText('signed-out')).toBeInTheDocument()
    expect(window.sessionStorage.getItem('marketflow.access-token')).toBeNull()
  })

  it('handles a session unauthorized event by clearing the user', async () => {
    setAccessToken('test-session-token')
    vi.mocked(apiRequest).mockResolvedValue({ id: '1', full_name: 'Test User', email: 'test@example.com', is_active: true, is_verified: false, created_at: '' })

    render(<AuthProvider><Harness /></AuthProvider>)
    await waitFor(() => expect(screen.getByText('Test User')).toBeInTheDocument())

    act(() => window.dispatchEvent(new CustomEvent('marketflow:unauthorized')))
    expect(screen.getByText('signed-out')).toBeInTheDocument()
  })
})
