<template>
  <div class="alerts-container">
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>告警列表</span>
            </div>
          </template>
          <el-table
            :data="alerts"
            style="width: 100%"
            @row-click="handleRowClick"
            highlight-current-row
            :default-sort="{ prop: 'time', order: 'descending' }"
          >
            <el-table-column prop="name" label="告警名称" min-width="150" />
            <el-table-column prop="host" label="主机" width="120" />
            <el-table-column prop="severity" label="级别" width="80">
              <template #default="{ row }">
                <el-tag :type="getSeverityType(row.severity)">
                  {{ getSeverityText(row.severity) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="time" label="时间" width="160" sortable>
              <template #default="{ row }">
                {{ formatTime(row.time) }}
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="80">
              <template #default="{ row }">
                <el-tag :type="row.status === 1 ? 'success' : 'danger'">
                  {{ row.status === 1 ? '已确认' : '未确认' }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
          <el-pagination
            style="margin-top: 20px; text-align: right"
            v-model:current-page="pagination.page"
            v-model:page-size="pagination.size"
            :total="pagination.total"
            :page-sizes="[10, 20, 50, 100]"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card v-if="currentAlert">
          <template #header>
            <div class="card-header">
              <span>告警详情</span>
            </div>
          </template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="告警名称">
              {{ currentAlert.name }}
            </el-descriptions-item>
            <el-descriptions-item label="主机">
              {{ currentAlert.host }}
            </el-descriptions-item>
            <el-descriptions-item label="级别">
              <el-tag :type="getSeverityType(currentAlert.severity)">
                {{ getSeverityText(currentAlert.severity) }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="发生时间">
              {{ formatTime(currentAlert.time) }}
            </el-descriptions-item>
            <el-descriptions-item label="状态">
              <el-tag :type="currentAlert.status === 1 ? 'success' : 'danger'">
                {{ currentAlert.status === 1 ? '已确认' : '未确认' }}
              </el-tag>
            </el-descriptions-item>
          </el-descriptions>

          <el-divider>推荐解决方案</el-divider>
          <div v-if="solutions.length > 0">
            <el-card
              v-for="item in solutions"
              :key="item.id"
              style="margin-bottom: 10px"
              shadow="hover"
            >
              <template #header>
                <div class="solution-header">
                  <span>{{ item.title }}</span>
                </div>
              </template>
              <div>{{ item.solution }}</div>
            </el-card>
          </div>
          <el-empty v-else description="暂无推荐解决方案" />

          <div style="margin-top: 20px; text-align: center">
            <el-button
              v-if="currentAlert.status === 0"
              type="primary"
              @click="handleAcknowledge"
            >
              确认告警
            </el-button>
            <el-button
              v-else
              type="warning"
              @click="handleUnacknowledge"
            >
              取消确认
            </el-button>
          </div>
        </el-card>
        <el-card v-else>
          <el-empty description="请选择一条告警查看详情" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getAlerts, getAlertSolutions, acknowledgeAlert, unacknowledgeAlert } from '@/api/alerts'

const alerts = ref([])
const currentAlert = ref(null)
const solutions = ref([])

const pagination = reactive({
  page: 1,
  size: 10,
  total: 0
})

const fetchAlerts = async () => {
  try {
    const res = await getAlerts({
      page: pagination.page,
      size: pagination.size
    })
    alerts.value = res.items
    pagination.total = res.total
  } catch (error) {
    console.error(error)
  }
}

const handleRowClick = async (row) => {
  currentAlert.value = row
  try {
    const res = await getAlertSolutions(row.id)
    solutions.value = res.solutions
  } catch (error) {
    console.error(error)
  }
}

const handleAcknowledge = async () => {
  if (!currentAlert.value) return
  try {
    await acknowledgeAlert(currentAlert.value.id)
    ElMessage.success('告警已确认')
    currentAlert.value.status = 1
    fetchAlerts()
  } catch (error) {
    console.error(error)
  }
}

const handleUnacknowledge = async () => {
  if (!currentAlert.value) return
  try {
    await unacknowledgeAlert(currentAlert.value.id)
    ElMessage.success('已取消确认')
    currentAlert.value.status = 0
    fetchAlerts()
  } catch (error) {
    console.error(error)
  }
}

const handleSizeChange = (size) => {
  pagination.size = size
  fetchAlerts()
}

const handleCurrentChange = (page) => {
  pagination.page = page
  fetchAlerts()
}

const getSeverityType = (severity) => {
  const types = ['info', 'success', 'warning', 'danger', 'danger', 'danger']
  return types[severity] || 'info'
}

const getSeverityText = (severity) => {
  const texts = ['未分类', '信息', '警告', '一般严重', '严重', '灾难']
  return texts[severity] || '未知'
}

const formatTime = (time) => {
  if (!time) return '-'
  return new Date(time).toLocaleString('zh-CN')
}

onMounted(() => {
  fetchAlerts()
})
</script>

<style scoped>
.alerts-container {
  padding: 20px;
}

.card-header {
  font-weight: bold;
  font-size: 16px;
}

.solution-header {
  font-weight: bold;
}
</style>
