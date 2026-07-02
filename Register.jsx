import React, { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { Lock, User, Mail, AlertCircle, Loader } from 'lucide-react'

const Register = () => {
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [validationError, setValidationError] = useState('')
  
  const { register, loading, error, setError } = useAuth()
  const navigate = useNavigate()

  useEffect(() => {
    setError(null)
  }, [setError])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setValidationError('')

    if (password.length < 6) {
      setValidationError("Password must be at least 6 characters long.")
      return
    }

    if (password !== confirmPassword) {
      setValidationError("Passwords do not match.")
      return
    }

    const success = await register(username, email, password)
    if (success) {
      navigate('/dashboard')
    }
  }

  return (
    <div className="max-w-md w-full mx-auto my-16 px-4">
      <div className="glass-card rounded-2xl p-8 shadow-2xl relative overflow-hidden">
        {/* Glow effect */}
        <div className="absolute -top-24 -left-24 w-48 h-48 bg-teal-500 rounded-full blur-3xl opacity-20 pointer-events-none"></div>
        <div className="absolute -bottom-24 -right-24 w-48 h-48 bg-indigo-500 rounded-full blur-3xl opacity-20 pointer-events-none"></div>

        <div className="text-center mb-8 relative">
          <h2 className="text-2xl font-extrabold tracking-tight text-white mb-2">Create Account</h2>
          <p className="text-sm text-slate-400">Join the PII compliance suite platform</p>
        </div>

        {(error || validationError) && (
          <div className="bg-red-500/10 border border-red-500/20 text-red-300 rounded-lg p-3 flex items-start gap-2 text-sm mb-6">
            <AlertCircle className="w-5 h-5 shrink-0 text-red-400" />
            <span>{validationError || error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-5 relative">
          {/* USERNAME */}
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">Username</label>
            <div className="relative">
              <span className="absolute inset-y-0 left-0 pl-3.5 flex items-center text-slate-400">
                <User className="w-4 h-4" />
              </span>
              <input
                type="text"
                required
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="john_doe"
                className="w-full bg-slate-800/50 hover:bg-slate-850 focus:bg-slate-900 border border-slate-700/60 focus:border-teal-500 text-white rounded-lg pl-10 pr-4 py-2.5 outline-none transition-all placeholder:text-slate-500 text-sm"
              />
            </div>
          </div>

          {/* EMAIL */}
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">Email Address</label>
            <div className="relative">
              <span className="absolute inset-y-0 left-0 pl-3.5 flex items-center text-slate-400">
                <Mail className="w-4 h-4" />
              </span>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="john@example.com"
                className="w-full bg-slate-800/50 hover:bg-slate-850 focus:bg-slate-900 border border-slate-700/60 focus:border-teal-500 text-white rounded-lg pl-10 pr-4 py-2.5 outline-none transition-all placeholder:text-slate-500 text-sm"
              />
            </div>
          </div>

          {/* PASSWORD */}
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">Password</label>
            <div className="relative">
              <span className="absolute inset-y-0 left-0 pl-3.5 flex items-center text-slate-400">
                <Lock className="w-4 h-4" />
              </span>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Min 6 characters"
                className="w-full bg-slate-800/50 hover:bg-slate-850 focus:bg-slate-900 border border-slate-700/60 focus:border-teal-500 text-white rounded-lg pl-10 pr-4 py-2.5 outline-none transition-all placeholder:text-slate-500 text-sm"
              />
            </div>
          </div>

          {/* CONFIRM PASSWORD */}
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1.5">Confirm Password</label>
            <div className="relative">
              <span className="absolute inset-y-0 left-0 pl-3.5 flex items-center text-slate-400">
                <Lock className="w-4 h-4" />
              </span>
              <input
                type="password"
                required
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                placeholder="Re-enter password"
                className="w-full bg-slate-800/50 hover:bg-slate-850 focus:bg-slate-900 border border-slate-700/60 focus:border-teal-500 text-white rounded-lg pl-10 pr-4 py-2.5 outline-none transition-all placeholder:text-slate-500 text-sm"
              />
            </div>
          </div>

          {/* SUBMIT */}
          <button
            type="submit"
            disabled={loading}
            className="w-full flex items-center justify-center gap-2 text-white bg-gradient-to-r from-teal-600 to-emerald-600 hover:from-teal-500 hover:to-emerald-500 disabled:from-teal-800 disabled:to-emerald-800 disabled:cursor-not-allowed py-2.5 rounded-lg shadow-md hover:shadow-lg font-medium transition-all duration-300 text-sm mt-8"
          >
            {loading ? (
              <>
                <Loader className="w-4 h-4 animate-spin" />
                Registering...
              </>
            ) : (
              "Sign Up"
            )}
          </button>
        </form>

        <div className="text-center mt-6 text-xs text-slate-400">
          Already have an account?{' '}
          <Link to="/login" className="text-teal-400 hover:underline font-semibold transition-colors">
            Login Here
          </Link>
        </div>
      </div>
    </div>
  )
}

export default Register
