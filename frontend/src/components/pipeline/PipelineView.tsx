import { PIPELINE_STEPS } from '../../types'
import { usePipelineStore } from '../../store/pipelineStore'
import { usePipeline } from '../../hooks/usePipeline'
import { StepCard } from './StepCard'
import { LayerSummary } from './LayerSummary'
import { ChatPanel } from './ChatPanel'
import { Play, FileSpreadsheet, Rows3, Columns3 } from 'lucide-react'

export function PipelineView() {
  const { start } = usePipeline()
  const { steps, currentStep, activeStep, setActiveStep, pipelineComplete, uploadData, filename } =
    usePipelineStore()

  const hasStarted = currentStep !== null || pipelineComplete
  const viewingStep = activeStep || currentStep || PIPELINE_STEPS[0].id

  if (!hasStarted) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] gap-8 font-bms">
        <div className="relative p-8 rounded-lg text-center max-w-lg w-full bg-white border border-gray-200 shadow-md animate-fade-in-up bms-rule-top">
          <div className="mb-6">
            <div className="w-16 h-16 mx-auto mb-4 flex items-center justify-center animate-float">
              <img src="/bmslogo.png" alt="BMS Logo" className="w-12 h-12" />
            </div>
            <h2 className="text-2xl font-bold text-bms-gray-darkest mb-2">
              Ready to Analyze
            </h2>
            <p className="text-bms-gray-dark text-sm leading-relaxed">
              8 specialized AI agents will profile, explore, detect anomalies,
              engineer features, recommend models, and generate a full report.
            </p>
          </div>

          {/* Dataset info */}
          {uploadData && (
            <div className="flex items-center justify-center gap-6 mb-6 text-sm text-bms-gray-dark bg-bms-gray-lightest rounded-lg px-4 py-3 border border-gray-200 animate-fade-in-up delay-100">
              <div className="flex items-center gap-1.5">
                <FileSpreadsheet className="w-4 h-4 text-bms-purple" />
                <span className="font-medium text-bms-gray-darkest">{filename}</span>
              </div>
              <div className="w-px h-4 bg-gray-300" />
              <div className="flex items-center gap-1.5">
                <Rows3 className="w-4 h-4 text-bms-gray" />
                <span>{uploadData.rows.toLocaleString()} rows</span>
              </div>
              <div className="w-px h-4 bg-gray-300" />
              <div className="flex items-center gap-1.5">
                <Columns3 className="w-4 h-4 text-bms-gray" />
                <span>{uploadData.columns} columns</span>
              </div>
            </div>
          )}

          <button
            onClick={() => start()}
            className="inline-flex items-center gap-2 px-8 py-3.5 text-white text-lg font-semibold rounded-lg shadow-lg shadow-purple-300/25 hover:shadow-purple-400/40 hover:scale-[1.02] active:scale-[0.98] transition-all duration-200 cursor-pointer"
            style={{ background: 'linear-gradient(135deg, #BE2BBB, #8C1D82)' }}
          >
            <Play className="w-5 h-5" />
            Start Analysis
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="flex flex-col gap-6 font-bms">
      {/* Horizontal stepper */}
      <div className="bg-white rounded-lg border border-gray-200 px-6 py-5 shadow-sm bms-rule-top" style={{ borderTop: 'none' }}>
        <div className="flex items-start justify-between">
          {PIPELINE_STEPS.map((step, idx) => {
            const state = steps[step.id]
            const status = state?.status || 'pending'
            const isViewing = viewingStep === step.id
            const isLast = idx === PIPELINE_STEPS.length - 1

            // Dot colors
            const dotColor =
              status === 'completed'
                ? 'bg-emerald-500 text-white'
                : status === 'running'
                ? 'bg-bms-purple text-white ring-4 ring-purple-200'
                : status === 'error'
                ? 'bg-red-500 text-white'
                : 'bg-bms-gray-light text-bms-gray-dark'

            // Line color
            const lineColor =
              status === 'completed' ? 'bg-emerald-500' : 'bg-gray-200'

            return (
              <div key={step.id} className="flex items-start flex-1 min-w-0">
                <button
                  onClick={() => setActiveStep(step.id)}
                  aria-label={`View ${step.label} step`}
                  className="flex flex-col items-center gap-2 group cursor-pointer"
                >
                  {/* Dot */}
                  <div
                    className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold transition-all duration-300 shrink-0 ${dotColor} ${
                      isViewing ? 'scale-110 shadow-md' : 'group-hover:scale-105'
                    } ${status === 'running' ? 'animate-glow-pulse' : ''}`}
                  >
                    {idx + 1}
                  </div>
                  {/* Label */}
                  <span
                    className={`text-[11px] leading-tight text-center max-w-[80px] transition-colors ${
                      isViewing || status === 'running'
                        ? 'font-bold text-bms-gray-darkest'
                        : status === 'completed'
                        ? 'font-medium text-bms-gray-dark'
                        : 'text-bms-gray'
                    }`}
                  >
                    {step.label}
                  </span>
                </button>
                {/* Connector line */}
                {!isLast && (
                  <div className="flex-1 mt-4 mx-1">
                    <div className={`h-0.5 w-full rounded ${lineColor}`} />
                  </div>
                )}
              </div>
            )
          })}
        </div>
      </div>

      {/* Live layer summary dashboard */}
      <LayerSummary />

      {/* Live progress banner when viewing a different step than running */}
      {currentStep && viewingStep !== currentStep && !pipelineComplete && (
        <button
          onClick={() => setActiveStep(currentStep)}
          className="flex items-center gap-3 px-4 py-3 bg-bms-purple/5 border border-bms-purple/20 rounded-lg cursor-pointer hover:bg-bms-purple/10 transition-colors"
        >
          <span className="relative flex h-2.5 w-2.5">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-bms-purple opacity-75" />
            <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-bms-purple" />
          </span>
          <span className="text-sm text-bms-gray-dark">
            <span className="font-semibold text-bms-purple">
              {PIPELINE_STEPS.find(s => s.id === currentStep)?.label}
            </span>
            {' '}is running — click to view live progress
          </span>
          <span className="ml-auto text-xs text-bms-gray">
            {Object.values(steps).filter(s => s.status === 'completed').length}/{PIPELINE_STEPS.length} complete
          </span>
        </button>
      )}

      {/* Active step detail */}
      <StepCard stepId={viewingStep} />

      {/* Chat panel — appears after 4+ agents complete */}
      <ChatPanel />
    </div>
  )
}
