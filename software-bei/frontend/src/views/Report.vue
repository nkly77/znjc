<template>
  <div>
    <h2>实训评价报告</h2>
    <el-card>
      <el-form>
        <div style="display:flex;align-items:center;flex-wrap:wrap;gap:10px">
          <span style="color:#666;font-size:14px">选择项目：</span>
          <el-select v-model="projectId" placeholder="请选择项目" style="width:280px">
            <el-option v-for="p in projects" :key="p.id" :label="p.name" :value="p.id" />
          </el-select>
          <el-button type="primary" @click="loadReport">生成报表</el-button>
          <el-button type="success" @click="downloadExcel" :disabled="!hasData">导出 Excel</el-button>
          <el-button type="danger" @click="downloadPDF" :disabled="!hasData">导出 PDF</el-button>
        </div>
      </el-form>
    </el-card>
    <el-row :gutter="20" style="margin-top:20px">
      <el-col :span="6" v-for="card in summaryCards" :key="card.title">
        <el-card shadow="hover">
          <el-statistic :title="card.title" :value="card.value" :value-style="{ color: card.color }">
            <template #prefix><el-icon :size="20"><component :is="card.icon" /></el-icon></template>
          </el-statistic>
        </el-card>
      </el-col>
    </el-row>
    <el-row :gutter="20" style="margin-top:20px">
      <el-col :span="12"><el-card><h3>各维度平均分</h3><div ref="barChartRef" style="width:100%;height:350px"></div></el-card></el-col>
      <el-col :span="12"><el-card><h3>分数分布</h3><div ref="pieChartRef" style="width:100%;height:350px"></div></el-card></el-col>
    </el-row>
    <el-card style="margin-top:20px">
      <h3>评价数据明细</h3>
      <el-table :data="tableData" stripe v-loading="loading">
        <el-table-column type="index" label="#" width="60" />
        <el-table-column prop="student" label="学生" />
        <el-table-column prop="code_quality" label="代码质量" width="120">
          <template #default="{ row }"><el-progress :percentage="row.code_quality" :color="getProgressColor(row.code_quality)" /></template>
        </el-table-column>
        <el-table-column prop="doc_standard" label="文档规范" width="120">
          <template #default="{ row }"><el-progress :percentage="row.doc_standard" :color="getProgressColor(row.doc_standard)" /></template>
        </el-table-column>
        <el-table-column prop="func_achieve" label="功能实现" width="120">
          <template #default="{ row }"><el-progress :percentage="row.func_achieve" :color="getProgressColor(row.func_achieve)" /></template>
        </el-table-column>
        <el-table-column prop="total" label="总分" width="100">
          <template #default="{ row }"><el-tag :type="row.total >= 85 ? 'success' : row.total >= 70 ? 'warning' : 'danger'">{{ row.total }}</el-tag></template>
        </el-table-column>
        <el-table-column prop="rank" label="排名" width="80" />
      </el-table>
    </el-card>
    <el-card style="margin-top:20px">
      <h3>逻辑漏洞汇总</h3>
      <el-table :data="vulnerabilityData" stripe v-loading="loading">
        <el-table-column type="index" label="#" width="60" />
        <el-table-column prop="student" label="学生" width="100" />
        <el-table-column prop="location" label="漏洞位置" min-width="150" />
        <el-table-column prop="type" label="类型" width="100">
          <template #default="{ row }"><el-tag :type="row.type === '严重' ? 'danger' : row.type === '警告' ? 'warning' : 'info'" size="small">{{ row.type }}</el-tag></template>
        </el-table-column>
        <el-table-column prop="description" label="漏洞描述" min-width="200" />
        <el-table-column prop="suggestion" label="修复建议" min-width="200" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick, onUnmounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { getProjects, exportExcel, exportPdf, getReportData } from '../api/submissions'
import { getProgressColor } from '../utils/constants'

const loading = ref(false)
const hasData = ref(false)
const projectId = ref(1)
const projects = ref<any[]>([])
const barChartRef = ref<HTMLDivElement | null>(null)
const pieChartRef = ref<HTMLDivElement | null>(null)
const tableData = ref<any[]>([])
const vulnerabilityData = ref<any[]>([])

const summaryCards = ref([
  { title: '提交总数', value: 0, icon: 'Upload', color: '#409EFF' },
  { title: '已评价', value: 0, icon: 'Checked', color: '#67C23A' },
  { title: '平均分', value: 0, icon: 'TrendCharts', color: '#E6A23C' },
  { title: '代码质量均分', value: 0, icon: 'DataAnalysis', color: '#9B59B6' },
])

let barChart: echarts.ECharts | null = null
let pieChart: echarts.ECharts | null = null

