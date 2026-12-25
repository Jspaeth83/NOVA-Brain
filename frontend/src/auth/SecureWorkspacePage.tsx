import AuthWorkspace from './AuthWorkspace'
import { auth } from './supabase'

/** Navigation wrapper: keeps the existing authentication and tenant management untouched. */
export default function SecureWorkspacePage() {
  return <div style={{ minHeight: '100vh', overflowY: 'auto', padding: '24px 16px 64px', background: '#070f1b' }}>
    <nav aria-label="Navigation NOVA Brain" style={{ maxWidth: 944, margin: '0 auto 18px', display: 'flex', gap: 12, flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between' }}>
      <span style={{ color: '#b8d5ea', fontWeight: 700, letterSpacing: '.12em' }}>NOVA BRAIN</span>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
        <a href="/" style={{ display: 'inline-block', padding: '12px 18px', borderRadius: 10, background: '#0c79b7', color: '#fff', fontWeight: 700, textDecoration: 'none' }}>Accéder à NOVA Brain</a>
        <a href="/?view=imports" style={{ display: 'inline-block', padding: '12px 18px', borderRadius: 10, border: '1px solid #4f92bb', color: '#e6f5ff', textDecoration: 'none' }}>Ouvrir Import</a>
      </div>
    </nav>
    <AuthWorkspace />
    {auth.session && <p style={{ color: '#a7bed4', textAlign: 'center', marginTop: 20 }}>Ton compte reste connecté lorsque tu retournes dans NOVA Brain.</p>}
  </div>
}
