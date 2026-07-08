import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { Submission, Project } from '../types'
import * as api from '../api/submissions'

export const useSubmissionsStore = defineStore('submissions', () => {
  const submissions = ref<Submission[]>([])
  const projects = ref<Project[]>([])
  const loading = ref(false)

  async function loadSubmissions() {
    loading.value = true
    try {
      const res: any = await api.getSubmissions()
      submissions.value = (res.items as Submission[]) || []
    } catch {
      submissions.value = []
    } finally {
      loading.value = false
    }
  }

  async function loadProjects() {
    try {
      const res: any = await api.getProjects()
      projects.value = (res as Project[]) || []
    } catch {
      projects.value = []
    }
  }

  return { submissions, projects, loading, loadSubmissions, loadProjects }
})
