import request from './index'

export function uploadFile(formData: FormData) {
  return request.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function getSubmissions(page = 1, pageSize = 100, q = '') {
  return request.get('/submissions', { params: { page, page_size: pageSize, q } })
}

export function getSubmissionsByProject(projectId: number) {
  return request.get(`/submissions/project/${projectId}`)
}

export function getSubmission(id: number) {
  return request.get(`/submissions/${id}`)
}

export function evaluate(data: {
  submission_id: number
  criteria: { weights: Record<string, number> }
}) {
  return request.post('/evaluate', data)
}

export function saveTeacherScore(data: {
  submission_id: number
  innovation: number
  teamwork: number
  completeness: number
  manual: number
  comment: string
}) {
  return request.post('/teacher-score', data)
}

export function getTeacherScore(submissionId: number) {
  return request.get(`/teacher-score/${submissionId}`)
}

export function getProjects() {
  return request.get('/projects', { params: { _t: Date.now() } })
}

export function exportExcel(projectId: number) {
  return request.get(`/report/excel/${projectId}`, { responseType: 'blob' })
}

export function exportPdf(projectId: number) {
  return request.get(`/report/pdf/${projectId}`, { responseType: 'blob' })
}

export function checkPlagiarism(submissionId: number) {
  return request.get(`/plagiarism/check/${submissionId}`)
}

export function checkAllPlagiarism() {
  return request.get('/plagiarism/check-all')
}

export function submitGitUrl(data: { project_id: number; git_url: string }) {
  return request.post('/submit-git', data)
}

export function getEvaluation(submissionId: number) {
  return request.get(`/evaluation/${submissionId}`)
}

export function downloadSubmissionReport(submissionId: number, type: 'excel' | 'pdf') {
  return request.get(`/report/${type}/submission/${submissionId}`, { responseType: 'blob' })
}

export function getReportData(projectId: number) {
  return request.get(`/report/data/${projectId}`, { params: { _t: Date.now() } })
}
