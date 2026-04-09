import { useCallback } from 'react'
import { usePipelineStore } from '../store/pipelineStore'
import { startPipeline } from '../api/client'
import { useSSE } from './useSSE'

export function usePipeline() {
  const { sessionId } = usePipelineStore()

  // Connect SSE
  useSSE(sessionId)

  const start = useCallback(async (targetColumn?: string) => {
    if (!sessionId) return
    await startPipeline(sessionId, targetColumn)
  }, [sessionId])

  return { start }
}
