<template>
  <div>
    <h2>评价标准管理</h2>
    <el-card>
      <el-button type="primary" @click="openAddDialog" style="margin-bottom:20px">新增评价标准</el-button>
      <el-table :data="criteriaList" stripe>
        <el-table-column type="index" label="#" width="60" align="center" />
        <el-table-column prop="name" label="标准名称" min-width="150" />
        <el-table-column label="指标">
          <template #default="{ row }">
            <el-tag v-for="(c, i) in row.criteria" :key="i" style="margin:2px">{{ c.name }} ({{ (c.weight * 100).toFixed(0) }}%)</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" align="center">
          <template #default="{ row }">
            <el-button size="small" type="primary" @click="openEditDialog(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑评价标准' : '新增评价标准'" width="600px">
      <el-form label-width="100px">
        <el-form-item label="标准名称">
          <el-input v-model="currentCriteria.name" placeholder="请输入标准名称" />
        </el-form-item>
        <el-form-item label="指标配置">
          <div v-for="(c, i) in currentCriteria.criteria" :key="i" style="display:flex;gap:10px;margin-bottom:10px;align-items:center">
            <el-input v-model="c.name" placeholder="指标名称" style="width:150px" />
            <el-input-number v-model="c.weight" :min="0" :max="1" :step="0.1" style="width:120px" controls-position="right" />
            <span style="color:#999">({{ (c.weight * 100).toFixed(0) }}%)</span>
            <el-button type="danger" link @click="removeCriterion(i)">删除</el-button>
          </div>
          <el-button @click="addCriterion" style="width:100%">+ 添加指标</el-button>
          <div style="margin-top:10px;color:#999;font-size:12px">
            权重总和：{{ (totalWeight * 100).toFixed(0) }}%
            <el-tag :type="totalWeight === 1 ? 'success' : 'danger'" size="small" style="margin-left:10px">{{ totalWeight === 1 ? '正确' : '错误' }}</el-tag>
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave" :disabled="totalWeight !== 1">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

const STORAGE_KEY = 'app_criteria'
const criteriaList = ref<any[]>([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const editId = ref<number | null>(null)
const currentCriteria = ref({ name: '', criteria: [{ name: '', weight: 0.33 }] })

const totalWeight = computed(() => currentCriteria.value.criteria.reduce((sum, c) => sum + (c.weight || 0), 0))

const loadCriteria = () => {
  try {
    criteriaList.value = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]')
    if (!criteriaList.value.length) {
      criteriaList.value = [{ id: 1, name: '默认标准', criteria: [{ name: '代码质量', weight: 0.4 }, { name: '文档规范', weight: 0.3 }, { name: '功能实现', weight: 0.3 }] }]
      localStorage.setItem(STORAGE_KEY, JSON.stringify(criteriaList.value))
    }
  } catch { criteriaList.value = [] }
}

const openAddDialog = () => { isEdit.value = false; editId.value = null; currentCriteria.value = { name: '', criteria: [{ name: '', weight: 0.33 }] }; dialogVisible.value = true }
const openEditDialog = (row: any) => { isEdit.value = true; editId.value = row.id; currentCriteria.value = JSON.parse(JSON.stringify(row)); dialogVisible.value = true }
const addCriterion = () => { currentCriteria.value.criteria.push({ name: '', weight: 0.25 }) }
const removeCriterion = (index: number) => {
  if (currentCriteria.value.criteria.length <= 1) { ElMessage.warning('至少保留一个指标'); return }
  currentCriteria.value.criteria.splice(index, 1)
}

const handleSave = () => {
  if (totalWeight.value !== 1) { ElMessage.warning('权重总和必须为100%'); return }
  let list = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]')
  if (isEdit.value) {
    const idx = list.findIndex((c: any) => c.id === editId.value)
    if (idx !== -1) list[idx] = { ...currentCriteria.value, id: editId.value }
  } else {
    const maxId = list.length ? Math.max(...list.map((c: any) => c.id)) : 0
    list.push({ ...currentCriteria.value, id: maxId + 1 })
  }
  localStorage.setItem(STORAGE_KEY, JSON.stringify(list))
  loadCriteria()
  dialogVisible.value = false
  ElMessage.success(isEdit.value ? '编辑成功' : '新增成功')
}

const handleDelete = async (id: number) => {
  await ElMessageBox.confirm('确定删除该评价标准吗？', '提示', { type: 'warning' })
  let list = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]')
  list = list.filter((c: any) => c.id !== id)
  localStorage.setItem(STORAGE_KEY, JSON.stringify(list))
  loadCriteria()
  ElMessage.success('删除成功')
}

onMounted(() => { loadCriteria() })
</script>
