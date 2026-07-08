<template>
  <div>
    <h2>成果上传</h2>
    <el-card>
      <el-tabs v-model="activeTab">
        <el-tab-pane label="文件上传" name="file">
          <el-form :model="form" label-width="100px">
            <el-form-item label="选择项目">
              <el-select v-model="form.projectId" placeholder="请选择实训项目">
                <el-option v-for="p in projects" :key="p.id" :label="p.name" :value="p.id" />
              </el-select>
            </el-form-item>
            <el-form-item label="上传文件">
              <el-upload
                drag
                :http-request="customUpload"
                :before-upload="beforeUpload"
                :on-success="onSuccess"
                :on-error="onError"
                :file-list="fileList"
                multiple>
                <div style="padding: 20px">
                  <el-icon :size="50"><Upload /></el-icon>
                  <div>拖拽文件到此处，或<em>点击上传</em></div>
                  <div style="color:#999;font-size:12px">支持 Word/PDF/图片/代码文件，单个不超过50MB</div>
                </div>
              </el-upload>
            </el-form-item>
          </el-form>
        </el-tab-pane>
        <el-tab-pane label="Git 地址提交" name="git">
          <el-form :model="form" label-width="100px">
            <el-form-item label="选择项目">
              <el-select v-model="form.projectId" placeholder="请选择实训项目">
                <el-option v-for="p in projects" :key="p.id" :label="p.name" :value="p.id" />
              </el-select>
            </el-form-item>
            <el-form-item label="Git 地址">
              <el-input v-model="gitUrl" placeholder="https://github.com/user/repo.git" clearable />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="submittingGit" :disabled="!form.projectId || !gitUrl" @click="handleSubmitGit">提交 Git 地址</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>
    </el-card>
    <el-card style="margin-top:20px">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:15px">
        <h3 style="margin:0">上传记录</h3>
        <el-button size="small" @click="loadSubmissions">
          <el-icon><Refresh /></el-icon>刷新
        </el-button>
      </div>
      <el-table :data="sortedRecords" stripe>
        <el-table-column type="index" label="#" width="60" align="center" />
        <el-table-column prop="fileName" label="文件名" min-width="150" />
        <el-table-column label="项目" min-width="150">
          <template #default="{ row }">
            {{ getProjectName(row.projectId) }}
          </template>
        </el-table-column>
        <el-table-column prop="uploadTime" label="上传时间" width="180" />
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.evaluated ? 'success' : 'warning'" size="small">{{ row.evaluated ? '已评价' : '待评价' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" align="center" v-if="!auth.isStudent()">
          <template #default="{ row }">
            <el-button v-if="row.evaluated" size="small" type="primary" @click="viewReport(row)">查看报告</el-button>
            <el-button v-else size="small" type="warning" @click="startEvaluate(row)">开始评价</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="reportVisible" title="实训评价报告" width="900px" top="3vh">
      <div v-loading="loadingReport" style="max-height:75vh;overflow:auto;padding:20px;background:#fff">
        <div style="text-align:center;margin-bottom:25px;border-bottom:2px solid #409EFF;padding-bottom:15px">
          <h2 style="color:#333;margin:0;font-size:20px">实训教学评价报告</h2>
          <p style="color:#666;margin:8px 0 0;font-size:13px">学生：{{ reportStudentName }} | 项目：{{ reportProjectName }} | 提交时间：{{ reportSubmitTime }}</p>
        </div>
        <div style="text-align:center;margin:20px 0;padding:20px;background:#f5f7fa;border-radius:8px">
          <div style="font-size:48px;font-weight:bold;color:#409EFF">{{ reportResult.total_score }}</div>
          <div style="color:#666;margin-top:5px">综合得分</div>
        </div>
        <h3 style="color:#333;margin-bottom:15px">一、各维度评分</h3>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="代码质量">{{ reportResult.code_quality }} / 100</el-descriptions-item>
          <el-descriptions-item label="文档规范">{{ reportResult.doc_standard }} / 100</el-descriptions-item>
          <el-descriptions-item label="功能实现">{{ reportResult.func_achieve }} / 100</el-descriptions-item>
          <el-descriptions-item label="逻辑设计">{{ reportResult.logic_design ?? '-' }} / 100</el-descriptions-item>
          <el-descriptions-item label="创新性">{{ reportResult.innovation ?? '-' }} / 100</el-descriptions-item>
          <el-descriptions-item label="AI 评分">
            <el-tag :type="(reportResult.ai_score || 0) >= 80 ? 'success' : (reportResult.ai_score || 0) >= 60 ? 'warning' : 'danger'">{{ reportResult.ai_score || 0 }} / 100</el-tag>
          </el-descriptions-item>
        </el-descriptions>
        <h3 style="color:#333;margin:20px 0 15px">二、AI 评价</h3>
        <el-card shadow="never" style="background:#f5f7fa"><p style="margin:0;line-height:1.8">{{ reportResult.feedback }}</p></el-card>
        <h3 v-if="reportResult.teacher_score !== null && reportResult.teacher_score !== undefined" style="color:#E6A23C;margin:20px 0 15px">三、教师主观评分</h3>
        <el-descriptions v-if="reportResult.teacher_score !== null && reportResult.teacher_score !== undefined" :column="2" border>
          <el-descriptions-item label="创新性">
            <el-rate :model-value="reportResult.teacher_innovation || 0" :max="5" disabled show-text />
          </el-descriptions-item>
          <el-descriptions-item label="团队协作">
            <el-rate :model-value="reportResult.teacher_teamwork || 0" :max="5" disabled show-text />
          </el-descriptions-item>
          <el-descriptions-item label="完整度">
            <el-rate :model-value="reportResult.teacher_completeness || 0" :max="5" disabled show-text />
          </el-descriptions-item>
          <el-descriptions-item label="教师评分">
            <el-tag type="warning">{{ reportResult.teacher_score }} / 100</el-tag>
          </el-descriptions-item>
          <el-descriptions-item v-if="reportResult.teacher_comment" label="教师评语" span="2">
            {{ reportResult.teacher_comment }}
          </el-descriptions-item>
        </el-descriptions>
        <h3 style="color:#f56c6c;margin:20px 0 15px">四、代码逻辑漏洞检测</h3>
        <el-table :data="reportResult.vulnerabilities || []" stripe border v-if="reportResult.vulnerabilities && reportResult.vulnerabilities.length">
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
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getSubmissions, getProjects, submitGitUrl, uploadFile, getEvaluation, downloadSubmissionReport } from '../api/submissions'
import type { Submission, Project, Evaluation } from '../types'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()

