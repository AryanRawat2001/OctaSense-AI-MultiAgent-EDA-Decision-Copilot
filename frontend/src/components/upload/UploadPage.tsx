import { useState, useEffect, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { useDropzone } from 'react-dropzone'
import { uploadFile, listDatasets, loadDataset } from '../../api/client'
import { usePipelineStore } from '../../store/pipelineStore'
import { DatasetInfo } from '../../types'
import { Upload, ArrowRight, BarChart3, Brain, Shield, Wrench, Cpu, Briefcase, FileText, Database } from 'lucide-react'

const AGENTS = [
  { icon: Database, label: 'Data Profiler', color: '#BE2BBB' },
  { icon: BarChart3, label: 'EDA', color: '#8B5CF6' },
  { icon: Brain, label: 'Insights', color: '#F59E0B' },
  { icon: Shield, label: 'Anomaly Detection', color: '#EF4444' },
  { icon: Wrench, label: 'Feature Engineering', color: '#00B5CE' },
  { icon: Cpu, label: 'Model Selection', color: '#6366F1' },
  { icon: Briefcase, label: 'Business Copilot', color: '#D97B5A' },
  { icon: FileText, label: 'Report Generator', color: '#3BB89E' },
]

export default function UploadPage() {
  const navigate = useNavigate()
  const setSession = usePipelineStore((s) => s.setSession)
  const [datasets, setDatasets] = useState<DatasetInfo[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    listDatasets().then(setDatasets).catch(() => {})
  }, [])

  const onDrop = useCallback(
    async (acceptedFiles: File[]) => {
      if (acceptedFiles.length === 0) return
      setLoading(true)
      setError(null)
      try {
        const result = await uploadFile(acceptedFiles[0])
        setSession(result)
        navigate('/pipeline')
      } catch (err: unknown) {
        setError(err instanceof Error ? err.message : 'Upload failed')
      } finally {
        setLoading(false)
      }
    },
    [navigate, setSession]
  )

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'text/csv': ['.csv'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
    },
    multiple: false,
  })

  const handleLoadDataset = async (filename: string) => {
    setLoading(true)
    setError(null)
    try {
      const result = await loadDataset(filename)
      setSession(result)
      navigate('/pipeline')
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to load dataset')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen font-bms relative overflow-hidden animate-gradient-bg">
      {/* Decorative background elements */}
      <div className="absolute top-0 right-0 w-[500px] h-[500px] rounded-full opacity-[0.06]" style={{ background: 'radial-gradient(circle, #BE2BBB 0%, transparent 70%)' }} />
      <div className="absolute bottom-0 left-0 w-[400px] h-[400px] rounded-full opacity-[0.05]" style={{ background: 'radial-gradient(circle, #00B5CE 0%, transparent 70%)' }} />
      <div className="absolute top-1/3 left-1/4 w-[300px] h-[300px] rounded-full opacity-[0.03]" style={{ background: 'radial-gradient(circle, #3BB89E 0%, transparent 70%)' }} />

      <div className="relative max-w-5xl mx-auto px-6 py-16">

        {/* ═══ Hero Section ═══ */}
        <div className="text-center mb-12 animate-fade-in-up">
          <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-purple-50 border border-purple-200 mb-6">
            <img src="/bmslogo.png" alt="BMS" className="w-5 h-5" />
            <span className="text-xs font-semibold text-bms-purple">Bristol Myers Squibb</span>
          </div>

          <h1 className="text-7xl font-bold mb-5 tracking-tight leading-none">
            <span className="bg-gradient-to-r from-bms-purple via-purple-500 to-bms-aqua-1 bg-clip-text text-transparent">
              OctaSense AI
            </span>
          </h1>

          <p className="text-xl text-bms-gray-dark max-w-lg mx-auto leading-relaxed mb-2">
            Upload any dataset. Get a complete data science analysis in minutes.
          </p>
          <p className="text-sm text-bms-gray max-w-md mx-auto">
            Powered by 8 specialized AI agents working together
          </p>
        </div>

        {/* ═══ Agent Pipeline Visual ═══ */}
        <div className="mb-14 animate-fade-in-up" style={{ animationDelay: '100ms' }}>
          <div className="flex items-center justify-center gap-1 flex-wrap">
            {AGENTS.map((agent, i) => {
              const Icon = agent.icon
              return (
                <div key={i} className="flex items-center">
                  <div className={`flex flex-col items-center gap-1.5 px-2 py-2 rounded-lg hover:bg-white/80 transition-colors cursor-default group animate-reveal-${i + 1}`}>
                    <div
                      className="w-9 h-9 rounded-lg flex items-center justify-center shadow-sm group-hover:scale-110 transition-transform"
                      style={{ background: `${agent.color}15`, border: `1px solid ${agent.color}30` }}
                    >
                      <Icon className="w-4 h-4" style={{ color: agent.color }} />
                    </div>
                    <span className="text-[9px] font-medium text-bms-gray-dark leading-tight text-center max-w-[70px]">
                      {agent.label}
                    </span>
                  </div>
                  {i < AGENTS.length - 1 && (
                    <div className="w-4 h-px mx-0.5" style={{ background: `linear-gradient(90deg, ${agent.color}40, ${AGENTS[i+1].color}40)` }} />
                  )}
                </div>
              )
            })}
          </div>
        </div>

        {/* ═══ Main Content: Upload + Datasets side by side ═══ */}
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-8 mb-12">

          {/* Upload Area — takes 2 cols */}
          <div className="lg:col-span-2 animate-fade-in-up" style={{ animationDelay: '200ms' }}>
            <div
              {...getRootProps()}
              className={`relative rounded-xl p-10 text-center cursor-pointer transition-all duration-300 h-full flex flex-col items-center justify-center ${
                isDragActive
                  ? 'border-2 border-bms-purple bg-purple-50 shadow-xl shadow-purple-200/40 scale-[1.02]'
                  : 'animate-breathe-border-dashed bg-white hover:shadow-xl hover:shadow-purple-100/30'
              }`}
            >
              <input {...getInputProps()} />
              <div
                className={`w-16 h-16 rounded-2xl flex items-center justify-center mb-5 transition-all duration-300 ${
                  isDragActive
                    ? 'bg-bms-purple text-white scale-110'
                    : 'bg-gradient-to-br from-purple-50 to-blue-50 text-bms-purple'
                }`}
              >
                <Upload className="w-7 h-7" strokeWidth={1.5} />
              </div>
              {isDragActive ? (
                <p className="text-bms-purple font-semibold">Drop your file here...</p>
              ) : (
                <>
                  <p className="text-bms-gray-darkest font-semibold mb-1">Upload your dataset</p>
                  <p className="text-sm text-bms-gray mb-5">CSV or Excel, up to 50MB</p>
                  <button
                    type="button"
                    className="px-6 py-2.5 text-white rounded-lg text-sm font-semibold transition-all duration-200 shadow-md hover:shadow-lg hover:scale-[1.02] active:scale-[0.98] cursor-pointer"
                    style={{ background: 'linear-gradient(135deg, #BE2BBB, #8B5CF6)' }}
                  >
                    Browse files
                  </button>
                </>
              )}
            </div>
          </div>

          {/* Sample Datasets — takes 3 cols */}
          <div className="lg:col-span-3">
            <div className="flex items-center gap-2 mb-4">
              <div className="h-px flex-1 bg-gradient-to-r from-transparent to-gray-200" />
              <span className="text-xs font-semibold text-bms-gray uppercase tracking-wider">Or try a sample dataset</span>
              <div className="h-px flex-1 bg-gradient-to-l from-transparent to-gray-200" />
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {datasets.map((ds, idx) => (
                <button
                  key={ds.filename}
                  onClick={() => handleLoadDataset(ds.filename)}
                  disabled={loading}
                  style={{ animationDelay: `${300 + idx * 80}ms` }}
                  className="animate-fade-in-up group text-left bg-white rounded-xl border border-gray-200 p-4 cursor-pointer card-lift hover:border-bms-purple/30 disabled:opacity-50"
                >
                  <div className="flex items-start justify-between mb-2">
                    <h3 className="font-bold text-bms-gray-darkest text-sm">{ds.name}</h3>
                    <ArrowRight className="w-4 h-4 text-gray-300 group-hover:text-bms-purple group-hover:translate-x-0.5 transition-all duration-200 flex-shrink-0 mt-0.5" />
                  </div>
                  <p className="text-[11px] text-bms-gray-dark mb-3 leading-relaxed line-clamp-2">
                    {ds.description}
                  </p>
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-purple-50 text-bms-purple border border-purple-100">
                      {ds.type}
                    </span>
                    <span className="text-[10px] text-bms-gray">
                      {ds.rows.toLocaleString()} rows
                    </span>
                  </div>
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* ═══ Loading / Error ═══ */}
        {loading && (
          <div className="flex items-center justify-center gap-3 py-4">
            <div className="w-5 h-5 border-2 border-bms-purple border-t-transparent rounded-full animate-spin" />
            <span className="text-sm font-medium text-bms-gray-dark">Loading dataset...</span>
          </div>
        )}

        {error && (
          <div className="max-w-md mx-auto mt-4 p-3 rounded-lg bg-red-50 border border-red-200">
            <p className="text-red-600 text-sm text-center">{error}</p>
          </div>
        )}

        {/* ═══ Bottom Features Strip ═══ */}
        <div className="flex items-center justify-center gap-8 text-xs text-bms-gray pt-4 border-t border-gray-100">
          <span className="flex items-center gap-1.5">
            <BarChart3 className="w-3.5 h-3.5" />
            Interactive Charts
          </span>
          <span className="flex items-center gap-1.5">
            <Brain className="w-3.5 h-3.5" />
            AI-Powered Insights
          </span>
          <span className="flex items-center gap-1.5">
            <FileText className="w-3.5 h-3.5" />
            Excel Report
          </span>
          <span className="flex items-center gap-1.5">
            <Briefcase className="w-3.5 h-3.5" />
            Business Recommendations
          </span>
        </div>
      </div>
    </div>
  )
}
