export type TaskStatus = 'created' | 'processing' | 'completed' | 'failed'

export interface Resume {
  id: number
  title: string
  skills: string
  years_of_experience: number
  created_at: string
}

export interface ResumeCreate {
  title: string
  raw_text: string
}

export interface JobDescription {
  id: number
  title: string
  company: string
  parsed_json: {
    skills?: string[]
    min_years?: number
    responsibilities?: string[]
    requirements?: string[]
    [key: string]: unknown
  }
  created_at: string
}

export interface JobCreate {
  title: string
  company: string
  raw_text: string
}

export interface AnalysisTask {
  id: number
  resume_id: number
  job_id: number
  status: TaskStatus
  score: number | null
  result_json: {
    score?: number
    matched_skills?: string[]
    missing_skills?: string[]
    suggestions?: string[]
    [key: string]: unknown
  }
  error_message: string
  created_at: string
  updated_at: string
}

export interface QARequest {
  question: string
  top_k: number
}

export interface Citation {
  source_type?: string
  source_id?: number
  vector_id?: string
  score?: number
  [key: string]: unknown
}

export interface QAResponse {
  answer: string
  citations: Citation[]
}