const initCharts = () => {
  if (!tableData.value.length) return
  nextTick(() => {
    barChart?.dispose(); pieChart?.dispose()
    barChart = echarts.init(barChartRef.value!)
    const students = tableData.value.map(d => d.student)
    barChart.setOption({
      tooltip: { trigger: 'axis' }, legend: { data: ['代码质量', '文档规范', '功能实现'] },
      xAxis: { type: 'category', data: students },
      yAxis: { type: 'value', max: 100 },
      series: [
        { name: '代码质量', type: 'bar', data: tableData.value.map(d => d.code_quality), itemStyle: { color: '#409EFF' } },
        { name: '文档规范', type: 'bar', data: tableData.value.map(d => d.doc_standard), itemStyle: { color: '#67C23A' } },
        { name: '功能实现', type: 'bar', data: tableData.value.map(d => d.func_achieve), itemStyle: { color: '#E6A23C' } },
      ],
    })

    pieChart = echarts.init(pieChartRef.value!)
    pieChart.setOption({
      tooltip: { trigger: 'item' }, legend: { orient: 'vertical', left: 'left' },
      series: [{ type: 'pie', radius: '60%', data: [
        { value: distribution.good, name: '优秀(≥85)', itemStyle: { color: '#67C23A' } },
        { value: distribution.average, name: '良好(70-84)', itemStyle: { color: '#E6A23C' } },
        { value: distribution.passed, name: '及格(60-69)', itemStyle: { color: '#F56C6C' } },
        { value: distribution.failed, name: '不及格(<60)', itemStyle: { color: '#909399' } },
      ]}],
    })
  })
}

const distribution = { good: 0, average: 0, passed: 0, failed: 0 }

const loadReport = async () => {
  console.log('loadReport called, loading=', loading.value, 'projectId=', projectId.value)
  if (loading.value) return
  loading.value = true
  try {
    const res: any = await getReportData(projectId.value)
    summaryCards.value = [
      { title: '提交总数', value: res.summary.submissionCount, icon: 'Upload', color: '#409EFF' },
      { title: '已评价', value: res.summary.evaluatedCount, icon: 'Checked', color: '#67C23A' },
      { title: '平均分', value: res.summary.avgScore, icon: 'TrendCharts', color: '#E6A23C' },
      { title: '代码质量均分', value: res.summary.avgCodeQuality, icon: 'DataAnalysis', color: '#9B59B6' },
    ]
    tableData.value = res.evaluations || []
    vulnerabilityData.value = res.vulnerabilities || []
    distribution.good = res.distribution.good
    distribution.average = res.distribution.average
    distribution.passed = res.distribution.passed
    distribution.failed = res.distribution.failed
    hasData.value = res.summary.evaluatedCount > 0
    initCharts()
    ElMessage.success('报表已更新')
  } catch (e: any) {
    const msg = e?.response?.data?.detail || e?.message || '获取报表数据失败'
    ElMessage.error(msg)
  } finally {
    loading.value = false
  }
}

const downloadExcel = async () => {
  const msg = ElMessage({ message: 'Excel 正在生成中...', type: 'info', duration: 0 })
  try {
    const blob: any = await exportExcel(projectId.value)
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `实训评价报告_项目${projectId.value}.xlsx`
    document.body.appendChild(a); a.click(); document.body.removeChild(a)
    window.URL.revokeObjectURL(url)
    ElMessage.success('Excel 下载完成')
  } catch { ElMessage.error('导出失败') }
  finally { msg.close() }
}

const downloadPDF = async () => {
  const msg = ElMessage({ message: 'PDF 正在生成中...', type: 'info', duration: 0 })
  try {
    const blob: any = await exportPdf(projectId.value)
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `实训评价报告_项目${projectId.value}.pdf`
    document.body.appendChild(a); a.click(); document.body.removeChild(a)
    window.URL.revokeObjectURL(url)
    ElMessage.success('PDF 下载完成')
  } catch { ElMessage.error('导出失败') }
  finally { msg.close() }
}

const loadProjects = async () => {
  console.log('loadProjects called')
  try {
    const pRes: any = await getProjects()
    projects.value = (pRes as any[]) || []
    if (projects.value.length) {
      projectId.value = projects.value[0].id
      await loadReport()
    }
  } catch (e: any) {
    ElMessage.error('获取项目列表失败: ' + (e?.response?.data?.detail || e?.message || '未知错误'))
  }
}

watch(projectId, () => { if (projects.value.length) loadReport() })

onMounted(() => { loadProjects() })
onUnmounted(() => { barChart?.dispose(); pieChart?.dispose() })
</script>
