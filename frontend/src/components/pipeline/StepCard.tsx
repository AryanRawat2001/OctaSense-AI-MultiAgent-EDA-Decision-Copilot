import { useState } from 'react'
import { PIPELINE_STEPS } from '../../types'
import { usePipelineStore } from '../../store/pipelineStore'
import { StatusBadge } from '../shared/StatusBadge'
import { AgentThinking } from './AgentThinking'
import { ChevronDown, ChevronUp } from 'lucide-react'

// Lazy-style imports for result components (will be created later)
// For now we use a simple placeholder that renders whatever is available.
import { ProfileResults } from '../results/ProfileResults'
import { EDAResults } from '../results/EDAResults'
import { InsightsResults } from '../results/InsightsResults'
import { AnomalyResults } from '../results/AnomalyResults'
import { FeatureResults } from '../results/FeatureResults'
import { RecommendResults } from '../results/RecommendResults'
import { BusinessResults } from '../results/BusinessResults'
import { ReportResults } from '../results/ReportResults'

const RESULT_COMPONENTS: Record<string, React.FC<{ results: any }>> = {
  data_profiler: ProfileResults,
  eda: EDAResults,
  insights: InsightsResults,
  anomaly_detection: AnomalyResults,
  feature_engineer: FeatureResults,
  model_recommender: RecommendResults,
  business_interpreter: BusinessResults,
  reporter: ReportResults,
}

interface StepCardProps {
  stepId: string
}

export function StepCard({ stepId }: StepCardProps) {
  const { steps } = usePipelineStore()
  const stepMeta = PIPELINE_STEPS.find((s) => s.id === stepId)
  const state = steps[stepId]
  const [reasoningOpen, setReasoningOpen] = useState(false)

  if (!stepMeta || !state) return null

  const stepIndex = PIPELINE_STEPS.findIndex((s) => s.id === stepId)
  const ResultComponent = RESULT_COMPONENTS[stepId]

  return (
    <div
      className={`bg-white border border-gray-200 rounded-lg overflow-hidden animate-fade-in transition-all duration-300 font-bms shadow-sm ${
        state.status === 'error'
          ? 'border-l-4 border-l-red-500 bg-red-50/30'
          : state.status === 'running'
          ? 'border-l-4 border-l-bms-purple'
          : state.status === 'completed'
          ? 'border-l-4 border-l-emerald-500'
          : ''
      }`}
    >
      <div className="p-6">
        {/* Header */}
        <div className="flex items-center justify-between mb-5">
          <div className="flex items-center gap-3">
            <span className="inline-flex items-center justify-center w-7 h-7 rounded-lg bg-bms-gray-light text-bms-gray-dark text-xs font-semibold">
              {stepIndex + 1}
            </span>
            <h2 className="text-2xl font-bold text-bms-gray-darkest">{stepMeta.label}</h2>
          </div>
          <StatusBadge status={state.status} />
        </div>

        {/* Running state */}
        {state.status === 'running' && (
          <AgentThinking text={state.reasoning} isActive />
        )}

        {/* Completed state */}
        {state.status === 'completed' && state.results && ResultComponent && (
          <>
            {state.reasoning && (
              <div className="mb-4">
                <button
                  onClick={() => setReasoningOpen(!reasoningOpen)}
                  className="flex items-center gap-1.5 text-sm text-bms-gray-dark hover:text-bms-gray-darkest transition-colors mb-2"
                >
                  {reasoningOpen ? (
                    <ChevronUp className="w-4 h-4" />
                  ) : (
                    <ChevronDown className="w-4 h-4" />
                  )}
                  {reasoningOpen ? 'Hide' : 'Show'} agent reasoning
                </button>
                {reasoningOpen && (
                  <AgentThinking text={state.reasoning} isActive={false} />
                )}
              </div>
            )}
            <div className="border-t border-gray-200 pt-5 mt-2">
              <ResultComponent results={state.results} />
            </div>
          </>
        )}

        {/* Error state */}
        {state.status === 'error' && (
          <div className="bg-red-50 rounded-lg p-4 text-red-600 border border-red-200">
            <p className="font-medium">An error occurred during this step.</p>
            {state.reasoning && (
              <pre className="mt-2 text-sm whitespace-pre-wrap opacity-80">
                {state.reasoning}
              </pre>
            )}
          </div>
        )}

        {/* Pending state */}
        {state.status === 'pending' && (
          <div className="flex items-center gap-3 py-2">
            <div className="flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-bms-gray animate-dot-1" />
              <span className="w-1.5 h-1.5 rounded-full bg-bms-gray animate-dot-2" />
              <span className="w-1.5 h-1.5 rounded-full bg-bms-gray animate-dot-3" />
            </div>
            <span className="text-bms-gray-dark text-sm">Waiting for previous steps to complete</span>
          </div>
        )}
      </div>
    </div>
  )
}
