const MAX_RETRIES = 5
const BASE_DELAY = 3000

export function createSSEConnection(
  sessionId: string,
  handlers: {
    onReasoning: (agent: string, text: string) => void
    onToolResult: (agent: string, tool: string, output: string) => void
    onStepStarted: (step: string) => void
    onStepComplete: (step: string) => void
    onStepError: (step: string, error: string) => void
    onPipelineComplete: () => void
  },
  retryCount = 0,
) {
  const source = new EventSource(`/api/stream/${sessionId}`)

  source.addEventListener('reasoning', (e) => {
    const data = JSON.parse(e.data)
    handlers.onReasoning(data.agent, data.text)
  })

  source.addEventListener('tool_result', (e) => {
    const data = JSON.parse(e.data)
    handlers.onToolResult(data.agent, data.tool, data.output)
  })

  source.addEventListener('step_started', (e) => {
    const data = JSON.parse(e.data)
    handlers.onStepStarted(data.step)
  })

  source.addEventListener('step_complete', (e) => {
    const data = JSON.parse(e.data)
    handlers.onStepComplete(data.step)
  })

  source.addEventListener('step_error', (e) => {
    const data = JSON.parse(e.data)
    handlers.onStepError(data.step, data.error)
  })

  source.addEventListener('pipeline_complete', () => {
    handlers.onPipelineComplete()
    source.close()
  })

  source.onerror = () => {
    source.close()
    if (retryCount < MAX_RETRIES) {
      const delay = BASE_DELAY * Math.pow(2, retryCount)
      setTimeout(() => {
        createSSEConnection(sessionId, handlers, retryCount + 1)
      }, delay)
    }
  }

  return source
}
