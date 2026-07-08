<template>
  <div>
    <h2>实训项目管理</h2>
    <el-card>
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px">
        <h3 style="margin:0">项目列表</h3>
        <el-button type="primary" @click="openAddDialog">新增项目</el-button>
      </div>
      <el-table :data="projects" stripe v-loading="loading">
        <el-table-column type="index" label="#" width="60" align="center" />
        <el-table-column prop="name" label="项目名称" min-width="200" />
        <el-table-column prop="description" label="项目描述" min-width="200" />
        <el-table-column label="操作" width="150" align="center">
          <template #default="{ row }">
            <el-button size="small" type="primary" @click="openEditDialog(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑项目' : '新增项目'" width="600px">
      <el-form :model="currentProject" label-width="100px">
        <el-form-item label="项目名称">
          <el-input v-model="currentProject.name" placeholder="请输入项目名称" />
        </el-form-item>
        <el-form-item label="项目描述">
          <el-input v-model="currentProject.description" type="textarea" :rows="4" placeholder="请输入项目描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '../api/index'

const projects = ref<any[]>([])
const loading = ref(false)
const saving = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const currentProject = ref({ id: null as number | null, name: '', description: '' })

const loadProjects = async () => {
  loading.value = true
  try {
    const res: any = await request.get('/projects')
    projects.value = (res as any[]) || []
  } catch { projects.value = [] }
  finally { loading.value = false }
}

const openAddDialog = () => {
  isEdit.value = false
  currentProject.value = { id: null, name: '', description: '' }
  dialogVisible.value = true
}

const openEditDialog = (row: any) => {
  isEdit.value = true
  currentProject.value = { ...row }
  dialogVisible.value = true
}

const handleSave = async () => {
  if (!currentProject.value.name) { ElMessage.warning('请填写项目名称'); return }
  saving.value = true
  try {
    if (isEdit.value) {
      await request.put(`/projects/${currentProject.value.id}`, { name: currentProject.value.name, description: currentProject.value.description })
    } else {
      await request.post('/projects', { name: currentProject.value.name, description: currentProject.value.description })
    }
    ElMessage.success(isEdit.value ? '编辑成功' : '新增成功')
    dialogVisible.value = false
    loadProjects()
  } catch { /* handled */ }
  finally { saving.value = false }
}

const handleDelete = async (id: number) => {
  await ElMessageBox.confirm('确定删除该项目吗？', '提示', { type: 'warning' })
  try {
    await request.delete(`/projects/${id}`)
    ElMessage.success('删除成功')
    loadProjects()
  } catch { /* handled */ }
}

onMounted(() => { loadProjects() })
</script>
