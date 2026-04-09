import { useNavigate } from 'react-router-dom'
import { RotateCcw } from 'lucide-react'
import { usePipelineStore } from '../../store/pipelineStore'

export default function Header() {
  const navigate = useNavigate()
  const filename = usePipelineStore((s) => s.filename)
  const reset = usePipelineStore((s) => s.reset)

  const handleNewAnalysis = () => {
    reset()
    navigate('/')
  }

  return (
    <header className="fixed top-0 left-0 right-0 h-14 bg-white/90 backdrop-blur-md border-b border-bms-gray-light flex items-center justify-between px-6 z-50">
      <div className="flex items-center gap-4">
        <div className="flex items-center gap-1.5">
          <img src="/bmslogo.png" alt="BMS Logo" className="w-6 h-6" />
          <span className="text-[13px] font-semibold text-bms-gray-darkest font-bms">Bristol Myers Squibb</span>
        </div>
        <div className="w-px h-5 bg-bms-gray" />
        <span className="text-[15px] font-bold tracking-tight text-bms-purple font-bms">
          OctaSense AI
        </span>
      </div>

      <div>
        {filename ? (
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-bms-gray-lightest border border-bms-gray-light text-xs font-medium text-bms-gray-dark">
            <span className="w-1.5 h-1.5 rounded-full bg-bms-mint-2" />
            {filename}
          </span>
        ) : (
          <span className="text-xs text-bms-gray">No dataset loaded</span>
        )}
      </div>

      <button
        onClick={handleNewAnalysis}
        className="flex items-center gap-1.5 px-3 py-1.5 text-sm rounded-lg border border-bms-gray text-bms-gray-dark hover:text-bms-purple hover:border-bms-purple hover:bg-bms-purple/5 transition-all duration-150 font-bms"
      >
        <RotateCcw className="w-3.5 h-3.5" />
        New Analysis
      </button>
    </header>
  )
}
