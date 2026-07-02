import React, { useState } from 'react'
import api from '../utils/api'
import { FileText, ShieldAlert, Download, RefreshCw, FileCheck, CheckCircle2, ChevronRight, FileDown } from 'lucide-react'

const ScanResults = ({ results, onReset }) => {
  const { scan_id, filename, file_type, file_size, pii_count, entities, extracted_text } = results
  
  const [redactChar, setRedactChar] = useState('*')
  const [redactAll, setRedactAll] = useState(true)
  const [selectedTypes, setSelectedTypes] = useState([])
  const [redactStatus, setRedactStatus] = useState('idle') // idle, redacting, success, error
  const [redactedFileUrl, setRedactedFileUrl] = useState('')
  const [redactedCount, setRedactedCount] = useState(0)

  // Map PII Types to specific styling classes in CSS
  const getPiiClass = (type) => {
    switch (type) {
      case 'AADHAAR': return 'pii-highlight-aadhaar'
      case 'PAN': return 'pii-highlight-pan'
      case 'EMAIL_ADDRESS': return 'pii-highlight-email'
      case 'PHONE_NUMBER': return 'pii-highlight-phone'
      case 'UPI_ID': return 'pii-highlight-upi'
      case 'CREDIT_CARD': return 'pii-highlight-card'
      default: return 'pii-highlight-generic'
    }
  }

  // Split and wrap PII offsets in text to display highlights
  const renderHighlightedText = (text, entitiesList) => {
    if (!text) return <span className="text-slate-500 italic">No text extracted from file.</span>
    if (!entitiesList || entitiesList.length === 0) return text

    // Sort entities by starting character index ascending
    const sorted = [...entitiesList].sort((a, b) => a.start_char - b.start_char)
    const elements = []
    let lastIndex = 0

    sorted.forEach((entity, index) => {
      const start = entity.start_char
      const end = entity.end_char

      // Avoid overlapping boundaries
      if (start < lastIndex) return

      // Plain text preceding the PII
      if (start > lastIndex) {
        elements.push(text.slice(lastIndex, start))
      }

      // Wrapped PII element
      const piiVal = text.slice(start, end)
      const colorClass = getPiiClass(entity.entity_type)
      
      elements.push(
        <span
          key={`pii-${index}`}
          className={`pii-highlight ${colorClass}`}
          title={`${entity.entity_type} (Confidence: ${Math.round(entity.confidence * 100)}%)`}
        >
          {piiVal}
          <span className="text-[8px] uppercase tracking-wide bg-slate-900/60 px-1 ml-1 rounded font-extrabold text-white">
            {entity.entity_type.replace('_', ' ')}
          </span>
        </span>
      )
      lastIndex = end
    })

    // Append remaining tail text
    if (lastIndex < text.length) {
      elements.push(text.slice(lastIndex))
    }

    return elements
  }

  // Handle redaction trigger
  const handleRedaction = async () => {
    setRedactStatus('redacting')
    try {
      const res = await api.post(`/api/scan/${scan_id}/redact`, {
        redaction_char: redactChar,
        redact_all: redactAll,
        selected_types: selectedTypes.length > 0 ? selectedTypes : null
      })
      setRedactedFileUrl(res.data.redacted_file_url)
      setRedactedCount(res.data.pii_redacted_count)
      setRedactStatus('success')
    } catch (err) {
      console.error("Redaction execution failed", err)
      setRedactStatus('error')
    }
  }

  // Handle type selection toggles
  const toggleTypeSelection = (type) => {
    if (selectedTypes.includes(type)) {
      setSelectedTypes(selectedTypes.filter(t => t !== type))
    } else {
      setSelectedTypes([...selectedTypes, type])
    }
  }

  // Get list of unique PII types detected in this document
  const uniqueDetectedTypes = Array.from(new Set(entities.map(e => e.entity_type)))

  // Download official Compliance PDF Report
  const downloadReport = () => {
    window.open(`/api/scan/${scan_id}/report`, '_blank')
  }

  // Calculate Average Scan Confidence
  const averageConfidence = entities.length > 0
    ? Math.round((entities.reduce((acc, curr) => acc + curr.confidence, 0) / entities.length) * 100)
    : 100

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-6">
      {/* SCAN RESULTS HEADER */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 bg-slate-800/40 p-6 rounded-xl border border-slate-700/60 glass-panel">
        <div>
          <span className="text-xs font-semibold text-teal-400 uppercase tracking-widest">Assessment Metrics</span>
          <h2 className="text-xl font-bold text-white max-w-lg truncate">{filename}</h2>
          <p className="text-xs text-slate-400 mt-1">
            File Size: {(file_size / 1024).toFixed(1)} KB | Extension: <span className="uppercase">{file_type.replace('.', '')}</span>
          </p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={downloadReport}
            className="flex items-center gap-2 px-4 py-2 text-xs font-semibold text-slate-300 hover:text-white bg-slate-800 hover:bg-slate-750 border border-slate-700 rounded-lg transition-all"
          >
            <FileDown className="w-4 h-4 text-teal-400" />
            Compliance PDF
          </button>
          <button
            onClick={onReset}
            className="flex items-center gap-2 px-4 py-2 text-xs font-semibold text-white bg-teal-600 hover:bg-teal-500 rounded-lg transition-all shadow-md"
          >
            <RefreshCw className="w-4 h-4" />
            New Scan
          </button>
        </div>
      </div>

      {/* DOUBLE-PANE LAYOUT */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* LEFT PANEL: HIGHLIGHTED EXTRACTED TEXT */}
        <div className="lg:col-span-2 glass-panel border border-slate-700/50 rounded-xl p-6 flex flex-col h-[70vh]">
          <div className="flex items-center gap-2 border-b border-slate-800 pb-4 mb-4">
            <FileText className="w-5 h-5 text-teal-400" />
            <h3 className="font-bold text-white text-sm">Extracted Document Text</h3>
          </div>
          
          <div className="flex-1 overflow-y-auto bg-slate-950/40 border border-slate-900 rounded-lg p-5 font-sans text-sm leading-relaxed text-slate-300 whitespace-pre-wrap select-text">
            {renderHighlightedText(extracted_text, entities)}
          </div>
        </div>

        {/* RIGHT PANEL: AUDIT STATS & REDACTION ACTIONS */}
        <div className="space-y-6 lg:col-span-1">
          {/* STATS OVERVIEW CARD */}
          <div className="glass-panel border border-slate-700/50 rounded-xl p-6 space-y-4">
            <h4 className="font-bold text-white text-sm border-b border-slate-850 pb-2 flex items-center gap-1.5">
              <ShieldAlert className="w-4 h-4 text-orange-400" />
              Compliance Flag Stats
            </h4>
            
            <div className="grid grid-cols-2 gap-4">
              <div className="bg-slate-850/50 rounded-lg p-3 text-center border border-slate-800">
                <p className="text-[10px] uppercase font-semibold text-slate-400 tracking-wider">PII Counts</p>
                <h5 className="text-2xl font-extrabold text-white mt-1">{pii_count}</h5>
              </div>
              <div className="bg-slate-850/50 rounded-lg p-3 text-center border border-slate-800">
                <p className="text-[10px] uppercase font-semibold text-slate-400 tracking-wider">Avg Confidence</p>
                <h5 className="text-2xl font-extrabold text-white mt-1">{averageConfidence}%</h5>
              </div>
            </div>

            {/* List unique types detected */}
            {uniqueDetectedTypes.length > 0 && (
              <div className="space-y-1.5">
                <p className="text-[10px] uppercase font-semibold text-slate-400 tracking-wider">Categories Identified:</p>
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {uniqueDetectedTypes.map((type) => (
                    <span key={type} className="text-[9px] font-bold px-2 py-0.5 rounded bg-slate-800 text-teal-300 uppercase tracking-wide">
                      {type.replace('_', ' ')}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* REDACTION CONTROLS CARD */}
          <div className="glass-panel border border-slate-700/50 rounded-xl p-6 space-y-5">
            <h4 className="font-bold text-white text-sm border-b border-slate-850 pb-2 flex items-center gap-1.5">
              <FileCheck className="w-4 h-4 text-teal-400" />
              Anonymize & Redact File
            </h4>

            {pii_count === 0 ? (
              <p className="text-xs text-slate-400 text-center py-4">
                No sensitive entities flagged. Redaction not required.
              </p>
            ) : (
              <div className="space-y-4">
                {/* Mask Character */}
                <div className="flex justify-between items-center gap-2">
                  <label className="text-xs text-slate-300 font-medium">Masking Character</label>
                  <input
                    type="text"
                    maxLength={1}
                    value={redactChar}
                    onChange={(e) => setRedactChar(e.target.value)}
                    className="w-10 bg-slate-800 border border-slate-700 focus:border-teal-500 text-white font-bold text-center py-1 rounded outline-none text-sm"
                  />
                </div>

                {/* Mask Type */}
                <div className="space-y-2">
                  <label className="text-xs text-slate-300 font-medium block">Masking Rule</label>
                  <div className="flex gap-3">
                    <button
                      onClick={() => setRedactAll(true)}
                      className={`flex-1 py-1.5 rounded-lg text-xs font-semibold border transition-all ${
                        redactAll
                          ? 'bg-teal-600/20 text-teal-300 border-teal-500'
                          : 'bg-slate-800/40 text-slate-400 border-slate-800'
                      }`}
                    >
                      Token (e.g. [AADHAAR])
                    </button>
                    <button
                      onClick={() => setRedactAll(false)}
                      className={`flex-1 py-1.5 rounded-lg text-xs font-semibold border transition-all ${
                        !redactAll
                          ? 'bg-teal-600/20 text-teal-300 border-teal-500'
                          : 'bg-slate-800/40 text-slate-400 border-slate-800'
                      }`}
                    >
                      Partial (e.g. ****1234)
                    </button>
                  </div>
                </div>

                {/* Target Types Selection */}
                {uniqueDetectedTypes.length > 1 && (
                  <div className="space-y-2">
                    <label className="text-xs text-slate-300 font-medium block">Filter Target PII (Optional)</label>
                    <div className="max-h-24 overflow-y-auto border border-slate-800 rounded bg-slate-900/40 p-2 space-y-1.5">
                      {uniqueDetectedTypes.map((type) => (
                        <label key={type} className="flex items-center gap-2 text-[10px] text-slate-300 cursor-pointer select-none">
                          <input
                            type="checkbox"
                            checked={selectedTypes.includes(type)}
                            onChange={() => toggleTypeSelection(type)}
                            className="accent-teal-500 rounded"
                          />
                          <span>{type.replace('_', ' ')}</span>
                        </label>
                      ))}
                    </div>
                  </div>
                )}

                {/* Redact Action Button */}
                {redactStatus !== 'success' && (
                  <button
                    onClick={handleRedaction}
                    disabled={redactStatus === 'redacting'}
                    className="w-full py-2 bg-gradient-to-r from-teal-600 to-emerald-600 hover:from-teal-500 hover:to-emerald-500 text-white font-semibold rounded-lg shadow-md hover:shadow-lg transition-all text-xs flex justify-center items-center gap-2"
                  >
                    {redactStatus === 'redacting' ? (
                      <>
                        <RefreshCw className="w-3.5 h-3.5 animate-spin" />
                        Generating Masked File...
                      </>
                    ) : (
                      "Apply Redaction Rule"
                    )}
                  </button>
                )}

                {/* Success Redacted Download link */}
                {redactStatus === 'success' && (
                  <div className="bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 rounded-lg p-4 space-y-3">
                    <div className="flex items-center gap-2 text-xs font-bold">
                      <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
                      <span>{redactedCount} items redacted successfully!</span>
                    </div>
                    <a
                      href={redactedFileUrl}
                      className="w-full py-2 bg-emerald-600 hover:bg-emerald-500 text-white font-bold rounded-lg shadow-md hover:shadow-lg transition-all text-xs flex justify-center items-center gap-2"
                      download
                    >
                      <Download className="w-3.5 h-3.5" />
                      Download Redacted Version
                    </a>
                    <button
                      onClick={() => setRedactStatus('idle')}
                      className="w-full text-center text-[10px] text-slate-400 hover:text-white font-medium block pt-1.5"
                    >
                      Edit Masking Rules
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

      </div>
    </div>
  )
}

export default ScanResults
