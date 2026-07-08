<template>
  <div>
    <h2>智能评价</h2>
    <el-row :gutter="20">
      <el-col :span="10">
        <el-card>
          <h3>选择提交记录</h3>
          <el-select v-model="submissionId" placeholder="请选择提交记录" style="width:100%;margin-bottom:20px" @change="loadSubmissionInfo">
            <el-option v-for="item in submissionList" :key="item.id" :label="item.fileName + ' - ' + getProjectName(item.projectId)" :value="item.id" />
          </el-select>
          <div v-if="currentSubmission" style="margin-bottom:20px;padding:10px;background:#f5f7fa;border-radius:4px">
            <p style="margin:5px 0"><strong>文件名：</strong>{{ currentSubmission.fileName }}</p>
            <p style="margin:5px 0"><strong>项目：</strong>{{ getProjectName(currentSubmission.projectId) }}</p>
            <p style="margin:5px 0"><strong>上传时间：</strong>{{ currentSubmission.uploadTime }}</p>
          </div>
          <h3>评价标准配置</h3>
          <el-form label-width="140px">
            <el-form-item label="代码质量权重">
              <div style="display:flex;align-items:center;width:100%">
                <el-slider v-model="weights.code_quality" :max="1" :step="0.05" show-stops style="flex:1" />
                <span style="margin-left:12px;min-width:45px;font-weight:bold;color:#409EFF">{{ (weights.code_quality * 100).toFixed(0) }}%</span>
              </div>
            </el-form-item>
            <el-form-item label="文档规范权重">
              <div style="display:flex;align-items:center;width:100%">
                <el-slider v-model="weights.doc_standard" :max="1" :step="0.05" show-stops style="flex:1" />
                <span style="margin-left:12px;min-width:45px;font-weight:bold;color:#67C23A">{{ (weights.doc_standard * 100).toFixed(0) }}%</span>
              </div>
            </el-form-item>
            <el-form-item label="功能实现权重">
              <div style="display:flex;align-items:center;width:100%">
                <el-slider v-model="weights.func_achieve" :max="1" :step="0.05" show-stops style="flex:1" />
                <span style="margin-left:12px;min-width:45px;font-weight:bold;color:#E6A23C">{{ (weights.func_achieve * 100).toFixed(0) }}%</span>
              </div>
            </el-form-item>
            <el-form-item label="逻辑设计权重">
              <div style="display:flex;align-items:center;width:100%">
                <el-slider v-model="weights.logic_design" :max="1" :step="0.05" show-stops style="flex:1" />
                <span style="margin-left:12px;min-width:45px;font-weight:bold;color:#9B59B6">{{ (weights.logic_design * 100).toFixed(0) }}%</span>
              </div>
            </el-form-item>
            <el-form-item label="创新性权重">
              <div style="display:flex;align-items:center;width:100%">
                <el-slider v-model="weights.innovation" :max="1" :step="0.05" show-stops style="flex:1" />
                <span style="margin-left:12px;min-width:45px;font-weight:bold;color:#E74C3C">{{ (weights.innovation * 100).toFixed(0) }}%</span>
              </div>
            </el-form-item>
            <el-divider />
            <div style="text-align:center;margin-bottom:16px">
              <span style="font-size:16px;font-weight:bold">权重总和：</span>
              <el-tag :type="weightSum === 1 ? 'success' : 'danger'" size="large" style="font-size:16px">
                {{ (weightSum * 100).toFixed(0) }}%
              </el-tag>
              <span v-if="weightSum !== 1" style="margin-left:8px;color:#E74C3C;font-size:13px">（总和需等于 100%）</span>
            </div>
            <el-button type="primary" :loading="loading" style="width:100%" :disabled="weightSum !== 1" @click="startEvaluate">开始智能评价</el-button>
          </el-form>
        </el-card>
        <el-card style="margin-top:20px">
          <h3>教师主观评分</h3>
          <el-form label-width="120px" v-if="result">
            <el-form-item label="创新性">
              <el-rate v-model="teacherScore.innovation" :max="5" show-text />
            </el-form-item>
            <el-form-item label="团队协作">
              <el-rate v-model="teacherScore.teamwork" :max="5" show-text />
            </el-form-item>
            <el-form-item label="文档完整性">
              <el-rate v-model="teacherScore.completeness" :max="5" show-text />
            </el-form-item>
            <el-form-item label="教师评分">
              <el-input-number v-model="teacherScore.manual" :min="0" :max="100" />
            </el-form-item>
            <el-form-item label="评语">
              <el-input v-model="teacherScore.comment" type="textarea" :rows="4" placeholder="请输入教师评语" />
            </el-form-item>
            <el-button type="warning" @click="saveTeacherScoreFn" :loading="saving">保存主观评分</el-button>
          </el-form>
        </el-card>
      </el-col>
      <el-col :span="14">
        <el-card v-if="result">
          <h3>评价结果
            <el-tag v-if="result.ai_enabled" type="success" size="small" style="margin-left:8px">AI 大模型</el-tag>
            <el-tag v-else type="info" size="small" style="margin-left:8px">规则引擎</el-tag>
          </h3>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="代码质量">{{ result.code_quality }} / 100</el-descriptions-item>
            <el-descriptions-item label="文档规范">{{ result.doc_standard }} / 100</el-descriptions-item>
            <el-descriptions-item label="功能实现">{{ result.func_achieve }} / 100</el-descriptions-item>
            <el-descriptions-item label="逻辑设计">{{ result.logic_design }} / 100</el-descriptions-item>
            <el-descriptions-item label="创新性">{{ result.innovation }} / 100</el-descriptions-item>
            <el-descriptions-item label="AI 评分">
              <el-tag :type="result.ai_score >= 80 ? 'success' : result.ai_score >= 60 ? 'warning' : 'danger'">{{ result.ai_score }} / 100</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="代码复杂度">{{ result.complexity }}</el-descriptions-item>
            <el-descriptions-item label="总分" span="2">
              <el-tag type="success" size="large">{{ result.total_score }}</el-tag>
            </el-descriptions-item>
          </el-descriptions>
          <div v-if="result.ai_factors && result.ai_factors.length" style="margin-top:12px">
            <h4>AI 分析因子 <el-tag v-if="result.ai_enabled" size="small" type="success">LLM</el-tag></h4>
            <el-tag v-for="(f, i) in result.ai_factors" :key="i" style="margin:4px" type="info">{{ f[0] }} (+{{ f[1] }})</el-tag>
          </div>
          <h4 style="margin-top:20px">AI 评语</h4>
          <el-card shadow="never" style="background:#f5f7fa">{{ result.feedback }}</el-card>
        </el-card>
        <el-card style="margin-top:20px" v-if="result && result.vulnerabilities && result.vulnerabilities.length">
          <h3 style="color:#f56c6c">逻辑漏洞检测</h3>
          <el-table :data="result.vulnerabilities" stripe>
            <el-table-column type="index" label="#" width="60" />
            <el-table-column prop="location" label="漏洞位置" min-width="120" />
            <el-table-column prop="type" label="类型" width="120">
              <template #default="{ row }">
                <el-tag :type="row.type === '严重' ? 'danger' : row.type === '警告' ? 'warning' : 'info'" size="small">{{ row.type }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="description" label="漏洞描述" min-width="200" />
            <el-table-column prop="suggestion" label="建议" min-width="180" />
          </el-table>
        </el-card>
        <el-card v-else>
          <el-empty description="选择提交记录后点击开始评价" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getSubmissions, getProjects, evaluate, saveTeacherScore } from '../api/submissions'
