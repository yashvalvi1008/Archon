import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  Eye, EyeOff, ArrowRight, AlertCircle, CheckCircle2,
  Loader2, Zap, ShieldCheck, Database, RotateCcw, Lock, BarChart3
} from 'lucide-react'
import { useAuth } from '../../hooks/useAuth.jsx'

// ── Password strength ─────────────────────────────────────────────────────────
function StrengthBar({ password }) {
  const checks = [
    password.length >= 8,
    /[A-Z]/.test(password),
    /[a-z]/.test(password),
    /[\d\W]/.test(password),
  ]
  const score = checks.filter(Boolean).length
  const colors = ['bg-red-500', 'bg-orange-500', 'bg-yellow-400', 'bg-emerald-400']
  const labels = ['Weak', 'Fair', 'Good', 'Strong']
  if (!password) return null
  return (
    <div className="mt-2 space-y-1.5">
      <div className="flex gap-1">
        {[0, 1, 2, 3].map(i => (
          <div key={i} className={`h-0.5 flex-1 rounded-full transition-all duration-300 ${i < score ? colors[score - 1] : 'bg-white/10'}`} />
        ))}
      </div>
      <p className={`text-[11px] ${score > 0 ? colors[score - 1].replace('bg-', 'text-') : 'text-white/30'}`}>
        {score > 0 ? labels[score - 1] : ''} password
      </p>
    </div>
  )
}

// ── Feature card for the info panel ──────────────────────────────────────────
function Feature({ icon: Icon, title, desc }) {
  return (
    <div className="flex gap-3.5 group">
      <div className="mt-0.5 w-8 h-8 rounded-lg border border-white/10 flex items-center justify-center shrink-0 group-hover:border-white/30 transition-colors">
        <Icon size={15} className="text-white/50 group-hover:text-white/80 transition-colors" />
      </div>
      <div>
        <p className="text-sm font-semibold text-white/80">{title}</p>
        <p className="text-xs text-white/[0.35] leading-relaxed mt-0.5">{desc}</p>
      </div>
    </div>
  )
}

