import request from './index'

export function login(username: string, password: string, role: string) {
  return request.post('/login', { username, password, role })
}

export function register(data: {
  username: string
  password: string
  role: string
  email?: string
  studentId?: string
  emailCode?: string
}) {
  return request.post('/register', data)
}

export function getUsers(params?: { page?: number; page_size?: number; q?: string }) {
  return request.get('/users', { params })
}

export function createUser(data: {
  username: string
  password: string
  role: string
  email?: string
  studentId?: string
}) {
  return request.post('/users', data)
}

export function updateUser(username: string, data: Record<string, any>) {
  return request.put(`/users/${username}`, data)
}

export function deleteUser(username: string) {
  return request.delete(`/users/${username}`)
}

export function getCurrentUser() {
  return request.get('/users/me')
}

export function changePassword(data: { old_password: string; new_password: string }) {
  return request.post('/users/change-password', data)
}