const form = ref({ projectId: null as number | null })
const fileList = ref([])
const records = ref<Submission[]>([])
const projects = ref<Project[]>([])
const activeTab = ref('file')
const gitUrl = ref('')
const submittingGit = ref(false)

const sortedRecords = computed(() => {
  return [...records.value].sort((a, b) => {
    if (a.evaluated === b.evaluated) return 0
    return a.evaluated ? 1 : -1
  })
})

const reportVisible = ref(false)
const loadingReport = ref(false)
const reportStudentName = ref('')
const reportProjectName = ref('')
const reportSubmitTime = ref('')
const reportResult = ref<Evaluation>({} as Evaluation)
const currentReportRow = ref<Submission | null>(null)

const getProjectName = (id: number | null) => {
  const p = projects.value.find(p => p.id === id)
  return p ? p.name : '未选择'
}

const loadSubmissions = async () => {
  try {
    const res: any = await getSubmissions()
    records.value = ((res.items || []) as Submission[]) || []
  } catch { records.value = [] }
}

const loadProjects = async () => {
  try {
    const res: any = await getProjects()
    projects.value = (res as Project[]) || []
  } catch { projects.value = [] }
}

const viewReport = async (row: Submission) => {
  currentReportRow.value = row
  reportStudentName.value = row.studentName
  reportProjectName.value = getProjectName(row.projectId)
  reportSubmitTime.value = row.uploadTime
  reportResult.value = {} as Evaluation
  reportVisible.value = true
  loadingReport.value = true
  try {
    const res: any = await getEvaluation(row.id)
    reportResult.value = res as Evaluation
  } catch {
    ElMessage.error('获取评价报告失败')
    reportResult.value = {} as Evaluation
  } finally { loadingReport.value = false }
}

