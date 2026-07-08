<template>
  <div>
    <h2 style="margin-top:0">工作台</h2>

    <!-- Stats row -->
    <div style="display:flex;gap:16px;margin-bottom:24px">
      <div v-for="s in stats" :key="s.title" style="flex:1;min-width:0">
        <el-card shadow="hover" @click="s.action ? $router.push(s.action) : null" :style="s.action ? 'cursor:pointer' : ''">
          <el-statistic :title="s.title" :value="s.value">
            <template #prefix>
              <el-icon :color="s.color" :size="22"><component :is="s.icon" /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </div>
    </div>

    <el-row :gutter="20">
      <!-- 快捷操作 -->
      <el-col :span="12" style="margin-bottom:20px">
        <el-card style="height:100%">
          <template #header><span style="font-weight:bold;font-size:16px">快捷操作</span></template>
          <el-row :gutter="12">
            <el-col :span="8" v-for="act in quickActions" :key="act.title" style="margin-bottom:12px">
              <el-card shadow="hover" :body-style="{ padding: '14px 8px', cursor: 'pointer', textAlign: 'center' }" @click="$router.push(act.path)">
                <el-icon :size="24" :color="act.color"><component :is="act.icon" /></el-icon>
                <div style="margin-top:6px;font-size:13px;font-weight:500">{{ act.title }}</div>
              </el-card>
            </el-col>
          </el-row>
        </el-card>
      </el-col>

      <!-- 最近评价 -->
      <el-col :span="12" style="margin-bottom:20px">
        <el-card style="height:100%">
          <template #header>
            <div style="display:flex;justify-content:space-between;align-items:center">
              <span style="font-weight:bold;font-size:16px">最近评价</span>
              <el-tag type="info" size="small">{{ recentEvaluations.length }} 条</el-tag>
            </div>
          </template>
          <el-table :data="recentEvaluations" stripe v-loading="loading" empty-text="暂无评价记录" size="small">
            <el-table-column prop="studentName" label="学生" min-width="90" />
            <el-table-column prop="fileName" label="文件" min-width="120" />
            <el-table-column prop="totalScore" label="总分" width="60" align="center">
              <template #default="{ row }">
                <el-tag :type="row.totalScore >= 80 ? 'success' : row.totalScore >= 60 ? 'warning' : 'danger'" size="small">{{ row.totalScore }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="submitTime" label="时间" width="120" />
            <el-table-column label="操作" width="70" align="center">
              <template #default="{ row }">
                <el-button size="small" type="primary" link @click="$router.push('/evaluate?id=' + row.submissionId)">查看</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <!-- 待办事项 -->
      <el-col :span="12" style="margin-bottom:20px">
        <el-card style="height:100%">
          <template #header>
            <div style="display:flex;justify-content:space-between;align-items:center">
              <span style="font-weight:bold;font-size:16px">待办事项</span>
              <el-tag type="warning" size="small">{{ pendingEvaluations.length }} 项</el-tag>
            </div>
          </template>
          <div v-loading="loading">
            <div v-for="item in pendingEvaluations" :key="item.id" style="display:flex;align-items:center;justify-content:space-between;padding:10px 0;border-bottom:1px solid #f0f0f0">
              <div style="flex:1;overflow:hidden;min-width:0">
                <div style="font-weight:500;font-size:14px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{{ item.fileName }}</div>
                <div style="font-size:12px;color:#999;margin-top:3px">
                  <el-icon><User /></el-icon> {{ item.studentName }}
                  <el-icon style="margin-left:8px"><Clock /></el-icon> {{ item.submitTime }}
                </div>
              </div>
              <el-button size="small" type="primary" @click="$router.push('/evaluate?id=' + item.id)" style="margin-left:10px;flex-shrink:0">去评价</el-button>
            </div>
            <el-empty v-if="pendingEvaluations.length === 0" description="暂无待办事项" :image-size="60" />
          </div>
        </el-card>
      </el-col>

      <!-- 系统通知 -->
      <el-col :span="12" style="margin-bottom:20px">
        <el-card style="height:100%">
          <template #header><span style="font-weight:bold;font-size:16px">系统通知</span></template>
          <div v-loading="loading">
            <div v-for="n in notifications" :key="n.id" style="padding:10px 0;border-bottom:1px solid #f0f0f0">
              <div style="display:flex;align-items:flex-start;gap:8px">
                <el-tag :type="n.action === '评价' ? 'success' : n.action === '上传' ? 'primary' : 'info'" size="small" style="flex-shrink:0">{{ n.action }}</el-tag>
                <div style="flex:1;font-size:13px;line-height:1.5">{{ n.detail || n.action }}</div>
              </div>
              <div style="font-size:12px;color:#999;margin-top:4px;padding-left:52px">
                <el-icon><User /></el-icon> {{ n.username }} &nbsp; <el-icon><Clock /></el-icon> {{ n.time }}
              </div>
            </div>
            <el-empty v-if="notifications.length === 0" description="暂无通知" :image-size="60" />
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { getWorkbench } from '../api/dashboard'

const loading = ref(false)
const recentEvaluations = ref<any[]>([])
const pendingEvaluations = ref<any[]>([])
const notifications = ref<any[]>([])

const stats = reactive([
  { title: '实训项目', value: 0, icon: 'DataAnalysis', color: '#409EFF', action: '/admin/projects' },
  { title: '提交总数', value: 0, icon: 'Upload', color: '#67C23A', action: '/upload' },
  { title: '已评价', value: 0, icon: 'Checked', color: '#E6A23C', action: '/upload' },
  { title: '待评价', value: 0, icon: 'Warning', color: '#F56C6C', action: '/upload' },
  { title: '平均分', value: 0, icon: 'TrendCharts', color: '#9B59B6', action: '/report' },
])

const quickActions = [
  { title: '成果上传', icon: 'Upload', path: '/upload', color: '#409EFF' },
  { title: '智能评价', icon: 'Checked', path: '/evaluate', color: '#67C23A' },
  { title: '评价标准', icon: 'Setting', path: '/criteria', color: '#E6A23C' },
  { title: '报表导出', icon: 'Document', path: '/report', color: '#9B59B6' },
  { title: '代码查重', icon: 'Warning', path: '/plagiarism', color: '#E74C3C' },
  { title: '项目管理', icon: 'Folder', path: '/admin/projects', color: '#00BCD4' },
]

let timer: number | null = null

const loadData = async () => {
  loading.value = true
  try {
    const res: any = await getWorkbench()
    stats[0].value = res.stats.projectCount
    stats[1].value = res.stats.submissionCount
    stats[2].value = res.stats.evaluatedCount
    stats[3].value = res.stats.pendingCount
    stats[4].value = res.stats.avgScore
    recentEvaluations.value = res.recentEvaluations || []
    pendingEvaluations.value = res.pendingEvaluations || []
    notifications.value = res.notifications || []
  } catch {
    // use defaults
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadData()
  timer = window.setInterval(loadData, 30000)
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>
