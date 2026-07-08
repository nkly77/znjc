<template>
  <div style="display:flex;justify-content:center;align-items:center;height:100vh;background:linear-gradient(135deg,#667eea,#764ba2)">
    <el-card style="width:450px">
      <h2 style="text-align:center;margin-bottom:30px">用户注册</h2>
      <el-alert v-if="route.query.username" title="该账号尚未注册，请完成注册后登录" type="warning" :closable="false" style="margin-bottom:15px" />
      <el-alert title="密码必须同时包含英文字母和阿拉伯数字，长度6-20位" type="info" :closable="false" style="margin-bottom:15px" />
      <el-form :model="form" label-width="100px" label-position="top">
        <el-form-item label="用户名">
          <el-input v-model="form.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" placeholder="请输入密码" show-password />
        </el-form-item>
        <el-form-item label="确认密码">
          <el-input v-model="form.confirmPassword" type="password" placeholder="请再次输入密码" show-password />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="身份">
          <el-radio-group v-model="form.role">
            <el-radio label="student">学生</el-radio>
            <el-radio label="teacher">教师</el-radio>
            <el-radio label="admin">管理员</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" style="width:100%" :loading="loading" @click="handleRegister">注册</el-button>
        </el-form-item>
        <div style="text-align:center;margin-top:15px">
          <span style="color:#999;font-size:13px">已有账号？</span>
          <a style="color:#409EFF;cursor:pointer;margin-left:5px" @click="$router.push('/login')">去登录</a>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { register } from '../api/auth'

const router = useRouter()
const route = useRoute()
const loading = ref(false)
const form = ref({
  role: 'student',
  username: '',
  password: '',
  confirmPassword: '',
  email: '',
})

onMounted(() => {
  const username = route.query.username as string
  if (username) {
    form.value.username = username
  }
  const role = route.query.role as string
  if (role) {
    form.value.role = role
  }
})

const validatePassword = (password: string) => {
  if (password.length < 6 || password.length > 20) return '密码长度应为6-20位'
  if (!/[a-zA-Z]/.test(password) || !/[0-9]/.test(password)) return '密码必须同时包含英文字母和阿拉伯数字'
  return null
}

const handleRegister = async () => {
  if (!form.value.username || form.value.username.length < 3) { ElMessage.warning('用户名至少3位'); return }
  const pwdErr = validatePassword(form.value.password)
  if (pwdErr) { ElMessage.warning(pwdErr); return }
  if (form.value.password !== form.value.confirmPassword) { ElMessage.warning('两次密码不一致'); return }

  loading.value = true
  try {
    const res: any = await register({
      username: form.value.username,
      password: form.value.password,
      role: form.value.role,
      email: form.value.email,
    })
    if (res.code === 200) {
      ElMessage.success('注册成功，请登录')
      router.push('/login')
    }
  } catch {
    // handled by interceptor
  } finally {
    loading.value = false
  }
}
</script>
