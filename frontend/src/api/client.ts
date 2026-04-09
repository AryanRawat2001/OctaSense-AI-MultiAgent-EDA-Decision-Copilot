import axios from 'axios'
import { DatasetInfo, UploadResponse } from '../types'

const api = axios.create({
  baseURL: '/api',
})

export async function uploadFile(file: File): Promise<UploadResponse> {
  const form = new FormData()
  form.append('file', file)
  const { data } = await api.post<UploadResponse>('/upload', form)
  return data
}

export async function listDatasets(): Promise<DatasetInfo[]> {
  const { data } = await api.get<DatasetInfo[]>('/datasets')
  return data
}

export async function loadDataset(filename: string): Promise<UploadResponse> {
  const { data } = await api.post<UploadResponse>(`/datasets/${filename}/load`)
  return data
}

export async function startPipeline(sessionId: string, targetColumn?: string) {
  const { data } = await api.post('/pipeline/start', {
    session_id: sessionId,
    target_column: targetColumn || null,
  })
  return data
}

export async function getPipelineStatus(sessionId: string) {
  const { data } = await api.get(`/pipeline/status/${sessionId}`)
  return data
}

export async function getStepResults(sessionId: string, step: string) {
  const { data } = await api.get(`/pipeline/results/${sessionId}/${step}`)
  return data
}

export async function sendChatMessage(sessionId: string, message: string): Promise<string> {
  const { data } = await api.post<{ reply: string }>('/chat', {
    session_id: sessionId,
    message,
  })
  return data.reply
}
