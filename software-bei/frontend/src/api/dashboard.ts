import request from './index'

export function getDashboardStats() {
  return request.get('/dashboard/stats', { params: { _t: Date.now() } })
}

export function getWorkbench() {
  return request.get('/dashboard/workbench', { params: { _t: Date.now() } })
}
