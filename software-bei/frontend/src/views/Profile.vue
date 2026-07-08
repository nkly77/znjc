<template>
  <div>
    <h2>个人信息管理</h2>
    <el-card style="margin-bottom:20px">
      <el-form :model="profile" label-width="100px">
        <el-form-item label="用户名">
          <el-input v-model="profile.username" disabled />
        </el-form-item>
        <el-form-item label="角色">
          <el-input :value="roleLabel" disabled />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="profile.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="学工号">
          <el-input v-model="profile.studentId" placeholder="请输入学工号" />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="profile.phone" placeholder="请输入手机号" />
        </el-form-item>
        <el-form-item label="性别">
          <el-radio-group v-model="profile.gender">
            <el-radio label="male">男</el-radio>
            <el-radio label="female">女</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="个人简介">
          <el-input v-model="profile.bio" type="textarea" :rows="4" placeholder="请输入个人简介" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleSave">保存修改</el-button>
          <el-button @click="loadProfile">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card>
      <template #header><span style="font-weight:bold;font-size:16px">修改密码</span></template>
      <el-form :model="passwordForm" label-width="100px">
        <el-form-item label="当前密码">
          <el-input v-model="passwordForm.oldPassword" type="password" placeholder="请输入当前密码" show-password />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="passwordForm.newPassword" type="password" placeholder="请输入新密码" show-password />
        </el-form-item>
        <el-form-item label="确认新密码">
          <el-input v-model="passwordForm.confirmPassword" type="password" placeholder="请再次输入新密码" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="danger" :loading="passwordLoading" @click="handleChangePassword">确定修改密码</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../stores/auth'
import { getCurrentUser, updateUser, changePassword } from '../api/auth'
import { ROLE_LABELS } from '../utils/constants'

const auth = useAuthStore()
const loading = ref(false)
const passwordLoading = ref(false)
const roleLabel = computed(() => ROLE_LABELS[auth.role] || auth.role)

const profile = ref({
  username: '',
  email: '',
  studentId: '',
  phone: '',
  gender: 'male',
  bio: '',
})

const passwordForm = ref({
  oldPassword: '',
  newPassword: '',
  confirmPassword: '',
})

const loadProfile = async () => {
  try {
    const res: any = await getCurrentUser()
    const data = res.data
    profile.value = {
      username: data.username || auth.username,
      email: data.email || '',
      studentId: data.studentId || '',
      phone: data.phone || '',
      gender: data.gender || 'male',
      bio: data.bio || '',
    }
  } catch {
    profile.value.username = auth.username
  }
}

const handleSave = async () => {
  loading.value = true
  try {
    await updateUser(profile.value.username, {
      email: profile.value.email,
      studentId: profile.value.studentId,
      phone: profile.value.phone,
      gender: profile.value.gender,
      bio: profile.value.bio,
    })
    ElMessage.success('保存成功')
  } catch {
    // handled by interceptor
  } finally {
    loading.value = false
  }
}

const handleChangePassword = async () => {
  if (!passwordForm.value.oldPassword) { ElMessage.warning('请输入当前密码'); return }
  if (passwordForm.value.newPassword.length < 6) { ElMessage.warning('新密码至少6位'); return }
  if (!/[a-zA-Z]/.test(passwordForm.value.newPassword) || !/[0-9]/.test(passwordForm.value.newPassword)) {
    ElMessage.warning('密码必须同时包含英文字母和数字'); return
  }
  if (passwordForm.value.newPassword === passwordForm.value.oldPassword) { ElMessage.warning('新密码不可和原密码相同'); return }
  if (passwordForm.value.newPassword !== passwordForm.value.confirmPassword) { ElMessage.warning('两次密码输入不一致'); return }

  passwordLoading.value = true
  try {
    await changePassword({
      old_password: passwordForm.value.oldPassword,
      new_password: passwordForm.value.newPassword,
    })
    ElMessage.success('密码修改成功，请重新登录')
    localStorage.removeItem('token')
    localStorage.removeItem('role')
    setTimeout(() => { window.location.href = '/login' }, 1000)
  } catch {
    // handled by interceptor
  } finally {
    passwordLoading.value = false
  }
}

onMounted(() => { loadProfile() })
</script>
