import React, { useState, useRef } from 'react'
import api from '../utils/api'
import { Upload, File, AlertCircle, Loader, ShieldCheck, ShieldAlert } from 'lucide-react'

const FileUpload = ({ onScanSuccess }) => {
  const [dragActive, setDragActive] = useState(false)
  const [file, setFile] = useState(null)
  const [status, setStatus] = useState('idle') // idle, uploading, processing, success, error
  const [progressMsg, setProgressMsg] = useState('')
  const [errorMsg, setErrorMsg] = useState('')
  const fileInputRef = useRef(null)

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true)
    } else if (e.type === "dragleave") {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      processFile(e.dataTransfer.files[0])
    }
  }

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      processFile(e.target.files[0])
    }
  }

  const processFile = (selectedFile) => {
    // Validate file type
    const allowedExtensions = ['.txt', '.csv', '.xlsx', '.xls', '.docx', '.pdf', '.png', '.jpg', '.jpeg', '.webp']
    const ext = selectedFile.name.substring(selectedFile.name.lastIndexOf('.')).toLowerCase()
    
    if (!allowedExtensions.includes(ext)) {
      setErrorMsg(`Unsupported file type '${ext}'. Please upload a valid document or image.`)
      setStatus('error')
      return
    }

    setFile(selectedFile)
    uploadAndScan(selectedFile)
  }

  const uploadAndScan = async (selectedFile) => {
    setStatus('uploading')
    setProgressMsg('Uploading file to server...')
    setErrorMsg('')

    const formData = new FormData()
    formData.append('file', selectedFile)

    // Dynamic timer to simulate realistic parsing/OCR progress updates
    let progressTimer = setTimeout(() => {
      setProgressMsg('Extracting text contents...')
    }, 1500)

    let ocrTimer = setTimeout(() => {
      setProgressMsg('Document has minimal text. Running Tesseract OCR (this may take up to 30 seconds for scanned pages)...')
    }, 4000)

    let analysisTimer = setTimeout(() => {
      setProgressMsg('Analyzing text for government-issued assets...')
    }, 12000)

    try {
      const res = await api.post('/api/scan/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })
      
      clearTimeout(progressTimer)
      clearTimeout(ocrTimer)
      clearTimeout(analysisTimer)

      setStatus('success')
      setProgressMsg('Scan complete! Loading results.')
      
      // Delay slightly for visual comfort
      setTimeout(() => {
        onScanSuccess(res.data)
      }, 1000)

    } catch (err) {
      clearTimeout(progressTimer)
      clearTimeout(ocrTimer)
      clearTimeout(analysisTimer)
      
      console.error("Scan file failed", err)
      setErrorMsg(err.response?.data?.detail || "Scan request failed. Verify backend services are active.")
      setStatus('error')
    }
  }

  const triggerInputClick = () => {
    fileInputRef.current.click()
  }

  const resetUploader = () => {
    setFile(null)
    setStatus('idle')
    setProgressMsg('')
    setErrorMsg('')
  }

  return (
    <div className="max-w-3xl w-full mx-auto">
      <div 
        onDragEnter={handleDrag}
        onDragOver={handleDrag}
        onDragLeave={handleDrag}
        onDrop={handleDrop}
        className={`glass-card rounded-2xl p-10 shadow-xl border-2 border-dashed transition-all duration-300 relative ${
          dragActive 
            ? 'border-teal-400 bg-teal-500/5 scale-[1.01]' 
            : 'border-slate-700 hover:border-slate-600 bg-slate-800/10'
        }`}
      >
        {status === 'idle' && (
          <div className="flex flex-col items-center text-center py-8">
            <div className="p-4 bg-teal-500/10 text-teal-400 rounded-full mb-4">
              <Upload className="w-10 h-10" />
            </div>
            <h3 className="text-lg font-bold text-white mb-2">Scan Documents for PII</h3>
            <p className="text-sm text-slate-400 max-w-md mb-6">
              Drag & drop files or click to browse. Supports PDF, DOCX, XLSX, CSV, TXT, and scanned image assets.
            </p>
            <input
              type="file"
              ref={fileInputRef}
              onChange={handleFileChange}
              className="hidden"
              accept=".pdf,.docx,.xlsx,.xls,.csv,.txt,.png,.jpg,.jpeg,.webp"
            />
            <button
              onClick={triggerInputClick}
              className="px-6 py-2.5 bg-gradient-to-r from-teal-600 to-emerald-600 hover:from-teal-500 hover:to-emerald-500 text-white font-semibold rounded-lg shadow-md hover:shadow-lg transition-all text-sm"
            >
              Choose File
            </button>
          </div>
        )}

        {(status === 'uploading' || status === 'processing') && (
          <div className="flex flex-col items-center text-center py-8">
            <Loader className="w-12 h-12 text-teal-400 animate-spin mb-6" />
            <h3 className="text-lg font-bold text-white mb-2">Processing Document</h3>
            <p className="text-sm text-teal-300 font-medium animate-pulse-slow max-w-md">
              {progressMsg}
            </p>
            {file && (
              <span className="text-xs text-slate-500 mt-4 font-mono block">
                {file.name} ({(file.size / 1024).toFixed(1)} KB)
              </span>
            )}
          </div>
        )}

        {status === 'success' && (
          <div className="flex flex-col items-center text-center py-8">
            <div className="p-4 bg-emerald-500/10 text-emerald-400 rounded-full mb-4">
              <ShieldCheck className="w-10 h-10" />
            </div>
            <h3 className="text-lg font-bold text-white mb-1">Scan Complete</h3>
            <p className="text-sm text-slate-400">
              PII identification logs created.
            </p>
          </div>
        )}

        {status === 'error' && (
          <div className="flex flex-col items-center text-center py-8">
            <div className="p-4 bg-red-500/10 text-red-400 rounded-full mb-4">
              <ShieldAlert className="w-10 h-10" />
            </div>
            <h3 className="text-lg font-bold text-white mb-2">Operation Failed</h3>
            <p className="text-sm text-red-300 max-w-md mb-6">{errorMsg}</p>
            <div className="flex gap-4">
              <button
                onClick={resetUploader}
                className="px-5 py-2 bg-slate-800 hover:bg-slate-700 text-white border border-slate-700 font-medium rounded-lg text-sm transition-all"
              >
                Clear File
              </button>
              <button
                onClick={() => uploadAndScan(file)}
                className="px-5 py-2 bg-teal-600 hover:bg-teal-500 text-white font-medium rounded-lg text-sm transition-all"
              >
                Retry Scan
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default FileUpload
