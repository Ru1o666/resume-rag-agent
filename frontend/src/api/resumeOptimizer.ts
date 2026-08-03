import { apiClient } from './client'
import type {
  AnalysisTask,
  JobCreate,
  JobDescription,
  QARequest,
  QAResponse,
  Resume,
  ResumeCreate
} from '../types/domain'

export async function getHealth() {
  const { data } = await apiClient.get<{ status: string }>('/health')
  return data
}

export async function listResumes() {
  const { data } = await apiClient.get<Resume[]>('/resumes')
  return data
}

export async function createResume(payload: ResumeCreate) {
  const { data } = await apiClient.post<Resume>('/resumes', payload)
  return data
}

export async function listJobs() {
  const { data } = await apiClient.get<JobDescription[]>('/jobs')
  return data
}

export async function createJob(payload: JobCreate) {
  const { data } = await apiClient.post<JobDescription>('/jobs', payload)
  return data
}

export async function listTasks() {
  const { data } = await apiClient.get<AnalysisTask[]>('/tasks')
  return data
}

export async function createTask(resumeId: number, jobId: number) {
  const { data } = await apiClient.post<AnalysisTask>('/tasks', {
    resume_id: resumeId,
    job_id: jobId
  })
  return data
}

export async function getTask(taskId: number) {
  const { data } = await apiClient.get<AnalysisTask>(`/tasks/${taskId}`)
  return data
}

export async function askQuestion(payload: QARequest) {
  const { data } = await apiClient.post<QAResponse>('/qa', payload)
  return data
}
