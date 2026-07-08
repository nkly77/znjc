export const PROJECT_NAMES: Record<number, string> = {
  1: '项目1-贪吃蛇游戏',
  2: '项目2-学生管理系统',
  3: '项目3-在线商城',
}

export const ROLE_LABELS: Record<string, string> = {
  admin: '管理员',
  teacher: '教师',
  student: '学生',
}

export const ROLE_TAGS: Record<string, string> = {
  admin: 'danger',
  teacher: 'warning',
  student: 'success',
}

export const getProgressColor = (value: number) => {
  if (value >= 85) return '#67C23A'
  if (value >= 70) return '#E6A23C'
  return '#F56C6C'
}
