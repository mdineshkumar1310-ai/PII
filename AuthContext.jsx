import React, { createContext, useState, useEffect, useContext } from 'react'
import api from '../utils/api'

const AuthContext = createContext(null)

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  // On initial mount, restore session if JWT exists
  useEffect(() => {
    const checkSession = async () => {
      const token = localStorage.getItem('token')
      if (token) {
        try {
          const res = await api.get('/api/auth/me')
          setUser(res.data)
        } catch (err) {
          console.error("Session restore failed", err)
          localStorage.removeItem('token')
          setUser(null)
        }
      }
      setLoading(false)
    }
    checkSession()
  }, [])

  const login = async (username, password) => {
    setLoading(true)
    setError(null)
    try {
      // Login endpoint expects URL-encoded form data (OAuth2 standard)
      const params = new URLSearchParams()
      params.append('username', username)
      params.append('password', password)

      const res = await api.post('/api/auth/login', params, {
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded'
        }
      })
      
      const { access_token } = res.data
      localStorage.setItem('token', access_token)

      // Fetch user profile info
      const userRes = await api.get('/api/auth/me')
      setUser(userRes.data)
      setLoading(false)
      return true
    } catch (err) {
      console.error("Login failed", err)
      setError(err.response?.data?.detail || "Invalid credentials.")
      setLoading(false)
      return false
    }
  }

  const register = async (username, email, password) => {
    setLoading(true)
    setError(null)
    try {
      await api.post('/api/auth/register', {
        username,
        email,
        password
      })
      
      // Auto login user upon successful registration
      const success = await login(username, password)
      return success
    } catch (err) {
      console.error("Registration failed", err)
      setError(err.response?.data?.detail || "Registration failed. Try a different username/email.")
      setLoading(false)
      return false
    }
  }

  const logout = () => {
    localStorage.removeItem('token')
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, loading, error, login, register, logout, setError }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
