import React from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { ShieldCheck, LogOut, LayoutDashboard, FileText, User } from 'lucide-react'

const Navbar = () => {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/')
  }

  return (
    <nav className="glass-panel sticky top-0 z-50 px-6 py-4 shadow-lg">
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        {/* LOGO */}
        <Link to="/" className="flex items-center gap-2 group">
          <ShieldCheck className="w-8 h-8 text-teal-400 group-hover:scale-110 transition-transform duration-300" />
          <span className="text-xl font-bold tracking-tight text-white">
            PII <span className="text-teal-400">Compliance</span>
          </span>
        </Link>

        {/* NAVIGATION LINKS */}
        <div className="flex items-center gap-6">
          <Link 
            to="/" 
            className="text-slate-300 hover:text-white flex items-center gap-1.5 text-sm font-medium transition-colors"
          >
            <FileText className="w-4 h-4 text-teal-500" />
            Scanner
          </Link>
          
          {user && (
            <>
              <Link 
                to="/dashboard" 
                className="text-slate-300 hover:text-white flex items-center gap-1.5 text-sm font-medium transition-colors"
              >
                <LayoutDashboard className="w-4 h-4 text-teal-500" />
                Dashboard
              </Link>
              <Link 
                to="/logs" 
                className="text-slate-300 hover:text-white flex items-center gap-1.5 text-sm font-medium transition-colors"
              >
                <User className="w-4 h-4 text-teal-500" />
                Logs
              </Link>
            </>
          )}
        </div>

        {/* USER PROFILE / AUTH BUTTONS */}
        <div className="flex items-center gap-4">
          {user ? (
            <div className="flex items-center gap-4">
              <span className="text-sm text-slate-300 hidden md:block">
                Welcome, <span className="text-teal-400 font-semibold">{user.username}</span>
              </span>
              <button
                onClick={handleLogout}
                className="flex items-center gap-2 px-4 py-2 text-sm font-medium text-slate-300 hover:text-white bg-slate-800 hover:bg-slate-700 border border-slate-700 rounded-lg transition-all"
              >
                <LogOut className="w-4 h-4" />
                Logout
              </button>
            </div>
          ) : (
            <div className="flex items-center gap-3">
              <Link
                to="/login"
                className="text-sm font-medium text-slate-300 hover:text-white px-4 py-2 hover:bg-slate-800 rounded-lg transition-all"
              >
                Login
              </Link>
              <Link
                to="/register"
                className="text-sm font-medium text-white bg-gradient-to-r from-teal-600 to-emerald-600 hover:from-teal-500 hover:to-emerald-500 px-4 py-2 rounded-lg shadow-md hover:shadow-lg transition-all duration-300"
              >
                Register
              </Link>
            </div>
          )}
        </div>
      </div>
    </nav>
  )
}

export default Navbar
