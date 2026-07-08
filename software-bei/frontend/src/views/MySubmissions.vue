<template>
  <div>
    <h2>我的评价</h2>
    <el-card>
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:15px">
        <h3 style="margin:0">我的提交</h3>
        <el-button size="small" @click="loadSubmissions"><el-icon><Refresh /></el-icon>刷新</el-button>
      </div>
      <el-table :data="submissions" stripe>
        <el-table-column type="index" label="#" width="60" align="center" />
        <el-table-column prop="fileName" label="文件名" min-width="150" />
        <el-table-column label="项目" min-width="150">
          <template #default="{ row }">{{ getProjectName(row.projectId) }}</template>
        </el-table-column>
        <el-table-column prop="uploadTime" label="上传时间" width="160" />
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.statusType" size="small">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" align="center">
          <template #default="{ row }">
            <el-button size="small" type="primary" @click="viewReport(row)">查看评价报告</el-button>
            <el-button size="small" @click="viewCriteria">评分标准</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-if="submissions.length === 0" description="暂无提交记录" />
    </el-card>

    <el-dialog v-model="reportVisible" title="实训评价报告" width="900px" top="3vh">
      <div v-loading="loadingReport" ref="reportContent" style="max-height:75vh;overflow:auto;padding:20px;background:#fff">
        <div style="text-align:center;margin-bottom:25px;border-bottom:2px solid #409EFF;padding-bottom:15px">
          <h2 style="color:#333;margin:0;font-size:20px">实训教学评价报告</h2>
          <p style="color:#666;margin:8px 0 0;font-size:13px">学生：{{ currentSubmission.studentName || '我' }} | 项目：{{ getProjectName(currentSubmission.projectId) }} | 提交时间：{{ currentSubmission.uploadTime }}</p>
        </div>
        <div style="text-align:center;margin:20px 0;padding:20px;background:#f5f7fa;border-radius:8px">
          <div style="font-size:48px;font-weight:bold;color:#409EFF">{{ currentResult.total_score }}</div>
          <div style="color:#666;margin-top:5px">综合得分</div>
        </div>
        <h3 style="color:#333;margin-bottom:15px">一、各维度评分</h3>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="代码质量">{{ currentResult.code_quality }} / 100</el-descriptions-item>
          <el-descriptions-item label="文档规范">{{ currentResult.doc_standard }} / 100</el-descriptions-item>
          <el-descriptions-item label="功能实现">{{ currentResult.func_achieve }} / 100</el-descriptions-item>
          <el-descriptions-item label="逻辑设计">{{ currentResult.logic_design ?? '-' }} / 100</el-descriptions-item>
          <el-descriptions-item label="创新性">{{ currentResult.innovation ?? '-' }} / 100</el-descriptions-item>
          <el-descriptions-item label="AI 评分">
            <el-tag :type="(currentResult.ai_score || 0) >= 80 ? 'success' : (currentResult.ai_score || 0) >= 60 ? 'warning' : 'danger'">{{ currentResult.ai_score || 0 }} / 100</el-tag>
          </el-descriptions-item>
        </el-descriptions>
        <h3 style="color:#333;margin:20px 0 15px">二、AI 评价</h3>
        <el-card shadow="never" style="background:#f5f7fa"><p style="margin:0;line-height:1.8">{{ currentResult.feedback }}</p></el-card>
        <h3 v-if="currentResult.teacher_score !== null && currentResult.teacher_score !== undefined" style="color:#E6A23C;margin:20px 0 15px">三、教师主观评分</h3>
        <el-descriptions v-if="currentResult.teacher_score !== null && currentResult.teacher_score !== undefined" :column="2" border>
          <el-descriptions-item label="创新性">
            <el-rate :model-value="currentResult.teacher_innovation || 0" :max="5" disabled show-text />
          </el-descriptions-item>
          <el-descriptions-item label="团队协作">
            <el-rate :model-value="currentResult.teacher_teamwork || 0" :max="5" disabled show-text />
          </el-descriptions-item>
          <el-descriptions-item label="完整度">
            <el-rate :model-value="currentResult.teacher_completeness || 0" :max="5" disabled show-text />
          </el-descriptions-item>
          <el-descriptions-item label="教师评分">
            <el-tag type="warning">{{ currentResult.teacher_score }} / 100</el-tag>
          </el-descriptions-item>
          <el-descriptions-item v-if="currentResult.teacher_comment" label="教师评语" span="2">
            {{ currentResult.teacher_comment }}
          </el-descriptions-item>
        </el-descriptions>
        <h3 style="color:#f56c6c;margin:20px 0 15px">四、代码逻辑漏洞检测</h3>
        <el-table :data="currentResult.vulnerabilities || []" stripe border v-if="currentResult.vulnerabilities && currentResult.vulnerabilities.length">
          <el-table-column type="index" label="#" width="60" align="center" />
          <el-table-column prop="location" label="漏洞位置" min-width="150" align="center" />
          <el-table-column prop="type" label="类型" width="100" align="center">
            <template #default="{ row }"><el-tag :type="row.type === '严重' ? 'danger' : row.type === '警告' ? 'warning' : 'info'" size="small">{{ row.type }}</el-tag></template>
          </el-table-column>
          <el-table-column prop="description" label="漏洞描述" min-width="200" />
          <el-table-column prop="suggestion" label="修复建议" min-width="200" />
        </el-table>
        <el-empty v-else description="未检测到逻辑漏洞" :image-size="80" />
      </div>
      <template #footer>
        <el-button @click="reportVisible = false">关闭</el-button>
        <el-button type="success" @click="downloadReport('excel')"><el-icon><Download /></el-icon>导出 Excel</el-button>
        <el-button type="danger" @click="downloadReport('pdf')"><el-icon><Download /></el-icon>导出 PDF</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="criteriaVisible" title="评分标准" width="700px" top="5vh">
      <div style="padding:10px">
        <h3 style="color:#333;margin-bottom:20px">实训项目评分标准</h3>
        <el-card shadow="never" style="margin-bottom:15px"><h4 style="margin:0 0 15px;color:#409EFF">一、代码质量（40%）</h4>
          <ul style="line-height:2;color:#666"><li>代码结构清晰，模块化设计合理（10分）</li><li>变量命名规范，注释完整（10分）</li><li>异常处理完善，健壮性好（10分）</li><li>代码风格统一，符合规范（10分）</li></ul></el-card>
        <el-card shadow="never" style="margin-bottom:15px"><h4 style="margin:0 0 15px;color:#67C23A">二、文档规范（30%）</h4>
          <ul style="line-height:2;color:#666"><li>文档结构完整，包含需求分析、设计说明（10分）</li><li>格式规范，排版清晰（10分）</li><li>包含环境配置说明和使用方法（10分）</li></ul></el-card>
        <el-card shadow="never" style="margin-bottom:15px"><h4 style="margin:0 0 15px;color:#E6A23C">三、功能实现（30%）</h4>
          <ul style="line-height:2;color:#666"><li>实现需求文档中的所有功能（10分）</li><li>界面友好，交互合理（10分）</li><li>边界情况处理完善（10分）</li></ul></el-card>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getSubmissions, getProjects, getEvaluation, downloadSubmissionReport } from '../api/submissions'
