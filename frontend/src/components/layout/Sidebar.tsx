import { Search, Lightbulb, FileText } from 'lucide-react'
import { PIPELINE_STEPS } from '../../types'
import { usePipelineStore } from '../../store/pipelineStore'
import type { StepStatus } from '../../types'

const LAYERS = [
  { key: 'eda', label: 'EDA Layer', icon: Search },
  { key: 'copilot', label: 'Decision Copilot', icon: Lightbulb },
  { key: 'report', label: 'Report', icon: FileText },
] as const

function StatusDot({ status }: { status: StepStatus }) {
  switch (status) {
    case 'running':
      return (
        <span className="relative flex h-2 w-2">
          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-bms-purple opacity-75" />
          <span className="relative inline-flex rounded-full h-2 w-2 bg-bms-purple" />
        </span>
      )
    case 'completed':
      return <span className="h-2 w-2 rounded-full bg-bms-mint-2" />
    case 'error':
      return <span className="h-2 w-2 rounded-full bg-bms-sienna-1" />
    default:
      return <span className="h-2 w-2 rounded-full bg-bms-gray" />
  }
}

// Pre-compute step numbers from PIPELINE_STEPS order
const STEP_NUMBERS: Record<string, number> = {}
PIPELINE_STEPS.forEach((step, idx) => {
  STEP_NUMBERS[step.id] = idx + 1
})

export default function Sidebar() {
  const steps = usePipelineStore((s) => s.steps)
  const activeStep = usePipelineStore((s) => s.activeStep)
  const setActiveStep = usePipelineStore((s) => s.setActiveStep)

  return (
    <aside className="fixed left-0 top-14 bottom-0 w-60 bg-white border-r border-bms-gray-light overflow-y-auto z-40">
      <nav className="py-5">
        {LAYERS.map((layer) => {
          const layerSteps = PIPELINE_STEPS.filter((s) => s.layer === layer.key)

          return (
            <div key={layer.key} className="mb-1">
              <div className="px-5 py-2 text-[10px] font-bold uppercase tracking-[0.1em] font-bms" style={{ color: layer.key === 'eda' ? '#BE2BBB' : layer.key === 'copilot' ? '#00B5CE' : '#3BB89E' }}>
                {layer.label}
              </div>

              {layerSteps.map((step) => {
                const stepNumber = STEP_NUMBERS[step.id]
                const state = steps[step.id]
                const isActive = activeStep === step.id
                const status = state?.status ?? 'pending'

                return (
                  <button
                    key={step.id}
                    onClick={() => setActiveStep(step.id)}
                    className={`group w-full flex items-center gap-3 px-4 py-2.5 text-[13px] transition-all duration-200 border-l-2 font-bms ${
                      isActive
                        ? 'border-bms-purple bg-bms-purple/5 text-bms-purple font-semibold'
                        : status === 'completed'
                        ? 'border-transparent text-bms-gray-dark hover:text-bms-mint-2 hover:bg-bms-gray-lightest'
                        : status === 'running'
                        ? 'border-transparent text-bms-purple bg-bms-purple/5'
                        : 'border-transparent text-bms-gray-dark hover:text-bms-gray-darkest hover:bg-bms-gray-lightest'
                    }`}
                  >
                    <span
                      className={`flex-shrink-0 w-5 h-5 rounded-full flex items-center justify-center text-[10px] font-bold ${
                        isActive
                          ? 'bg-bms-purple/10 text-bms-purple'
                          : 'bg-bms-gray-light text-bms-gray-dark group-hover:text-bms-gray-darkest'
                      }`}
                    >
                      {stepNumber}
                    </span>
                    <span className="flex-1 text-left truncate">{step.label}</span>
                    <StatusDot status={status} />
                  </button>
                )
              })}
            </div>
          )
        })}
      </nav>
    </aside>
  )
}
