<template>
  <div>
    <h2>操作日志</h2>
    <el-card>
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px">
        <h3 style="margin:0">日志列表</h3>
        <el-input v-model="actionQuery" placeholder="搜索操作类型" clearable style="width:220px" @clear="currentPage=1;loadLogs()" @keyup.enter="currentPage=1;loadLogs()" />
      </div>
      <el-table :data="logs" stripe v-loading="loading">
        <el-table-column type="index" label="#" width="60" align="center" />
        <el-table-column prop="username" label="用户" width="120" />
        <el-table-column prop="action" label="操作" width="120" />
        <el-table-column prop="resource" label="资源" width="120" />
        <el-table-column prop="detail" label="详情" min-width="200" show-overflow-tooltip />
        <el-table-column prop="ip" label="IP" width="140" />
        <el-table-column prop="createdAt" label="时间" width="180" />
      </el-table>
      <div style="display:flex;justify-content:flex-end;margin-top:16px">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @current-change="loadLogs"
          @size-change="loadLogs"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getAuditLogs } from '../api/audit'

const logs = ref<any[]>([])
const loading = ref(false)
const actionQuery = ref('')
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)

const loadLogs = async () => {
  loading.value = true
  try {
    const res: any = await getAuditLogs({ page: currentPage.value, page_size: pageSize.value, action: actionQuery.value })
    logs.value = res.items || []
    total.value = res.total || 0
  } catch { logs.value = [] }
  finally { loading.value = false }
}

onMounted(() => { loadLogs() })
</script>