import type { Submission, Evaluation } from '../types'

const submissions = ref<Submission[]>([])
const projects = ref<any[]>([])
const reportVisible = ref(false)
const criteriaVisible = ref(false)
const currentSubmission = ref<Submission>({} as Submission)
const currentResult = ref<Evaluation>({} as Evaluation)
const loadingReport = ref(false)

const getProjectName = (id: number | null) => {
  const p = projects.value.find((p: any) => p.id === id)
  return p ? p.name : '未选择'
}

const loadSubmissions = async () => {
  try {
    const [sRes, pRes]: any = await Promise.all([getSubmissions(), getProjects()])
    submissions.value = ((sRes.items as Submission[]) || []).map(item => ({
      ...item,
      status: item.evaluated ? '已评价' : '待评价',
      statusType: item.evaluated ? 'success' : 'warning',
    }))
    projects.value = (pRes as any[]) || []
  } catch { /* ignore */ }
}

const viewReport = async (row: Submission) => {
  if (row.status === '待评价') { ElMessage.info('该提交尚未评价'); return }
  currentSubmission.value = row
  currentResult.value = {} as Evaluation
  reportVisible.value = true
  loadingReport.value = true
  try {
    const res: any = await getEvaluation(row.id)
    currentResult.value = res as Evaluation
  } catch {
    ElMessage.error('获取评价报告失败')
    currentResult.value = {} as Evaluation
  } finally { loadingReport.value = false }
}

const viewCriteria = () => { criteriaVisible.value = true }

const downloadReport = async (type: string) => {
  if (!currentSubmission.value.id) { ElMessage.warning('请先查看评价报告'); return }
  const downloading = ElMessage({
    message: `${type === 'excel' ? 'Excel' : 'PDF'} 正在生成中，请稍候...`,
    type: 'info',
    duration: 0,
  })
  try {
    const res: any = await downloadSubmissionReport(currentSubmission.value.id, type as 'excel' | 'pdf')
    const blob = new Blob([res], { type: type === 'excel' ? 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' : 'application/pdf' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `个人评价报告_${currentSubmission.value.fileName}.${type === 'excel' ? 'xlsx' : 'pdf'}`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    window.URL.revokeObjectURL(url)
    ElMessage.success(`${type === 'excel' ? 'Excel' : 'PDF'} 下载完成，文件已保存到浏览器下载目录`)
  } catch {
    ElMessage.error('下载失败，请确认该提交已被评价')
  } finally {
    downloading.close()
  }
}

onMounted(() => { loadSubmissions() })
</script>