import type { Submission, Evaluation } from '../types'

const route = useRoute()
const submissionList = ref<Submission[]>([])
const projects = ref<any[]>([])
const submissionId = ref<number | null>(null)
const currentSubmission = ref<Submission | null>(null)
const loading = ref(false)
const saving = ref(false)
const result = ref<Evaluation | null>(null)
const weights = reactive({ code_quality: 0.4, doc_standard: 0.2, func_achieve: 0.2, logic_design: 0.1, innovation: 0.1 })

const weightSum = computed(() => {
  return weights.code_quality + weights.doc_standard + weights.func_achieve + weights.logic_design + weights.innovation
})
const teacherScore = reactive({ innovation: 0, teamwork: 0, completeness: 0, manual: 0, comment: '' })

const getProjectName = (id: number | null) => {
  const p = projects.value.find((p: any) => p.id === id)
  return p ? p.name : '未选择'
}

const loadSubmissions = async () => {
  try {
    const [sRes, pRes]: any = await Promise.all([getSubmissions(), getProjects()])
    submissionList.value = (sRes.items as Submission[]) || []
    projects.value = (pRes as any[]) || []
    if (route.query.id) {
      submissionId.value = parseInt(route.query.id as string)
      loadSubmissionInfo()
    }
  } catch { /* ignore */ }
}

const loadSubmissionInfo = () => {
  currentSubmission.value = submissionList.value.find(s => s.id === submissionId.value) || null
  result.value = null
}

const startEvaluate = async () => {
  if (!submissionId.value) { ElMessage.warning('请先选择提交记录'); return }
  loading.value = true
  try {
    const res: any = await evaluate({ submission_id: submissionId.value, criteria: { weights: { ...weights } } })
    result.value = res as Evaluation
    localStorage.setItem('evaluated_' + submissionId.value, 'true')
    ElMessage.success('评价完成')
  } catch {
    ElMessage.error('评价失败')
  } finally { loading.value = false }
}

const saveTeacherScoreFn = async () => {
  if (!submissionId.value) return
  saving.value = true
  try {
    await saveTeacherScore({ submission_id: submissionId.value, ...teacherScore })
    ElMessage.success('主观评分已保存')
  } catch { /* handled */ }
  finally { saving.value = false }
}

onMounted(() => { loadSubmissions() })
</script>
