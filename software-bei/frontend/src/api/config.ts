import request from './index'

export function getSystemConfig() {
  return request.get('/config', { params: { _t: Date.now() } })
}

export function updateSystemConfig(data: Record<string, any>) {
  return request.put('/config', data)
}
