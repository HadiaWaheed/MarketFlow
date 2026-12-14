import { useEffect, useState, type ReactNode } from 'react'
import type { User } from '../../types/api'
import { apiRequest, getAccessToken, setAccessToken } from '../../lib/api'
import { AuthContext } from './auth-context'

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  const refreshUser = async () => {
    if (!getAccessToken()) {
      setUser(null)
      return
    }
    const current = await apiRequest<User>('/auth/me')
    setUser(current)
  }

  useEffect(() => {
    let active = true
    const handleUnauthorized = () => {
      if (active) setUser(null)
    }

    window.addEventListener('marketflow:unauthorized', handleUnauthorized)

    const initialize = async () => {
      if (!getAccessToken()) {
        await Promise.resolve()
        if (active) {
          setUser(null)
          setIsLoading(false)
        }
        return
      }

      try {
        const current = await apiRequest<User>('/auth/me')
        if (active) setUser(current)
      } catch {
        if (active) setUser(null)
      } finally {
        if (active) setIsLoading(false)
      }
    }

    void initialize()

    return () => {
      active = false
      window.removeEventListener('marketflow:unauthorized', handleUnauthorized)
    }
  }, [])

  const login = async (email: string, password: string) => {
    const token = await apiRequest<{ access_token: string }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    })
    setAccessToken(token.access_token)
    await refreshUser()
  }

  const register = async (fullName: string, email: string, password: string) => {
    await apiRequest<User>('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ full_name: fullName, email, password }),
    })
  }

  const logout = () => {
    setAccessToken(null)
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, isLoading, login, register, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  )
}
