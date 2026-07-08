import { defineStore } from 'pinia'
import { ref } from 'vue'
import type { User } from '../types'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '')
  const role = ref(localStorage.getItem('role') || '')
  const username = ref(localStorage.getItem('username') || '')
  const user = ref<User | null>(null)

  function setLogin(t: string, r: string, u: string) {
    token.value = t
    role.value = r
    username.value = u
    localStorage.setItem('token', t)
    localStorage.setItem('role', r)
    localStorage.setItem('username', u)
  }

  function logout() {
    token.value = ''
    role.value = ''
    username.value = ''
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('role')
    localStorage.removeItem('username')
  }

  const isLoggedIn = () => !!token.value
  const isAdmin = () => role.value === 'admin'
  const isTeacher = () => role.value === 'teacher' || role.value === 'admin'
  const isStudent = () => role.value === 'student'

  return { token, role, username, user, setLogin, logout, isLoggedIn, isAdmin, isTeacher, isStudent }
})
