import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import './shell/layout.css'
import './documents/cloud-documents-scroll.css'
import './auth/nova-auth-theme.css'
import App from './App.tsx'
import SecureWorkspacePage from './auth/SecureWorkspacePage.tsx'
import CloudDocuments from './documents/CloudDocuments.tsx'

const path = window.location.pathname
if (path === '/documents-cloud') document.body.classList.add('nova-cloud-documents')
createRoot(document.getElementById('root')!).render(
  <StrictMode>
    {path === '/compte-securise' ? <SecureWorkspacePage /> : path === '/documents-cloud' ? <CloudDocuments /> : <App />}
  </StrictMode>,
)
