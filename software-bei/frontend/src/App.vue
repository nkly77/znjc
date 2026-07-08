<template>
  <div style="height: 100vh; display: flex; flex-direction: column">
    <div style="display: flex; flex: 1; overflow: hidden">
      <div v-if="showSidebar" style="width: 220px; background: #001529; flex-shrink: 0; position: relative; border-right:1px solid #e8e8e8">
        <div style="height:56px;display:flex;align-items:center;padding:0 20px;color:#fff;font-size:18px;font-weight:bold;gap:4px;box-sizing:border-box;width:100%">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" style="flex-shrink:0"><path d="M12 2L2 7v10l10 5 10-5V7L12 2z" stroke="#409EFF" stroke-width="1.5" fill="none"/><path d="M12 12L2 7m10 5l10-5m-10 5v10" stroke="#409EFF" stroke-width="1.5" fill="none"/></svg>
          <span>实训评价系统</span>
        </div>
        <el-menu :default-active="activeMenu" background-color="#001529" text-color="#fff"
          active-text-color="#409EFF" router>
          <el-menu-item v-if="role === 'teacher' || role === 'admin'" index="/dashboard">
            <el-icon><DataAnalysis /></el-icon>
            <span>工作台</span>
          </el-menu-item>
          <el-menu-item index="/upload">
            <el-icon><Upload /></el-icon>
            <span>成果上传</span>
          </el-menu-item>
          <el-menu-item v-if="role === 'teacher' || role === 'admin'" index="/evaluate">
            <el-icon><Checked /></el-icon>
            <span>智能评价</span>
          </el-menu-item>
          <el-menu-item v-if="role === 'teacher' || role === 'admin'" index="/report">
            <el-icon><Document /></el-icon>
            <span>报表导出</span>
          </el-menu-item>
          <el-menu-item v-if="role === 'teacher' || role === 'admin'" index="/criteria">
            <el-icon><Setting /></el-icon>
            <span>评价标准</span>
          </el-menu-item>
          <el-menu-item v-if="role === 'teacher' || role === 'admin'" index="/plagiarism">
            <el-icon><Warning /></el-icon>
            <span>代码查重</span>
          </el-menu-item>
          <el-menu-item v-if="role === 'student'" index="/my-submissions">
            <el-icon><Document /></el-icon>
            <span>我的提交</span>
          </el-menu-item>
          <el-menu-item index="/profile">
            <el-icon><User /></el-icon>
            <span>个人信息</span>
          </el-menu-item>
          <el-menu-item v-if="role === 'admin'" index="/admin/users">
            <el-icon><UserFilled /></el-icon>
            <span>用户管理</span>
          </el-menu-item>
          <el-menu-item v-if="role === 'admin' || role === 'teacher'" index="/admin/projects">
            <el-icon><Folder /></el-icon>
            <span>项目管理</span>
          </el-menu-item>
          <el-menu-item v-if="role === 'admin'" index="/admin/system">
            <el-icon><Setting /></el-icon>
            <span>系统配置</span>
          </el-menu-item>
          <el-menu-item v-if="role === 'admin'" index="/admin/audit-logs">
            <el-icon><List /></el-icon>
            <span>操作日志</span>
          </el-menu-item>
        </el-menu>
        <div style="position: absolute; bottom: 0; left: 0; right: 0; padding: 20px; display: flex; justify-content: center; border-top: 1px solid rgba(255,255,255,0.1)">
          <el-button size="small" type="danger" @click="handleLogout">退出登录</el-button>
        </div>
      </div>
      <div style="flex: 1; background: #f0f2f5; overflow: auto; padding: 20px 24px">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from './stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const role = computed(() => auth.role)
const activeMenu = computed(() => route.path)
const showSidebar = computed(() => !['/login', '/register', '/forgot-password'].includes(route.path))

const handleLogout = () => {
  auth.logout()
  router.push('/login')
}

onMounted(() => {
  window.addEventListener('storage', (e) => {
    if (e.key === 'role') {
      auth.role = e.newValue || ''
    }
  })
})
</script>
