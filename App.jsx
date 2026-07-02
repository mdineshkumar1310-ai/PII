import React, { useState } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate, useNavigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import Navbar from './components/Navbar'
import Login from './components/Login'
import Register from './components/Register'
import Dashboard from './components/Dashboard'
import FileUpload from './components/FileUpload'
import ScanResults from './components/ScanResults'
import LogViewer from './components/LogViewer'
import { ShieldCheck, ShieldAlert, ArrowRight, FileText } from 'lucide-react'

// Private Route component to block anonymous users from dashboard/history
const PrivateRoute = ({ children }) => {
  const { user, loading } = useAuth()

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] gap-3 text-slate-400">
        <div className="w-8 h-8 border-2 border-teal-500 border-t-transparent rounded-full animate-spin"></div>
        <span>Restoring session context...</span>
      </div>
    )
  }

  return user ? children : <Navigate to="/login" replace />
}

// Scanner Page Wrapper
const ScannerPage = ({ activeScan, setActiveScan }) => {
  const { user } = useAuth()
  
  return (
    <div className="max-w-7xl mx-auto px-6 py-10 space-y-8">
      {/* Intro Header */}
      {!activeScan && (
        <div className="text-center space-y-3 max-w-2xl mx-auto mt-6">
          <div className="inline-flex items-center gap-1.5 px-3 py-1 bg-teal-500/10 border border-teal-500/20 text-teal-400 text-xs font-semibold rounded-full uppercase tracking-wider">
            Smart India Hackathon Prototype
          </div>
          <h1 className="text-3xl md:text-4xl font-extrabold tracking-tight text-white">
            Identify and Redact Government <span className="text-teal-400">PII Assets</span>
          </h1>
          <p className="text-sm text-slate-400 leading-relaxed">
            Ensure document compliance. Instantly audit dossiers for Aadhaar cards, PAN registries, 
            banking credentials, tax documents, and contact logs. Supports scanned OCR and file redact utilities.
          </p>
        </div>
      )}

      {/* Main workspace display toggles */}
      {activeScan ? (
        <ScanResults 
          results={activeScan} 
          onReset={() => setActiveScan(null)} 
        />
      ) : (
        <div className="space-y-6">
          <FileUpload onScanSuccess={(data) => setActiveScan(data)} />
          
          {!user && (
            <div className="max-w-lg mx-auto bg-slate-800/20 border border-slate-700/40 rounded-xl p-4 text-center">
              <span className="text-xs text-slate-400 block mb-2">
                Running in guest session mode. Scan logs will not be saved permanently.
              </span>
              <a href="/register" className="text-xs text-teal-400 hover:underline font-bold">
                Register a free account to enable compliance dashboard history.
              </a>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

function MainApp() {
  const [activeScan, setActiveScan] = useState(null)
  const navigate = useNavigate()

  // Handler to load historical scan logs into results page
  const handleSelectHistoricalScan = (scanDetail) => {
    setActiveScan({
      scan_id: scanDetail.id,
      filename: scanDetail.filename,
      file_type: scanDetail.file_type,
      file_size: scanDetail.file_size,
      pii_count: scanDetail.pii_count,
      scanned_at: scanDetail.scanned_at,
      entities: scanDetail.entities,
      extracted_text: scanDetail.extracted_text || "Text content has expired or is stored inside log tables."
    })
    navigate('/')
  }

  return (
    <div className="min-h-screen bg-slate-900 flex flex-col">
      <Navbar />
      <div className="flex-1">
        <Routes>
          <Route 
            path="/" 
            element={
              <ScannerPage 
                activeScan={activeScan} 
                setActiveScan={setActiveScan} 
              />
            } 
          />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          
          <Route 
            path="/dashboard" 
            element={
              <PrivateRoute>
                <Dashboard />
              </PrivateRoute>
            } 
          />
          <Route 
            path="/logs" 
            element={
              <PrivateRoute>
                <LogViewer onSelectScan={handleSelectHistoricalScan} />
              </PrivateRoute>
            } 
          />
          
          {/* Redirect missing routes */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </div>
      
      {/* FOOTER */}
      <footer className="py-6 border-t border-slate-800 text-center text-xs text-slate-500 mt-12 bg-slate-950/20">
        <div className="max-w-7xl mx-auto px-6 flex flex-col sm:flex-row justify-between items-center gap-4">
          <span>© 2026 PII Compliance Suite. Designed for SIH Hackathon.</span>
          <span className="flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-teal-500 animate-pulse"></span>
            All operations occur inside a secure sandbox.
          </span>
        </div>
      </footer>
    </div>
  )
}

function App() {
  return (
    <Router>
      <AuthProvider>
        <MainApp />
      </AuthProvider>
    </Router>
  )
}

export default App
