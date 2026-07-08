<template>
  <div>
    <h2>代码查重</h2>
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <h3>单文件查重</h3>
          <el-select v-model="selectedId" placeholder="选择提交记录" style="width:100%;margin-bottom:16px" filterable>
            <el-option v-for="s in submissions" :key="s.id" :label="s.fileName + ' - ' + getProjectName(s.projectId)" :value="s.id" />
          </el-select>
          <el-button type="primary" :loading="checking" :disabled="!selectedId" @click="checkSingle">查重检测</el-button>
          <el-table v-if="singleResult.length" :data="singleResult" stripe style="margin-top:16px">
            <el-table-column prop="file" label="相似文件" min-width="160" />
            <el-table-column prop="similarity" label="相似度" width="120">
              <template #default="{ row }">
                <el-tag :type="row.similarity >= 80 ? 'danger' : row.similarity >= 60 ? 'warning' : 'info'">{{ row.similarity }}%</el-tag>
              </template>
            </el-table-column>
          </el-table>
          <div v-if="singleAvg > 0" style="margin-top:12px">
            平均相似度：<el-tag :type="singleAvg >= 80 ? 'danger' : singleAvg >= 60 ? 'warning' : 'info'">{{ singleAvg }}%</el-tag>
          </div>
          <el-empty v-if="!singleResult.length && !checking" description="选择提交记录后点击查重检测" />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <h3>全局查重</h3>
          <el-button type="warning" :loading="checkingAll" @click="checkAll">检测全部相似对</el-button>
          <el-table v-if="allPairs.length" :data="allPairs" stripe style="margin-top:16px">
            <el-table-column prop="file1" label="文件1" min-width="130" />
            <el-table-column prop="file2" label="文件2" min-width="130" />
            <el-table-column prop="similarity" label="相似度" width="120">
              <template #default="{ row }">
                <el-tag :type="row.similarity >= 80 ? 'danger' : row.similarity >= 60 ? 'warning' : 'info'">{{ row.similarity }}%</el-tag>
              </template>
            </el-table-column>
          </el-table>
          <div v-if="allTotal" style="margin-top:12px">共发现 {{ allTotal }} 对相似提交</div>
          <el-empty v-if="!allPairs.length && !checkingAll" description="点击按钮检测全部相似对" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getSubmissions, getProjects, checkPlagiarism, checkAllPlagiarism } from '../api/submissions'

const submissions = ref<any[]>([])
const projects = ref<any[]>([])
const selectedId = ref<number | null>(null)
const checking = ref(false)
const checkingAll = ref(false)
const singleResult = ref<any[]>([])
const singleAvg = ref(0)
const allPairs = ref<any[]>([])
const allTotal = ref(0)

const getProjectName = (id: number | null) => {
  const p = projects.value.find((p: any) => p.id === id)
  return p ? p.name : '未选择'
}

const checkSingle = async () => {
  if (!selectedId.value) return
  checking.value = true
  try {
    const res: any = await checkPlagiarism(selectedId.value)
    singleResult.value = res.items || []
    singleAvg.value = res.similarity || 0
  } catch {
    ElMessage.error('查重失败')
  } finally { checking.value = false }
}

const checkAll = async () => {
  checkingAll.value = true
  try {
    const res: any = await checkAllPlagiarism()
    allPairs.value = res.pairs || []
    allTotal.value = res.total || 0
  } catch {
    ElMessage.error('全局查重失败')
  } finally { checkingAll.value = false }
}

onMounted(async () => {
  try {
    const [sRes, pRes]: any = await Promise.all([getSubmissions(), getProjects()])
    submissions.value = (sRes.items || [])
    projects.value = (pRes as any[]) || []
  } catch { /* ignore */ }
})
</script>
