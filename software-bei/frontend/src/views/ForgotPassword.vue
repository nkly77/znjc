<template>
  <div style="display:flex;justify-content:center;align-items:center;height:100vh;background:linear-gradient(135deg,#667eea,#764ba2)">
    <el-card style="width:450px">
      <h2 style="text-align:center;margin-bottom:30px">密码重置</h2>
      <el-form :model="form" label-width="100px" label-position="top">
        <el-form-item label="邮箱">
          <el-input v-model="form.email" placeholder="请输入注册邮箱" />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="form.newPassword" type="password" placeholder="请输入新密码" show-password />
        </el-form-item>
        <el-form-item label="确认新密码">
          <el-input v-model="form.confirmNewPassword" type="password" placeholder="请再次输入新密码" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" style="width:100%" @click="handleReset">重置密码</el-button>
        </el-form-item>
        <div style="text-align:center;margin-top:15px">
          <a style="color:#409EFF;cursor:pointer" @click="$router.push('/login')">返回登录</a>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const router = useRouter()
const form = ref({
  email: '',
  newPassword: '',
  confirmNewPassword: '',
})

const handleReset = () => {
  if (!form.value.email) { ElMessage.warning('请输入邮箱'); return }
  if (form.value.newPassword.length < 6) { ElMessage.warning('密码至少6位'); return }
  if (form.value.newPassword !== form.value.confirmNewPassword) { ElMessage.warning('两次密码输入不一致'); return }

  // TODO: call backend reset-password endpoint when available
  ElMessage.success('请联系管理员重置密码')
  router.push('/login')
}
</script>
