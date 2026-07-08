<template>
  <div>
    <h2>系统配置</h2>
    <el-card>
      <h3>系统设置</h3>
      <el-form :model="systemConfig" label-width="150px" v-loading="loading">
        <el-form-item label="系统名称">
          <el-input v-model="systemConfig.systemName" />
        </el-form-item>
        <el-form-item label="系统版本">
          <el-input :value="systemConfig.version" disabled />
        </el-form-item>
        <el-form-item label="允许注册">
          <el-switch v-model="systemConfig.allowRegister" />
        </el-form-item>
        <el-form-item label="允许上传">
          <el-switch v-model="systemConfig.allowUpload" />
        </el-form-item>
        <el-form-item label="最大文件大小(MB)">
          <el-input-number v-model="systemConfig.maxFileSize" :min="1" :max="100" />
        </el-form-item>
        <el-form-item label="系统公告">
          <el-input v-model="systemConfig.announcement" type="textarea" :rows="4" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="saving" @click="handleSave">保存配置</el-button>
          <el-button @click="loadConfig">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getSystemConfig, updateSystemConfig } from '../api/config'

const loading = ref(false)
const saving = ref(false)
const systemConfig = ref({
  systemName: '实训教学评价系统',
  version: '1.0.0',
  allowRegister: true,
  allowUpload: true,
  maxFileSize: 50,
  announcement: '',
})

const loadConfig = async () => {
  loading.value = true
  try {
    const res: any = await getSystemConfig()
    systemConfig.value = { ...systemConfig.value, ...res }
  } catch { /* use defaults */ }
  finally { loading.value = false }
}

const handleSave = async () => {
  saving.value = true
  try {
    await updateSystemConfig(systemConfig.value)
    ElMessage.success('保存成功')
  } catch { /* handled */ }
  finally { saving.value = false }
}

onMounted(() => { loadConfig() })
</script>
