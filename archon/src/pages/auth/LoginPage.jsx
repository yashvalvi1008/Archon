import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Eye, EyeOff, ArrowRight, AlertCircle, Loader2, Zap } from 'lucide-react'
import { useAuth } from '../../hooks/useAuth.jsx'

export default function LoginPage() {
  const navigate = useNavigate()
  const { login } = useAuth()
  const [form, setForm] = useState({ email: '', password: '', remember: false })
  const [showPass, setShowPass] = useState(false)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  function handleChange(e) {
    const { name, value, type, checked } = e.target
    setForm(prev => ({ ...prev, [name]: type === 'checkbox' ? checked : value }))
    if (error) setError('')
  }

  async function handleSubmit(e) {
    e.preventDefault()
    if (!form.email || !form.password) { setError('Please fill in all fields.'); return }
    setLoading(true)
    setError('')
    try {
      const user = await login(form.email, form.password)
      navigate(user.role === 'admin' ? '/admin' : '/user', { replace: true })
    } catch (err) {
      setError(err.message || 'Login failed. Check your credentials.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex bg-black text-white font-sans">

      {/* ── LEFT: Brand Panel ─────────────────────────────────────────── */}
      <div className="hidden lg:flex flex-col justify-between w-[52%] px-16 py-14 border-r border-white/10 relative overflow-hidden">
        {/* Faint grid texture */}
        <div
          className="absolute inset-0 opacity-[0.04]"
          style={{ backgroundImage: 'linear-gradient(rgba(255,255,255,1) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,1) 1px,transparent 1px)', backgroundSize: '60px 60px' }}
        />

        {/* Top: Logo */}
        <div className="relative flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-white flex items-center justify-center shrink-0">
            <Zap size={17} className="text-black" />
          </div>
          <span className="font-display font-bold text-white text-lg tracking-widest uppercase">ARCHON</span>
        </div>

        {/* Centre: Hero text */}
        <div className="relative space-y-6">
          <p className="text-xs font-semibold tracking-[0.25em] text-white/40 uppercase">Enterprise Backup Platform</p>
          <h1 className="font-display font-black text-[clamp(3rem,5vw,5.5rem)] leading-[0.92] tracking-tight text-white">
            PROTECT<br />EVERY<br />BYTE.
          </h1>
          <p className="text-white/50 text-base leading-relaxed max-w-xs">
            Archon delivers military-grade backup intelligence so your data is always safe, verified, and instantly recoverable.
          </p>

          {/* Stats row */}
          <div className="flex gap-8 pt-4 border-t border-white/10">
            {[
              { value: '99.99%', label: 'Uptime SLA' },
              { value: '256-bit', label: 'AES Encryption' },
              { value: '<15 min', label: 'Recovery Time' },
            ].map(s => (
              <div key={s.label}>
                <p className="text-white font-bold text-lg">{s.value}</p>
                <p className="text-white/40 text-xs mt-0.5">{s.label}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Bottom: Version */}
        <div className="relative text-white/20 text-xs tracking-widest">ARCHON v2.0 — ENTERPRISE EDITION</div>
      </div>

      {/* ── RIGHT: Login Form ─────────────────────────────────────────── */}
      <div className="flex-1 flex flex-col justify-center px-8 sm:px-16 lg:px-20 py-14">
        {/* Mobile logo */}
        <div className="lg:hidden flex items-center gap-3 mb-12">
          <div className="w-8 h-8 rounded-lg bg-white flex items-center justify-center">
            <Zap size={15} className="text-black" />
          </div>
          <span className="font-display font-bold text-white text-base tracking-widest uppercase">ARCHON</span>
        </div>

        <div className="w-full max-w-sm">
          <p className="text-[10px] font-semibold tracking-[0.25em] text-white/30 uppercase mb-3">Welcome back</p>
          <h2 className="font-display font-black text-4xl text-white tracking-tight mb-2">Sign In</h2>
          <p className="text-white/40 text-sm mb-10">Enter your credentials to access your portal.</p>

          <form onSubmit={handleSubmit} className="space-y-5">
            {error && (
              <div className="flex items-center gap-2.5 px-4 py-3 rounded-lg border border-red-800/60 bg-red-950/30 text-red-400 text-sm">
                <AlertCircle size={14} className="shrink-0" />
                {error}
              </div>
            )}

            {/* Email */}
            <div className="space-y-1.5">
              <label htmlFor="login-email" className="block text-xs font-semibold tracking-widest text-white/50 uppercase">Email</label>
              <input
                id="login-email"
                name="email"
                type="email"
                autoComplete="email"
                value={form.email}
                onChange={handleChange}
                placeholder="you@company.com"
                className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-sm text-white placeholder-white/20 outline-none transition-all duration-150 focus:border-white/40 focus:bg-white/10 hover:border-white/20"
              />
            </div>

            {/* Password */}
            <div className="space-y-1.5">
              <div className="flex items-center justify-between">
                <label htmlFor="login-password" className="block text-xs font-semibold tracking-widest text-white/50 uppercase">Password</label>
                <span className="text-xs text-white/30 hover:text-white/60 cursor-pointer transition-colors">Forgot?</span>
              </div>
              <div className="relative">
                <input
                  id="login-password"
                  name="password"
                  type={showPass ? 'text' : 'password'}
                  autoComplete="current-password"
                  value={form.password}
                  onChange={handleChange}
                  placeholder="••••••••"
                  className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 pr-11 text-sm text-white placeholder-white/20 outline-none transition-all duration-150 focus:border-white/40 focus:bg-white/10 hover:border-white/20"
                />
                <button
                  type="button"
                  onClick={() => setShowPass(v => !v)}
                  className="absolute right-3.5 top-1/2 -translate-y-1/2 text-white/30 hover:text-white/60 transition-colors"
                  aria-label="Toggle password visibility"
                >
                  {showPass ? <EyeOff size={15} /> : <Eye size={15} />}
                </button>
              </div>
            </div>

            {/* Remember */}
            <div className="flex items-center gap-2.5">
              <input
                id="login-remember"
                name="remember"
                type="checkbox"
                checked={form.remember}
                onChange={handleChange}
                className="w-4 h-4 rounded border-white/20 bg-white/5 accent-white cursor-pointer"
              />
              <label htmlFor="login-remember" className="text-sm text-white/40 cursor-pointer select-none">Keep me signed in</label>
            </div>

            {/* Submit */}
            <button
              id="login-submit"
              type="submit"
              disabled={loading}
              className="group w-full flex items-center justify-center gap-2.5 bg-white text-black text-sm font-bold py-3 rounded-xl hover:bg-white/90 active:scale-[0.98] transition-all duration-150 disabled:opacity-50 disabled:cursor-not-allowed mt-2"
            >
              {loading
                ? <><Loader2 size={15} className="animate-spin" /> Signing in…</>
                : <><span>Sign In</span><ArrowRight size={15} className="group-hover:translate-x-0.5 transition-transform" /></>
              }
            </button>
          </form>

          {/* Register link */}
          <p className="mt-8 text-sm text-white/30">
            No account?{' '}
            <Link to="/auth/register" className="text-white/70 hover:text-white font-medium transition-colors underline underline-offset-4 decoration-white/20 hover:decoration-white/60">
              Request access →
            </Link>
          </p>

          {/* Demo hint */}
          <p className="mt-6 text-xs text-white/20 font-mono">
            Demo — Admin: <span className="text-white/40">admin@archon.io / demo</span><br />
            Demo — User: &nbsp;<span className="text-white/40">user@archon.io / demo</span>
          </p>
        </div>
      </div>
    </div>
  )
}
