import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import './shell/layout.css'
import App from './App.tsx'
import AuthWorkspace from './auth/AuthWorkspace.tsx'

const isAccountRoute = window.location.pathname === '/compte-securise'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    {isAccountRoute ? <AuthWorkspace /> : <App />}
  </StrictMode>,
)