const downloadReport = async (type: string) => {
  if (!currentReportRow.value?.id) { ElMessage.warning('请先查看评价报告'); return }
  const downloading = ElMessage({
    message: `${type === 'excel' ? 'Excel' : 'PDF'} 正在生成中，请稍候...`,
    type: 'info',
    duration: 0,
  })
  try {
    const res: any = await downloadSubmissionReport(currentReportRow.value.id, type as 'excel' | 'pdf')
    const blob = new Blob([res], { type: type === 'excel' ? 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' : 'application/pdf' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `评价报告_${currentReportRow.value.fileName}.${type === 'excel' ? 'xlsx' : 'pdf'}`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    window.URL.revokeObjectURL(url)
    ElMessage.success(`${type === 'excel' ? 'Excel' : 'PDF'} 下载完成`)
  } catch {
    ElMessage.error('下载失败')
  } finally {
    downloading.close()
  }
}

const startEvaluate = (row: Submission) => {
  router.push('/evaluate?id=' + row.id)
}

const beforeUpload = (file: File) => {
  if (!form.value.projectId) {
    ElMessage.warning('请先选择项目')
    return false
  }
  const codeExtensions = ['.js', '.ts', '.jsx', '.tsx', '.py', '.java', '.cpp', '.c', '.h', '.go', '.rs', '.php', '.rb', '.swift', '.kt', '.html', '.css', '.scss', '.json', '.xml', '.yaml', '.yml', '.sql', '.sh', '.bat', '.md', '.txt']
  const types = ['application/pdf', 'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'image/png', 'image/jpeg']
  const ext = '.' + file.name.split('.').pop()!.toLowerCase()
  if (!types.includes(file.type) && !codeExtensions.includes(ext)) {
    ElMessage.error('只支持 PDF/Word/图片/代码文件')
    return false
  }
  return true
}

const onSuccess = () => { ElMessage.success('上传成功'); loadSubmissions() }
const onError = (err: any) => {
  const errObj = err?.response?.data || err
  const msg = errObj?.detail || err?.message || ''
  if (msg.includes('timeout') || msg.includes('超时') || err?.code === 'ECONNABORTED') {
    ElMessage.error('请求超时，请确认后端服务已启动 (端口 8000)')
  } else if (msg.includes('401') || msg.includes('未登录')) {
    ElMessage.error('登录已过期，请重新登录')
  } else {
    ElMessage.error(msg || '上传失败')
  }
}

const customUpload = async (options: any) => {
  if (!form.value.projectId) { ElMessage.warning('请先选择项目'); return }
  const formData = new FormData()
  formData.append('file', options.file)
  formData.append('project_id', String(form.value.projectId))
  try {
    const res = await uploadFile(formData)
    options.onSuccess(res, options.file)
  } catch (err: any) {
    options.onError(err)
  }
}

const handleSubmitGit = async () => {
  if (!form.value.projectId || !gitUrl.value) return
  submittingGit.value = true
  try {
    await submitGitUrl({ project_id: form.value.projectId, git_url: gitUrl.value })
    ElMessage.success('Git 地址提交成功')
    gitUrl.value = ''
    loadSubmissions()
  } catch {
    ElMessage.error('Git 地址提交失败')
  } finally { submittingGit.value = false }
}

onMounted(() => {
  loadSubmissions()
  loadProjects()
})
</script>
