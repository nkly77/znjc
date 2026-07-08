<template>
  <div style="display:flex;flex-direction:column;align-items:center">
    <h2 style="width:50%;min-width:400px;max-width:640px">修改密码</h2>
    <el-card style="width:50%;min-width:400px;max-width:640px">
      <el-form :model="form" label-width="120px">
        <el-form-item label="当前密码">
          <el-input v-model="form.oldPassword" type="password" placeholder="请输入当前密码" show-password />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="form.newPassword" type="password" placeholder="请输入新密码" show-password />
        </el-form-item>
        <el-form-item label="确认新密码">
          <el-input v-model="form.confirmPassword" type="password" placeholder="请再次输入新密码" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleChange">修改密码</el-button>
          <el-button @click="$router.back()">返回</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { getCurrentUser, updateUser } from '../api/auth'

const loading = ref(false)
const form = ref({
  oldPassword: '',
  newPassword: '',
  confirmPassword: '',
})

const handleChange = async () => {
  if (!form.value.oldPassword) { ElMessage.warning('请输入当前密码'); return }
  if (form.value.newPassword.length < 6) { ElMessage.warning('新密码至少6位'); return }
  if (!/[a-zA-Z]/.test(form.value.newPassword) || !/[0-9]/.test(form.value.newPassword)) {
    ElMessage.warning('密码必须同时包含英文字母和数字'); return
  }
  if (form.value.newPassword !== form.value.confirmPassword) { ElMessage.warning('两次密码输入不一致'); return }

  loading.value = true
  try {
    const userRes: any = await getCurrentUser()
    await updateUser(userRes.data.username, { password: form.value.newPassword })
    ElMessage.success('密码修改成功')
    localStorage.removeItem('token')
    localStorage.removeItem('role')
    setTimeout(() => { window.location.href = '/login' }, 1000)
  } catch {
    // handled by interceptor
  } finally {
    loading.value = false
  }
}
</script>
