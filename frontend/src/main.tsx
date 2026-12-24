import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import './shell/layout.css'
import App from './App.tsx'
import AuthWorkspace from './auth/AuthWorkspace.tsx'
import CloudDocuments from './documents/CloudDocuments.tsx'

const path = window.location.pathname
createRoot(document.getElementById('root')!).render(
  <StrictMode>
    {path === '/compte-securise' ? <AuthWorkspace /> : path === '/documents-cloud' ? <CloudDocuments /> : <App />}
  </StrictMode>,
)
