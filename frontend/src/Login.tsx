import { FormEvent, useState } from 'react'
import { ArrowRight, Globe, HeartHandshake, LockKeyhole, Mail, Server, ShieldCheck } from 'lucide-react'
import { apiError, AuthResponse, getApiBaseUrl, setApiBaseUrl, signIn } from './api'

export default function Login({ onLogin }: { onLogin: (value: AuthResponse) => void }) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [apiUrl, setApiUrl] = useState(getApiBaseUrl())
  const [showConfig, setShowConfig] = useState(false)

  async function submit(e: FormEvent) {
    e.preventDefault()
    setBusy(true)
    setError('')
    try {
      setApiBaseUrl(apiUrl)
      onLogin(await signIn(email, password))
    } catch (err) {
      setError(apiError(err))
    } finally {
      setBusy(false)
    }
  }

  function handleSaveUrl() {
    setApiBaseUrl(apiUrl)
    setError('')
  }

  return (
    <main className="login-page">
      <section className="login-panel">
        <div className="brand">
          <HeartHandshake />
          <span>
            MM TM <b>Matrimony</b>
          </span>
        </div>
        <div className="login-intro">
          <span className="eyebrow">
            <ShieldCheck size={14} /> SECURE ADMIN ACCESS
          </span>
          <h1>Welcome back</h1>
          <p>Manage your community, approvals and member experience from one place.</p>
        </div>
        <form onSubmit={submit}>
          <label>
            Email address
            <div className="input">
              <Mail size={17} />
              <input
                type="email"
                required
                value={email}
                onChange={e => setEmail(e.target.value)}
                placeholder="admin@matrimony.in"
              />
            </div>
          </label>
          <label>
            Password
            <div className="input">
              <LockKeyhole size={17} />
              <input
                type="password"
                required
                value={password}
                onChange={e => setPassword(e.target.value)}
                placeholder="Enter your password"
              />
            </div>
          </label>

          {error && (
            <div className="banner error-banner">
              <p className="error" style={{ margin: 0 }}>{error}</p>
              {!showConfig && (
                <button
                  type="button"
                  className="link-btn"
                  style={{ marginTop: '6px', fontSize: '12px', background: 'none', border: 'none', color: '#147451', textDecoration: 'underline', cursor: 'pointer', padding: 0 }}
                  onClick={() => setShowConfig(true)}
                >
                  Configure Backend API URL
                </button>
              )}
            </div>
          )}

          {showConfig && (
            <div className="api-config-box" style={{ background: '#f4f8f6', border: '1px solid #d4e3dc', padding: '12px', borderRadius: '8px', marginBottom: '14px' }}>
              <label style={{ fontSize: '12px', fontWeight: 600, display: 'block', marginBottom: '4px' }}>
                <Server size={13} style={{ verticalAlign: 'middle', marginRight: '4px' }} /> Backend API URL
              </label>
              <div style={{ display: 'flex', gap: '6px' }}>
                <input
                  type="url"
                  value={apiUrl}
                  onChange={e => setApiUrl(e.target.value)}
                  placeholder="https://your-backend.onrender.com/api/v1"
                  style={{ flex: 1, padding: '6px 10px', fontSize: '13px', borderRadius: '6px', border: '1px solid #c2d4cb' }}
                />
                <button
                  type="button"
                  className="secondary"
                  style={{ padding: '6px 12px', fontSize: '12px' }}
                  onClick={handleSaveUrl}
                >
                  Save
                </button>
              </div>
              <small style={{ color: '#687970', fontSize: '11px', display: 'block', marginTop: '4px' }}>
                Default: <code>http://127.0.0.1:8000/api/v1</code>
              </small>
            </div>
          )}

          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
            <button
              type="button"
              style={{ background: 'none', border: 'none', color: '#6b7b72', fontSize: '12px', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '4px', padding: 0 }}
              onClick={() => setShowConfig(!showConfig)}
            >
              <Globe size={13} /> {showConfig ? 'Hide' : 'Change'} Server URL
            </button>
          </div>

          <button className="primary" disabled={busy}>
            {busy ? 'Signing in…' : 'Sign in'} <ArrowRight size={17} />
          </button>
        </form>
      </section>
    </main>
  )
}
