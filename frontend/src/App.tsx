import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { lazy, Suspense } from 'react'

import { AppShell } from './components/layout/app-shell'
import { ThemeProvider } from './components/theme/theme-provider'
import { AuthProvider } from './features/auth/auth-provider'
import { ProtectedRoute } from './features/auth/protected-route'
import { AuthPage } from './pages/auth-page'

const DashboardPage = lazy(() => import('./pages/dashboard-page').then(module => ({ default: module.DashboardPage })))
const BusinessesPage = lazy(() => import('./pages/businesses-page').then(module => ({ default: module.BusinessesPage })))
const CampaignsPage = lazy(() => import('./pages/campaigns-page').then(module => ({ default: module.CampaignsPage })))
const ContentPage = lazy(() => import('./pages/content-page').then(module => ({ default: module.ContentPage })))
const AnalyticsPage = lazy(() => import('./pages/analytics-page').then(module => ({ default: module.AnalyticsPage })))
const SettingsPage = lazy(() => import('./pages/settings-page').then(module => ({ default: module.SettingsPage })))

const queryClient = new QueryClient({
  defaultOptions: { queries: { staleTime: 30_000, retry: 1, refetchOnWindowFocus: false } },
})

function ProtectedApp() {
  return (
    <ProtectedRoute>
      <AppShell>
        <Suspense fallback={<div>Loading...</div>}>
          <Routes>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/businesses" element={<BusinessesPage />} />
            <Route path="/campaigns" element={<CampaignsPage />} />
            <Route path="/content" element={<ContentPage />} />
            <Route path="/analytics" element={<AnalyticsPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="*" element={<DashboardPage />} />
          </Routes>
        </Suspense>
      </AppShell>
    </ProtectedRoute>
  )
}

function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <QueryClientProvider client={queryClient}>
          <BrowserRouter>
            <Routes>
              <Route path="/login" element={<AuthPage mode="login" />} />
              <Route path="/register" element={<AuthPage mode="register" />} />
              <Route path="/*" element={<ProtectedApp />} />
            </Routes>
          </BrowserRouter>
        </QueryClientProvider>
      </AuthProvider>
    </ThemeProvider>
  )
}

export default App
