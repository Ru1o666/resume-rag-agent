import type { TaskStatus } from '../types/domain'

export function formatDateTime(value: string) {
  if (!value) {
    return '-'
  }

  return new Intl.DateTimeFormat('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  }).format(new Date(value))
}

export function scoreLevel(score: number | null | undefined) {
  if (score == null) {
    return 'info'
  }
  if (score >= 85) {
    return 'success'
  }
  if (score >= 65) {
    return 'warning'
  }
  return 'danger'
}

export function statusLabel(status: TaskStatus) {
  const labels: Record<TaskStatus, string> = {
    created: '已创建',
    processing: '分析中',
    completed: '已完成',
    failed: '失败'
  }
  return labels[status]
}

export function statusType(status: TaskStatus) {
  const types: Record<TaskStatus, 'info' | 'primary' | 'success' | 'danger'> = {
    created: 'info',
    processing: 'primary',
    completed: 'success',
    failed: 'danger'
  }
  return types[status]
}
