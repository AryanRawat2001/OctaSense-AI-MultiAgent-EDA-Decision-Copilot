import { create } from 'zustand'
import { StepState, StepStatus, StepResults, UploadResponse, PIPELINE_STEPS, StepId } from '../types'

interface PipelineStore {
  // Session
  sessionId: string | null
  filename: string | null
  uploadData: UploadResponse | null

  // Pipeline
  steps: Record<string, StepState>
  currentStep: string | null
  activeStep: string | null  // which step the user is viewing
  pipelineComplete: boolean

  // Actions
  setSession: (data: UploadResponse) => void
  setStepStatus: (step: string, status: StepStatus) => void
  appendReasoning: (step: string, text: string) => void
  setStepResults: (step: string, results: StepResults) => void
  setCurrentStep: (step: string | null) => void
  setActiveStep: (step: string) => void
  setPipelineComplete: () => void
  reset: () => void
}

const initialSteps: Record<string, StepState> = {}
for (const step of PIPELINE_STEPS) {
  initialSteps[step.id] = { status: 'pending', reasoning: '', results: null }
}

export const usePipelineStore = create<PipelineStore>((set) => ({
  sessionId: null,
  filename: null,
  uploadData: null,
  steps: { ...initialSteps },
  currentStep: null,
  activeStep: null,
  pipelineComplete: false,

  setSession: (data) => set({
    sessionId: data.session_id,
    filename: data.filename,
    uploadData: data,
    steps: { ...initialSteps },
    currentStep: null,
    activeStep: null,
    pipelineComplete: false,
  }),

  setStepStatus: (step, status) => set((state) => ({
    steps: {
      ...state.steps,
      [step]: { ...state.steps[step], status },
    },
  })),

  appendReasoning: (step, text) => set((state) => {
    const current = state.steps[step]?.reasoning || ''
    // Cap at 50K chars to prevent memory issues
    const updated = current.length > 50000 ? current.slice(-40000) + text : current + text
    return {
      steps: {
        ...state.steps,
        [step]: { ...state.steps[step], reasoning: updated },
      },
    }
  }),

  setStepResults: (step, results) => set((state) => ({
    steps: {
      ...state.steps,
      [step]: { ...state.steps[step], results },
    },
  })),

  setCurrentStep: (step) => set({ currentStep: step }),

  setActiveStep: (step) => set({ activeStep: step }),

  setPipelineComplete: () => set({ pipelineComplete: true }),

  reset: () => set({
    sessionId: null,
    filename: null,
    uploadData: null,
    steps: { ...initialSteps },
    currentStep: null,
    activeStep: null,
    pipelineComplete: false,
  }),
}))