// ── Main component ─────────────────────────────────────────────────────────────
export default function RegisterPage() {
  const navigate = useNavigate()
  const { register } = useAuth()
  const [form, setForm] = useState({
    fullName: '', email: '', role: 'user',
    password: '', confirmPassword: '', agree: false,
  })
  const [showPass, setShowPass] = useState(false)
  const [showConfirm, setShowConfirm] = useState(false)
  const [errors, setErrors] = useState({})
  const [apiError, setApiError] = useState('')
  const [loading, setLoading] = useState(false)

  function handleChange(e) {
    const { name, value, type, checked } = e.target
    setForm(prev => ({ ...prev, [name]: type === 'checkbox' ? checked : value }))
    setErrors(prev => ({ ...prev, [name]: '' }))
    if (apiError) setApiError('')
  }

  function validate() {
    const errs = {}
    if (!form.fullName.trim()) errs.fullName = 'Required'
    if (!form.email) errs.email = 'Required'
    else if (!/\S+@\S+\.\S+/.test(form.email)) errs.email = 'Invalid email'
    if (!form.password) errs.password = 'Required'
    else if (form.password.length < 6) errs.password = 'Min 6 characters'
    if (form.password !== form.confirmPassword) errs.confirmPassword = 'Passwords do not match'
    if (!form.agree) errs.agree = 'You must agree to continue'
    return errs
  }

  async function handleSubmit(e) {
    e.preventDefault()
    const errs = validate()
    if (Object.keys(errs).length) { setErrors(errs); return }
    setLoading(true)
    setApiError('')
    try {
      const user = await register(form.fullName, form.email, form.password, form.role)
      navigate(user.role === 'admin' ? '/admin' : '/user', { replace: true })
    } catch (err) {
      setApiError(err.message || 'Registration failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex bg-black text-white font-sans">

      {/* ── LEFT: Info Panel ──────────────────────────────────────────── */}
      <div className="hidden lg:flex flex-col justify-between w-[52%] px-16 py-14 border-r border-white/10 relative overflow-hidden">
        {/* Grid texture */}
        <div
          className="absolute inset-0 opacity-[0.04]"
          style={{ backgroundImage: 'linear-gradient(rgba(255,255,255,1) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,1) 1px,transparent 1px)', backgroundSize: '60px 60px' }}
        />

        {/* Logo */}
        <div className="relative flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-white flex items-center justify-center shrink-0">
            <Zap size={17} className="text-black" />
          </div>
          <span className="font-display font-bold text-white text-lg tracking-widest uppercase">ARCHON</span>
        </div>

        {/* Hero */}
        <div className="relative space-y-8">
          <div className="space-y-4">
            <p className="text-[10px] font-semibold tracking-[0.25em] text-white/30 uppercase">Enterprise Backup Platform</p>
            <h1 className="font-display font-black text-[clamp(2.8rem,4.5vw,5rem)] leading-[0.9] tracking-tight text-white">
              BUILT FOR<br />ENTERPRISE<br />RESILIENCE.
            </h1>
            <p className="text-white/[0.45] text-sm leading-relaxed max-w-sm pt-2">
              Archon is a next-generation backup intelligence platform trusted by teams across finance, healthcare, and government — delivering automated protection, real-time verification, and instant recovery for critical infrastructure.
            </p>
          </div>

          {/* Feature list */}
          <div className="grid grid-cols-1 gap-4 pt-2">
            <Feature
              icon={ShieldCheck}
              title="Military-Grade Encryption"
              desc="AES-256 at rest and in transit. Zero-knowledge architecture keeps your data exclusively yours."
            />
            <Feature
              icon={RotateCcw}
              title="Instant Point-in-Time Recovery"
              desc="Restore any file, database, or full system to any point in time — typically in under 15 minutes."
            />
            <Feature
              icon={BarChart3}
              title="Real-Time Monitoring & Alerts"
              desc="Live dashboards, anomaly detection, and automated alerts keep your ops team one step ahead."
            />
            <Feature
              icon={Database}
              title="Multi-Source Backup Support"
              desc="PostgreSQL, MySQL, MongoDB, S3, on-prem servers — all managed from a single control plane."
            />
          </div>

          {/* Stats */}
          <div className="flex gap-8 pt-6 border-t border-white/10">
            {[
              { value: '99.99%', label: 'Uptime SLA' },
              { value: '500+', label: 'Enterprises' },
              { value: '<15 min', label: 'RTO Target' },
            ].map(s => (
              <div key={s.label}>
                <p className="text-white font-bold text-xl">{s.value}</p>
                <p className="text-white/[0.35] text-xs mt-0.5">{s.label}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Footer */}
        <div className="relative flex items-center justify-between">
          <span className="text-white/[0.15] text-xs tracking-widest">ARCHON v2.0 — ENTERPRISE</span>
          <div className="flex items-center gap-1.5 text-white/20 text-xs">
            <Lock size={10} />
            <span>SOC 2 Type II Compliant</span>
          </div>
        </div>
      </div>

      {/* ── RIGHT: Registration Form ──────────────────────────────────── */}
      <div className="flex-1 flex flex-col justify-center px-8 sm:px-14 lg:px-16 py-14 overflow-y-auto">
        {/* Mobile logo */}
        <div className="lg:hidden flex items-center gap-3 mb-10">
          <div className="w-8 h-8 rounded-lg bg-white flex items-center justify-center">
            <Zap size={15} className="text-black" />
          </div>
          <span className="font-display font-bold text-white text-base tracking-widest uppercase">ARCHON</span>
        </div>

        <div className="w-full max-w-sm">
          <p className="text-[10px] font-semibold tracking-[0.25em] text-white/30 uppercase mb-3">Get started</p>
          <h2 className="font-display font-black text-4xl text-white tracking-tight mb-2">Create Account</h2>
          <p className="text-white/40 text-sm mb-8">Join thousands of teams protecting their critical data.</p>

          <form onSubmit={handleSubmit} className="space-y-4" noValidate>

            {/* API-level error */}
            {apiError && (
              <div className="flex items-center gap-2.5 px-4 py-3 rounded-lg border border-red-800/60 bg-red-950/30 text-red-400 text-sm">
                <AlertCircle size={14} className="shrink-0" />
                {apiError}
              </div>
            )}

            {/* Full Name */}
            <div className="space-y-1.5">
              <label htmlFor="reg-fullname" className="block text-[10px] font-semibold tracking-widest text-white/40 uppercase">Full Name</label>
              <input
                id="reg-fullname"
                name="fullName"
                type="text"
                autoComplete="name"
                value={form.fullName}
                onChange={handleChange}
                placeholder="John Smith"
                className={`w-full bg-white/5 border rounded-xl px-4 py-3 text-sm text-white placeholder-white/20 outline-none transition-all duration-150 hover:border-white/20 focus:border-white/40 focus:bg-white/10 ${errors.fullName ? 'border-red-700/60' : 'border-white/10'}`}
              />
              {errors.fullName && <p className="text-xs text-red-400/80 flex items-center gap-1"><AlertCircle size={10} />{errors.fullName}</p>}
            </div>

            {/* Email */}
            <div className="space-y-1.5">
              <label htmlFor="reg-email" className="block text-[10px] font-semibold tracking-widest text-white/40 uppercase">Email Address</label>
              <input
                id="reg-email"
                name="email"
                type="email"
                autoComplete="email"
                value={form.email}
                onChange={handleChange}
                placeholder="you@company.com"
                className={`w-full bg-white/5 border rounded-xl px-4 py-3 text-sm text-white placeholder-white/20 outline-none transition-all duration-150 hover:border-white/20 focus:border-white/40 focus:bg-white/10 ${errors.email ? 'border-red-700/60' : 'border-white/10'}`}
              />
              {errors.email && <p className="text-xs text-red-400/80 flex items-center gap-1"><AlertCircle size={10} />{errors.email}</p>}
            </div>

            {/* Role selector */}
            <div className="space-y-1.5">
              <label className="block text-[10px] font-semibold tracking-widest text-white/40 uppercase">Account Role</label>
              <div className="grid grid-cols-2 gap-2">
                {['user', 'admin'].map(r => (
                  <label
                    key={r}
                    className={`flex items-center gap-2.5 px-4 py-2.5 rounded-xl border cursor-pointer transition-all duration-150 ${
                      form.role === r
                        ? 'border-white/50 bg-white/10 text-white'
                        : 'border-white/10 bg-white/5 text-white/40 hover:border-white/20 hover:text-white/60'
                    }`}
                  >
                    <input type="radio" name="role" value={r} checked={form.role === r} onChange={handleChange} className="sr-only" />
                    <span className={`w-3 h-3 rounded-full border flex items-center justify-center shrink-0 ${form.role === r ? 'border-white' : 'border-white/30'}`}>
                      {form.role === r && <span className="w-1.5 h-1.5 rounded-full bg-white" />}
                    </span>
                    <span className="text-sm font-medium capitalize">{r}</span>
                  </label>
                ))}
              </div>
            </div>

            {/* Password */}
            <div className="space-y-1.5">
              <label htmlFor="reg-password" className="block text-[10px] font-semibold tracking-widest text-white/40 uppercase">Password</label>
              <div className="relative">
                <input
                  id="reg-password"
                  name="password"
                  type={showPass ? 'text' : 'password'}
                  autoComplete="new-password"
                  value={form.password}
                  onChange={handleChange}
                  placeholder="Create a strong password"
                  className={`w-full bg-white/5 border rounded-xl px-4 py-3 pr-11 text-sm text-white placeholder-white/20 outline-none transition-all duration-150 hover:border-white/20 focus:border-white/40 focus:bg-white/10 ${errors.password ? 'border-red-700/60' : 'border-white/10'}`}
                />
                <button type="button" onClick={() => setShowPass(v => !v)} className="absolute right-3.5 top-1/2 -translate-y-1/2 text-white/30 hover:text-white/60 transition-colors" aria-label="Toggle password">
                  {showPass ? <EyeOff size={15} /> : <Eye size={15} />}
                </button>
              </div>
              {errors.password && <p className="text-xs text-red-400/80 flex items-center gap-1"><AlertCircle size={10} />{errors.password}</p>}
              <StrengthBar password={form.password} />
            </div>

            {/* Confirm password */}
            <div className="space-y-1.5">
              <label htmlFor="reg-confirm" className="block text-[10px] font-semibold tracking-widest text-white/40 uppercase">Confirm Password</label>
              <div className="relative">
                <input
                  id="reg-confirm"
                  name="confirmPassword"
                  type={showConfirm ? 'text' : 'password'}
                  autoComplete="new-password"
                  value={form.confirmPassword}
                  onChange={handleChange}
                  placeholder="Repeat your password"
                  className={`w-full bg-white/5 border rounded-xl px-4 py-3 pr-11 text-sm text-white placeholder-white/20 outline-none transition-all duration-150 hover:border-white/20 focus:border-white/40 focus:bg-white/10 ${errors.confirmPassword ? 'border-red-700/60' : form.confirmPassword && form.confirmPassword === form.password ? 'border-emerald-700/60' : 'border-white/10'}`}
                />
                <button type="button" onClick={() => setShowConfirm(v => !v)} className="absolute right-3.5 top-1/2 -translate-y-1/2 text-white/30 hover:text-white/60 transition-colors" aria-label="Toggle confirm password">
                  {showConfirm ? <EyeOff size={15} /> : <Eye size={15} />}
                </button>
                {form.confirmPassword && form.confirmPassword === form.password && (
                  <CheckCircle2 size={14} className="absolute right-10 top-1/2 -translate-y-1/2 text-emerald-500" />
                )}
              </div>
              {errors.confirmPassword && <p className="text-xs text-red-400/80 flex items-center gap-1"><AlertCircle size={10} />{errors.confirmPassword}</p>}
            </div>

            {/* Terms */}
            <div>
              <div className="flex items-start gap-2.5">
                <input
                  id="reg-agree"
                  name="agree"
                  type="checkbox"
                  checked={form.agree}
                  onChange={handleChange}
                  className="mt-0.5 w-4 h-4 rounded border-white/20 bg-white/5 accent-white cursor-pointer"
                />
                <label htmlFor="reg-agree" className="text-xs text-white/[0.35] cursor-pointer select-none leading-relaxed">
                  I agree to the{' '}
                  <span className="text-white/60 hover:text-white cursor-pointer transition-colors underline underline-offset-2">Terms of Service</span>
                  {' '}and{' '}
                  <span className="text-white/60 hover:text-white cursor-pointer transition-colors underline underline-offset-2">Privacy Policy</span>
                </label>
              </div>
              {errors.agree && <p className="text-xs text-red-400/80 flex items-center gap-1 mt-1 ml-6"><AlertCircle size={10} />{errors.agree}</p>}
            </div>

            {/* Submit */}
            <button
              id="register-submit"
              type="submit"
              disabled={loading}
              className="group w-full flex items-center justify-center gap-2.5 bg-white text-black text-sm font-bold py-3 rounded-xl hover:bg-white/90 active:scale-[0.98] transition-all duration-150 disabled:opacity-50 disabled:cursor-not-allowed mt-1"
            >
              {loading
                ? <><Loader2 size={15} className="animate-spin" />Creating account…</>
                : <><span>Create Account</span><ArrowRight size={15} className="group-hover:translate-x-0.5 transition-transform" /></>
              }
            </button>
          </form>

          <p className="mt-7 text-sm text-white/30">
            Already have an account?{' '}
            <Link to="/auth/login" className="text-white/70 hover:text-white font-medium transition-colors underline underline-offset-4 decoration-white/20 hover:decoration-white/60">
              Sign in →
            </Link>
          </p>
        </div>
      </div>
    </div>
  )
}
