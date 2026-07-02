import React, { useState, useEffect } from 'react'
import api from '../utils/api'
import { Calendar, FileText, Search, ShieldAlert, Eye, FileDown, AlertTriangle, ChevronRight, Loader } from 'lucide-react'

const LogViewer = ({ onSelectScan }) => {
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [searchQuery, setSearchQuery] = useState('')

  useEffect(() => {
    const fetchLogs = async () => {
      try {
        const res = await api.get('/api/logs')
        setLogs(res.data)
      } catch (err) {
        console.error("Failed to load historical audit logs", err)
        setError("Unable to load log history. Please check your backend connection.")
      } finally {
        setLoading(false)
      }
    }
    fetchLogs()
  }, [])

  const handleLoadDetails = async (scanId) => {
    setLoading(true)
    try {
      const res = await api.get(`/api/logs/${scanId}`)
      // Load details into parent workbench
      onSelectScan(res.data)
    } catch (err) {
      console.error("Failed to fetch detailed scan log", err)
      alert("Could not load details for this scan log.")
      setLoading(false)
    }
  }

  const downloadReport = (scanId) => {
    window.open(`/api/scan/${scanId}/report`, '_blank')
  }

  const filteredLogs = logs.filter(log =>
    log.filename.toLowerCase().includes(searchQuery.toLowerCase())
  )

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-6 py-12 flex justify-center items-center h-[50vh]">
        <div className="flex flex-col items-center gap-3">
          <Loader className="w-10 h-10 border-4 border-teal-500 border-t-transparent rounded-full animate-spin text-teal-400" />
          <span className="text-sm text-slate-400 font-medium">Retrieving scan registry...</span>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="max-w-7xl mx-auto px-6 py-12">
        <div className="bg-red-500/10 border border-red-500/20 text-red-300 rounded-xl p-6 text-center">
          <AlertTriangle className="w-12 h-12 text-red-400 mx-auto mb-4" />
          <h3 className="text-lg font-bold mb-2">History Load Failure</h3>
          <p className="text-sm text-slate-400 mb-4">{error}</p>
        </div>
      </div>
    )
  }

  return (
    <div className="max-w-7xl mx-auto px-6 py-10 space-y-6">
      {/* HEADER & SEARCH BLOCK */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">Scan Log Directory</h1>
          <p className="text-sm text-slate-400">Complete historical registry and compliance audits.</p>
        </div>

        {/* SEARCH BAR */}
        <div className="relative w-full md:w-80">
          <span className="absolute inset-y-0 left-0 pl-3.5 flex items-center text-slate-400 pointer-events-none">
            <Search className="w-4 h-4" />
          </span>
          <input
            type="text"
            placeholder="Search by filename..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full bg-slate-800/40 focus:bg-slate-900 border border-slate-700/60 focus:border-teal-500 text-white rounded-lg pl-10 pr-4 py-2 outline-none transition-all placeholder:text-slate-500 text-xs"
          />
        </div>
      </div>

      {/* TABLE WORKSPACE */}
      <div className="glass-panel border border-slate-700/50 rounded-xl overflow-hidden shadow-xl">
        {filteredLogs.length === 0 ? (
          <div className="text-center py-20 text-slate-500 text-sm">
            No scanned assets match your query.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="bg-slate-800/40 text-slate-400 font-semibold border-b border-slate-700">
                  <th className="py-4 px-6">ID</th>
                  <th className="py-4 px-4">Filename</th>
                  <th className="py-4 px-4">Scanned Date</th>
                  <th className="py-4 px-4">Extension</th>
                  <th className="py-4 px-4 text-center">PII Flags</th>
                  <th className="py-4 px-4">Status</th>
                  <th className="py-4 px-6 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/40 text-slate-300">
                {filteredLogs.map((log) => (
                  <tr key={log.id} className="hover:bg-slate-800/20 group transition-colors">
                    <td className="py-3 px-6 text-slate-400 font-mono">#{log.id}</td>
                    <td className="py-3 px-4 font-semibold text-white max-w-[220px] truncate">
                      {log.filename}
                    </td>
                    <td className="py-3 px-4 text-slate-400 flex items-center gap-1.5 mt-1 border-none">
                      <Calendar className="w-3.5 h-3.5" />
                      {new Date(log.scanned_at).toLocaleString()}
                    </td>
                    <td className="py-3 px-4 font-mono uppercase text-slate-400">
                      {log.file_type.replace('.', '')}
                    </td>
                    <td className="py-3 px-4 text-center">
                      <span className={`px-2.5 py-0.5 rounded-full font-bold ${log.pii_count > 0 ? 'bg-orange-500/10 text-orange-400' : 'bg-teal-500/10 text-teal-400'}`}>
                        {log.pii_count}
                      </span>
                    </td>
                    <td className="py-3 px-4">
                      <span className={`px-2 py-0.5 rounded-full font-medium ${log.status === 'Completed' ? 'bg-teal-500/10 text-teal-400' : 'bg-red-500/10 text-red-400'}`}>
                        {log.status}
                      </span>
                    </td>
                    <td className="py-3 px-6 text-right space-x-2">
                      {log.status === 'Completed' && (
                        <>
                          <button
                            onClick={() => handleLoadDetails(log.id)}
                            className="inline-flex items-center gap-1 px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-teal-400 hover:text-teal-350 border border-slate-700 rounded-md transition-all font-semibold"
                          >
                            <Eye className="w-3.5 h-3.5" />
                            Verify
                          </button>
                          <button
                            onClick={() => downloadReport(log.id)}
                            className="inline-flex items-center gap-1 px-3 py-1.5 bg-slate-850 hover:bg-slate-750 text-slate-300 hover:text-white border border-slate-800 rounded-md transition-all font-semibold"
                          >
                            <FileDown className="w-3.5 h-3.5" />
                            Report
                          </button>
                        </>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}

export default LogViewer
