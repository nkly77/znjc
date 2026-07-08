import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', component: () => import('../views/Login.vue'), meta: { public: true } },
  { path: '/register', component: () => import('../views/Register.vue'), meta: { public: true } },
  { path: '/forgot-password', component: () => import('../views/ForgotPassword.vue'), meta: { public: true } },
  { path: '/dashboard', component: () => import('../views/Dashboard.vue'), meta: { roles: ['admin', 'teacher'] } },
  { path: '/upload', component: () => import('../views/Upload.vue'), meta: { roles: ['admin', 'teacher', 'student'] } },
  { path: '/evaluate', component: () => import('../views/Evaluate.vue'), meta: { roles: ['admin', 'teacher'] } },
  { path: '/report', component: () => import('../views/Report.vue'), meta: { roles: ['admin', 'teacher'] } },
  { path: '/criteria', component: () => import('../views/Criteria.vue'), meta: { roles: ['admin', 'teacher'] } },
  { path: '/plagiarism', component: () => import('../views/Plagiarism.vue'), meta: { roles: ['admin', 'teacher'] } },
  { path: '/my-submissions', component: () => import('../views/MySubmissions.vue'), meta: { roles: ['student'] } },
  { path: '/profile', component: () => import('../views/Profile.vue'), meta: { roles: ['admin', 'teacher', 'student'] } },
  { path: '/change-password', redirect: '/profile' },
  { path: '/admin/users', component: () => import('../views/AdminUsers.vue'), meta: { roles: ['admin'] } },
  { path: '/admin/projects', component: () => import('../views/AdminProjects.vue'), meta: { roles: ['admin', 'teacher'] } },
  { path: '/admin/system', component: () => import('../views/AdminSystem.vue'), meta: { roles: ['admin'] } },
  { path: '/admin/reports', component: () => import('../views/AdminReports.vue'), meta: { roles: ['admin'] } },
  { path: '/admin/audit-logs', component: () => import('../views/AdminAuditLogs.vue'), meta: { roles: ['admin'] } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem('token')
  const role = localStorage.getItem('role') || ''

  if (to.meta.public) {
    if (token && to.path === '/login') {
      next(role === 'student' ? '/my-submissions' : '/dashboard')
      return
    }
    next()
    return
  }

  if (!token) {
    next('/login')
    return
  }

  const allowed = to.meta.roles as string[] | undefined
  if (allowed && !allowed.includes(role)) {
    next(role === 'student' ? '/my-submissions' : '/dashboard')
    return
  }

  next()
})

export default router
