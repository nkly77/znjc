<template>
  <div>
    <h2>用户管理</h2>
    <el-card>
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px">
        <h3 style="margin:0">用户列表</h3>
        <div style="display:flex;gap:12px">
          <el-input v-model="searchQuery" placeholder="搜索用户名/邮箱/学工号" clearable style="width:260px" @clear="currentPage=1;loadUsers()" @keyup.enter="currentPage=1;loadUsers()" />
          <el-button type="primary" @click="openAddDialog">新增用户</el-button>
        </div>
      </div>
      <el-table :data="users" stripe v-loading="loading">
        <el-table-column type="index" label="#" width="60" align="center" />
        <el-table-column prop="username" label="用户名" min-width="120" />
        <el-table-column label="角色" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="ROLE_TAGS[row.role]" size="small">{{ ROLE_LABELS[row.role] }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="email" label="邮箱" min-width="150" />
        <el-table-column prop="studentId" label="学工号" min-width="120" />
        <el-table-column label="操作" width="150" align="center">
          <template #default="{ row }">
            <el-button size="small" type="primary" @click="openEditDialog(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row.username)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div style="display:flex;justify-content:flex-end;margin-top:16px">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @current-change="loadUsers"
          @size-change="loadUsers"
        />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑用户' : '新增用户'" width="500px">
      <el-form :model="currentUser" label-width="100px">
        <el-form-item label="用户名">
          <el-input v-model="currentUser.username" :disabled="isEdit" />
        </el-form-item>
        <el-form-item :label="isEdit ? '新密码' : '密码'">
          <el-input v-model="currentUser.password" type="password" :placeholder="isEdit ? '不填则保留原密码' : '请输入密码'" show-password />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="currentUser.role">
            <el-option label="管理员" value="admin" />
            <el-option label="教师" value="teacher" />
            <el-option label="学生" value="student" />
          </el-select>
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="currentUser.email" />
        </el-form-item>
        <el-form-item label="学工号">
          <el-input v-model="currentUser.studentId" />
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
import { getUsers, createUser, updateUser, deleteUser } from '../api/auth'
import { ROLE_LABELS, ROLE_TAGS } from '../utils/constants'

const users = ref<any[]>([])
const loading = ref(false)
const saving = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const currentUser = ref({ username: '', password: '', role: 'student', email: '', studentId: '' })
const searchQuery = ref('')
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

const loadUsers = async () => {
  loading.value = true
  try {
    const res: any = await getUsers({ page: currentPage.value, page_size: pageSize.value, q: searchQuery.value })
    users.value = res.data || []
    total.value = res.total || 0
  } catch { users.value = [] }
  finally { loading.value = false }
}

const openAddDialog = () => {
  isEdit.value = false
  currentUser.value = { username: '', password: '', role: 'student', email: '', studentId: '' }
  dialogVisible.value = true
}

const openEditDialog = (row: any) => {
  isEdit.value = true
  currentUser.value = { ...row, password: '' }
  dialogVisible.value = true
}

const handleSave = async () => {
  if (!currentUser.value.username) { ElMessage.warning('请填写用户名'); return }
  if (!isEdit.value && !currentUser.value.password) { ElMessage.warning('请填写密码'); return }

  saving.value = true
  try {
    if (isEdit.value) {
      await updateUser(currentUser.value.username, {
        password: currentUser.value.password || undefined,
        role: currentUser.value.role,
        email: currentUser.value.email,
        studentId: currentUser.value.studentId,
      })
    } else {
      await createUser(currentUser.value)
    }
    ElMessage.success(isEdit.value ? '编辑成功' : '新增成功')
    dialogVisible.value = false
    loadUsers()
  } catch {
    // handled by interceptor
  } finally { saving.value = false }
}

const handleDelete = async (username: string) => {
  await ElMessageBox.confirm('确定删除该用户吗？', '提示', { type: 'warning' })
  try {
    await deleteUser(username)
    ElMessage.success('删除成功')
    loadUsers()
  } catch { /* handled */ }
}

onMounted(() => { loadUsers() })
</script>
