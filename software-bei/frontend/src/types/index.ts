export interface User {
  id: string
  username: string
  role: 'admin' | 'teacher' | 'student'
  email: string
  studentId: string
  phone?: string
  gender?: string
  bio?: string
  createdAt?: string
}

export interface Submission {
  id: number
  fileName: string
  projectId: number | null
  studentName: string
  uploadTime: string
  status?: string
  statusType?: string
  evaluated?: boolean
  totalScore?: number | null
  sourceType?: string
  gitUrl?: string
}

export interface Evaluation {
  code_quality: number
  doc_standard: number
  func_achieve: number
  logic_design?: number
  innovation?: number
  total_score: number
  feedback: string
  vulnerabilities: Vulnerability[]
  teacher_score?: number
  teacher_innovation?: number
  teacher_teamwork?: number
  teacher_completeness?: number
  teacher_comment?: string
  ai_score?: number
  ai_factors?: [string, number][]
  complexity?: number
  ai_enabled?: boolean
}

export interface Vulnerability {
  location: string
  type: string
  description: string
  suggestion: string
}

export interface Project {
  id: number
  name: string
  description: string
}

export interface TeacherScore {
  submission_id: number
  innovation: number
  teamwork: number
  completeness: number
  manual: number
  comment: string
}

export interface SystemConfig {
  systemName: string
  version: string
  allowRegister: boolean
  allowUpload: boolean
  maxFileSize: number
  announcement: string
}
