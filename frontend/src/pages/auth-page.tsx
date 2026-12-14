import { useState } from 'react'
import type { FormEvent } from 'react'
import { Navigate, useLocation, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Eye, EyeOff, LockKeyhole, UserRound } from 'lucide-react'
import { useAuth } from '../features/auth/use-auth'
import { ApiError } from '../lib/api'

function validationMessage(detail: unknown) {
  if (!Array.isArray(detail)) return typeof detail === 'string' ? detail : 'Please check the entered information.'

  const messages = detail
    .map((item) => {
      if (!item || typeof item !== 'object') return null
      const record = item as { loc?: unknown[]; msg?: unknown }
      const location = Array.isArray(record.loc) ? record.loc.at(-1) : null
      const field = location === 'password' ? 'Password' : location === 'email' ? 'Email' : location === 'full_name' ? 'Full name' : null
      const message = typeof record.msg === 'string' ? record.msg : null
      return field && message ? `${field}: ${message}` : message
    })
    .filter((message): message is string => Boolean(message))

  return messages.length ? messages.join(' ') : 'Please check the entered information.'
}

function passwordValidationMessage(password: string) {
  if (password.length < 8) return 'Password must be at least 8 characters.'
  if (password.length > 128) return 'Password must be 128 characters or fewer.'
  if (!/[a-z]/.test(password) || !/[A-Z]/.test(password) || !/\d/.test(password)) {
    return 'Password must contain uppercase, lowercase, and numeric characters.'
  }
  return null
}

export function AuthPage({ mode }: { mode: 'login' | 'register' }) {
  const { user, login, register } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  if (user) return <Navigate to="/" replace />

  const submit = async (event: FormEvent) => {
    event.preventDefault()
    setError('')

    if (mode === 'register') {
      const passwordError = passwordValidationMessage(password)
      if (passwordError) {
        setError(passwordError)
        return
      }
    }

    setLoading(true)
    try {
      if (mode === 'login') {
        await login(email.trim(), password)
        const destination = (location.state as { from?: string } | null)?.from ?? '/'
        navigate(destination, { replace: true })
      } else {
        await register(fullName.trim(), email.trim(), password)
        navigate('/login', { replace: true })
      }
    } catch (caught) {
      if (caught instanceof ApiError) {
        if (caught.status === 422) setError(validationMessage(caught.detail))
        else setError(typeof caught.detail === 'string' ? caught.detail : 'Authentication failed.')
      } else setError('Authentication failed.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="auth-page">
      <motion.section className="auth-card" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
        <div className="auth-brand"><div className="brand-mark"><span>MF</span></div><strong>MarketFlow</strong></div>
        <span className="auth-kicker">{mode === 'login' ? 'Welcome back' : 'Create workspace account'}</span>
        <h1>{mode === 'login' ? 'Sign in to your workspace' : 'Register for MarketFlow'}</h1>
        <p>{mode === 'login' ? 'Use your MarketFlow account to continue.' : 'Create an account to begin building your workspace.'}</p>

        {error && <div className="form-error" role="alert">{error}</div>}

        <form onSubmit={submit}>
          {mode === 'register' && (
            <label>
              <span>Full name</span>
              <div className="input-shell"><UserRound size={16} /><input value={fullName} onChange={e => setFullName(e.target.value)} minLength={2} maxLength={150} required placeholder="Full name" /></div>
            </label>
          )}
          <label>
            <span>Email address</span>
            <div className="input-shell"><UserRound size={16} /><input type="email" value={email} onChange={e => setEmail(e.target.value)} maxLength={320} required placeholder="name@company.com" /></div>
          </label>
          <label>
            <span>Password</span>
            <div className="input-shell"><LockKeyhole size={16} /><input type={showPassword ? 'text' : 'password'} value={password} onChange={e => setPassword(e.target.value)} minLength={mode === 'register' ? 8 : 1} maxLength={128} required placeholder="Password" /><button type="button" onClick={() => setShowPassword(v => !v)} aria-label={showPassword ? 'Hide password' : 'Show password'}>{showPassword ? <EyeOff size={16} /> : <Eye size={16} />}</button></div>
            {mode === 'register' && <small className="field-hint">Use 8–128 characters with uppercase, lowercase, and a number. Special characters are allowed.</small>}
          </label>
          <button className="ui-button ui-button-primary auth-submit" type="submit" disabled={loading}>{loading ? 'Please wait...' : mode === 'login' ? 'Sign in' : 'Create account'}</button>
        </form>

        <button className="auth-switch" type="button" onClick={() => navigate(mode === 'login' ? '/register' : '/login')}>
          {mode === 'login' ? 'New to MarketFlow? Create an account' : 'Already registered? Sign in'}
        </button>
      </motion.section>
    </main>
  )
}
