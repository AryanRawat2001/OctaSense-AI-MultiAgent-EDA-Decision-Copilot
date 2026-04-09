import { useEffect, useRef } from 'react'
import { createSSEConnection } from '../api/sse'
import { usePipelineStore } from '../store/pipelineStore'
import { getStepResults } from '../api/client'

export function useSSE(sessionId: string | null) {
  const sourceRef = useRef<EventSource | null>(null)
  const {
    appendReasoning,
    setStepStatus,
    setStepResults,
    setCurrentStep,
    setActiveStep,
    setPipelineComplete,
  } = usePipelineStore()

  useEffect(() => {
    if (!sessionId) return

    const source = createSSEConnection(sessionId, {
      onReasoning: (agent, text) => {
        appendReasoning(agent, text)
      },
      onToolResult: (_agent, _tool, _output) => {
        // Tool results are part of the reasoning flow
      },
      onStepStarted: (step) => {
        setStepStatus(step, 'running')
        setCurrentStep(step)
        // Only auto-switch to new step if user is viewing a pending step
        // or the previously running step (not reviewing completed results)
        const state = usePipelineStore.getState()
        const currentlyViewing = state.activeStep
        const viewingStatus = currentlyViewing ? state.steps[currentlyViewing]?.status : null
        if (!currentlyViewing || viewingStatus === 'pending' || viewingStatus === 'running') {
          setActiveStep(step)
        }
      },
      onStepComplete: async (step) => {
        setStepStatus(step, 'completed')
        // Fetch full results
        try {
          const result = await getStepResults(sessionId, step)
          setStepResults(step, result.results)
        } catch {
          // Results will be available on next poll
        }
      },
      onStepError: (step, _error) => {
        setStepStatus(step, 'error')
      },
      onPipelineComplete: () => {
        setPipelineComplete()
        setCurrentStep(null)
      },
    })

    sourceRef.current = source

    return () => {
      source.close()
      sourceRef.current = null
    }
  }, [sessionId])
}
