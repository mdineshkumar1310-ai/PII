import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import api from '../utils/api'
import { FileText, ShieldAlert, CheckCircle, BarChart3, Clock, ArrowRight, ShieldCheck } from 'lucide-react'

const Dashboard = () => {
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    const fetchSummary = async () => {
      try {
        const res = await api.get('/api/logs/summary')
        setSummary(res.data)
      } catch (err) {
        console.error("Failed to load dashboard metrics", err)
        setError("Could not load metrics. Please check your backend connection.")
      } finally {
        setLoading(false)
      }
    }
    fetchSummary()
  }, [])

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-6 py-12 flex justify-center items-center h-[50vh]">
        <div className="flex flex-col items-center gap-3">
          <div className="w-10 h-10 border-4 border-teal-500 border-t-transparent rounded-full animate-spin"></div>
          <span className="text-sm text-slate-400 font-medium">Loading analytics dashboard...</span>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="max-w-7xl mx-auto px-6 py-12">
        <div className="bg-red-500/10 border border-red-500/20 text-red-300 rounded-xl p-6 text-center">
          <ShieldAlert className="w-12 h-12 text-red-400 mx-auto mb-4" />
          <h3 className="text-lg font-bold mb-2">Metrics Load Failure</h3>
          <p className="text-sm text-slate-400 mb-4">{error}</p>
          <button 
            onClick={() => window.location.reload()}
            className="px-4 py-2 bg-slate-800 hover:bg-slate-700 rounded-lg text-sm text-white font-medium border border-slate-700"
          >
            Retry Connection
          </button>
        </div>
      </div>
    )
  }

  // Calculate Privacy Health Score
  // Max score is 100. Each file containing PII decreases it.
  const totalScans = summary?.total_scanned || 0
  const totalPii = summary?.total_pii || 0
  const scansWithPii = summary?.recent_scans?.filter(s => s.pii_count > 0).length || 0
  const healthScore = totalScans === 0 ? 100 : Math.max(0, 100 - Math.round((scansWithPii / totalScans) * 45))

  return (
    <div className="max-w-7xl mx-auto px-6 py-10 space-y-8">
      {/* HEADER SECTION */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">Compliance Workspace</h1>
          <p className="text-sm text-slate-400">Overview of scanned files, PII compliance ratings, and audits.</p>
        </div>
        <Link
          to="/"
          className="flex items-center gap-2 bg-gradient-to-r from-teal-600 to-emerald-600 hover:from-teal-500 hover:to-emerald-500 text-white font-semibold px-5 py-2.5 rounded-xl shadow-lg hover:shadow-xl transition-all duration-300 text-sm"
        >
          Scan New Document
          <ArrowRight className="w-4 h-4" />
        </Link>
      </div>

      {/* METRICS GRID */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* STAT CARD 1 */}
        <div className="glass-card rounded-xl p-6 relative overflow-hidden">
          <div className="absolute top-0 left-0 w-2 h-full bg-teal-500"></div>
          <div className="flex justify-between items-start">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1">Total Scans</p>
              <h3 className="text-3xl font-extrabold text-white">{totalScans}</h3>
            </div>
            <span className="p-3 bg-teal-500/10 rounded-xl text-teal-400">
              <FileText className="w-6 h-6" />
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-4 flex items-center gap-1">
            <CheckCircle className="w-3.5 h-3.5 text-teal-400" />
            Database active and logging.
          </p>
        </div>

        {/* STAT CARD 2 */}
        <div className="glass-card rounded-xl p-6 relative overflow-hidden">
          <div className="absolute top-0 left-0 w-2 h-full bg-orange-500"></div>
          <div className="flex justify-between items-start">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1">PII Flags Identified</p>
              <h3 className="text-3xl font-extrabold text-white">{totalPii}</h3>
            </div>
            <span className="p-3 bg-orange-500/10 rounded-xl text-orange-400">
              <ShieldAlert className="w-6 h-6" />
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-4 flex items-center gap-1">
            <ShieldAlert className="w-3.5 h-3.5 text-orange-400" />
            Requires redaction before sharing.
          </p>
        </div>

        {/* STAT CARD 3 */}
        <div className="glass-card rounded-xl p-6 relative overflow-hidden">
          <div className="absolute top-0 left-0 w-2 h-full bg-indigo-500"></div>
          <div className="flex justify-between items-start">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1">Privacy Rating</p>
              <h3 className="text-3xl font-extrabold text-white">{healthScore}%</h3>
            </div>
            <span className="p-3 bg-indigo-500/10 rounded-xl text-indigo-400">
              <ShieldCheck className="w-6 h-6" />
            </span>
          </div>
          <p className="text-xs text-slate-400 mt-4">
            Rating is based on file redaction rates.
          </p>
        </div>
      </div>

      {/* CHARTS / DETAILS SPLIT PANEL */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* PII TYPE DISTRIBUTION */}
        <div className="glass-card rounded-xl p-6 lg:col-span-1 flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-2 mb-6">
              <BarChart3 className="w-5 h-5 text-teal-400" />
              <h4 className="font-bold text-white text-sm">Asset Breakdown</h4>
            </div>

            {Object.keys(summary?.pii_by_type || {}).length === 0 ? (
              <div className="text-center py-8 text-slate-500 text-xs">
                No PII detected yet. Run scans to see graphs.
              </div>
            ) : (
              <div className="space-y-4">
                {Object.entries(summary.pii_by_type).map(([key, count]) => {
                  const maxCount = Math.max(...Object.values(summary.pii_by_type))
                  const percentage = maxCount === 0 ? 0 : Math.round((count / maxCount) * 100)
                  return (
                    <div key={key} className="space-y-1">
                      <div className="flex justify-between text-xs font-medium">
                        <span className="text-slate-300">{key}</span>
                        <span className="text-teal-400 font-semibold">{count}</span>
                      </div>
                      <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
                        <div 
                          className="bg-gradient-to-r from-teal-500 to-emerald-500 h-1.5 rounded-full"
                          style={{ width: `${percentage}%` }}
                        ></div>
                      </div>
                    </div>
                  )
                })}
              </div>
            )}
          </div>
        </div>

        {/* RECENT SCANS TABLE */}
        <div className="glass-card rounded-xl p-6 lg:col-span-2">
          <div className="flex items-center gap-2 mb-6">
            <Clock className="w-5 h-5 text-teal-400" />
            <h4 className="font-bold text-white text-sm">Recent Operations</h4>
          </div>

          {!summary?.recent_scans || summary.recent_scans.length === 0 ? (
            <div className="text-center py-12 text-slate-500 text-xs">
              No files have been scanned yet.
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs border-collapse">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400 font-medium">
                    <th className="pb-3 pr-2">Filename</th>
                    <th className="pb-3 px-2">Date</th>
                    <th className="pb-3 px-2">Type</th>
                    <th className="pb-3 px-2">Flags</th>
                    <th className="pb-3 pl-2">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/40 text-slate-300">
                  {summary.recent_scans.map((scan) => (
                    <tr key={scan.id} className="hover:bg-slate-800/20 group">
                      <td className="py-3 pr-2 font-medium max-w-[150px] truncate text-white">
                        {scan.filename}
                      </td>
                      <td className="py-3 px-2 text-slate-400">
                        {new Date(scan.scanned_at).toLocaleDateString()}
                      </td>
                      <td className="py-3 px-2 font-mono uppercase text-slate-400">
                        {scan.file_type.replace('.', '')}
                      </td>
                      <td className="py-3 px-2">
                        <span className={`px-2 py-0.5 rounded-full font-bold ${scan.pii_count > 0 ? 'bg-orange-500/10 text-orange-400' : 'bg-teal-500/10 text-teal-400'}`}>
                          {scan.pii_count}
                        </span>
                      </td>
                      <td className="py-3 pl-2 flex items-center justify-between">
                        <span className={`px-2 py-0.5 rounded-full font-medium ${scan.status === 'Completed' ? 'bg-teal-500/10 text-teal-400' : 'bg-red-500/10 text-red-400'}`}>
                          {scan.status}
                        </span>
                        <Link 
                          to={`/scan/${scan.id}`}
                          className="opacity-0 group-hover:opacity-100 flex items-center gap-1 text-teal-400 hover:text-teal-300 font-semibold transition-opacity duration-200"
                        >
                          Details
                          <ArrowRight className="w-3.5 h-3.5" />
                        </Link>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default Dashboard
