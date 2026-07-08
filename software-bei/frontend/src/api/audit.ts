import request from './index'

export function getAuditLogs(params?: { page?: number; page_size?: number; action?: string }) {
  return request.get('/audit/logs', { params: { ...params, _t: Date.now() } })
}
