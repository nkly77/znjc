<template>
  <div style="min-height:100vh;background:linear-gradient(180deg,#1e90ff 0%,#6cb8ff 50%,#a8d4ff 100%);display:flex;flex-direction:column">
    <!-- Top Navigation Bar -->
    <div style="background:#191970;padding:0 48px;display:flex;align-items:center;height:80px;flex-shrink:0">
      <div style="display:flex;align-items:center;gap:10px;margin-right:auto">
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" style="flex-shrink:0">
          <path d="M3 21V9l9-6 9 6v12h-6v-7H9v7H3Z" stroke="#409EFF" stroke-width="1.5" stroke-linejoin="round" fill="none"/>
          <rect x="10" y="14" width="4" height="7" fill="#409EFF" rx="0.5"/>
        </svg>
        <svg width="26" height="26" viewBox="0 0 24 24" fill="none" style="flex-shrink:0">
          <rect x="4" y="10" width="16" height="12" rx="2" stroke="#409EFF" stroke-width="1.5" fill="none"/>
          <path d="M8 10V6a4 4 0 0 1 8 0v4" stroke="#409EFF" stroke-width="1.5" fill="none"/>
          <circle cx="12" cy="16" r="1.5" fill="#409EFF"/>
          <path d="M12 17.5V19" stroke="#409EFF" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
        <svg width="32" height="32" viewBox="0 0 72 72" fill="none" style="flex-shrink:0">
          <rect width="72" height="72" rx="16" fill="#409EFF"/>
          <path d="M20 36L30 46L52 24" stroke="white" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <span style="color:#fff;font-size:20px;font-weight:700;letter-spacing:1px">实训教学评价系统</span>
      </div>
      <div style="flex:1;display:flex;gap:24px;align-items:center;justify-content:flex-end">
        <span style="color:rgba(255,255,255,0.5);font-size:14px;font-weight:400">AI 智能评分</span>
        <span style="color:rgba(255,255,255,0.5);font-size:14px;font-weight:400">多维评价</span>
        <span style="color:rgba(255,255,255,0.5);font-size:14px;font-weight:400">代码查重</span>
        <span style="color:rgba(255,255,255,0.5);font-size:14px;font-weight:400">报表导出</span>
      </div>
    </div>

    <!-- Main Content Area -->
    <div style="flex:1;display:flex;justify-content:center;align-items:center;padding:20px">
      <div style="width:420px;border-radius:12px;padding:36px 32px 32px;background:#fff;box-shadow:0 2px 12px rgba(0,0,0,0.06)">
        <div style="font-size:22px;font-weight:700;color:#1a1a2e;text-align:center;margin-bottom:4px">欢迎登录</div>
        <div style="font-size:14px;color:#999;text-align:center;margin-bottom:28px">请选择身份并输入账号信息</div>

        <el-form :model="form" label-position="top">
          <el-form-item label="身份">
            <el-radio-group v-model="form.role" style="display:flex;gap:16px">
              <el-radio label="student">学生</el-radio>
              <el-radio label="teacher">教师</el-radio>
              <el-radio label="admin">管理员</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="用户名">
            <el-input v-model="form.username" placeholder="请输入用户名" size="large" clearable>
              <template #prefix><el-icon><User /></el-icon></template>
            </el-input>
          </el-form-item>
          <el-form-item label="密码">
            <el-input v-model="form.password" type="password" placeholder="请输入密码" show-password size="large">
              <template #prefix><el-icon><Lock /></el-icon></template>
            </el-input>
          </el-form-item>
          <div style="display:flex;justify-content:space-between;align-items:center;margin:4px 0 24px">
            <el-checkbox v-model="form.remember">记住密码</el-checkbox>
            <a style="color:#409EFF;cursor:pointer;font-size:13px" @click="handleForgot">忘记密码？</a>
          </div>
          <el-button type="primary" size="large" style="width:100%;height:46px;border-radius:8px;font-size:16px;font-weight:600" :loading="loading" @click="handleLogin">登 录</el-button>
        </el-form>

        <div style="text-align:center;margin-top:24px;padding-top:16px;border-top:1px solid #eee">
          <span style="color:#999;font-size:14px">还没有账号？</span>
          <a style="color:#409EFF;cursor:pointer;margin-left:4px;font-weight:500;font-size:14px" @click="goToRegister">立即注册</a>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../stores/auth'
import { login } from '../api/auth'
import { User, Lock } from '@element-plus/icons-vue'

const router = useRouter()
const auth = useAuthStore()
const loading = ref(false)

const form = ref({
  username: '',
  password: '',
  role: 'student',
  remember: false,
})

const handleLogin = async () => {
  if (!form.value.username) { ElMessage.warning('请输入用户名'); return }
  if (!form.value.password) { ElMessage.warning('请输入密码'); return }

  loading.value = true
  try {
    const res: any = await login(form.value.username, form.value.password, form.value.role)
    if (res.code === 404) {
      ElMessage.info('该账号不存在，请先注册')
      router.push(`/register?username=${encodeURIComponent(form.value.username)}&role=${form.value.role}`)
      return
    }
    auth.setLogin(res.token, res.role, res.username)
    ElMessage.success('登录成功')
    router.push('/dashboard')
  } catch {
    // error already handled by interceptor
  } finally {
    loading.value = false
  }

  if (form.value.remember) {
    localStorage.setItem('login_username', form.value.username)
  } else {
    localStorage.removeItem('login_username')
  }
}

const goToRegister = () => router.push('/register')
const handleForgot = () => router.push('/forgot-password')

onMounted(() => {
  const saved = localStorage.getItem('login_username')
  if (saved) {
    form.value.username = saved
    form.value.remember = true
  }
})
</script>
