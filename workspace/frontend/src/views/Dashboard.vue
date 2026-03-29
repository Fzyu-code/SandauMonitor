<template>
  <div class="dashboard">
    <el-row :gutter="20">
      <el-col :span="8">
        <el-card shadow="hover" class="stat-card-clickable" @click="showDeviceList('all')">
          <div class="stat-card">
            <el-icon class="stat-icon" color="#409EFF"><Monitor /></el-icon>
            <div class="stat-info">
              <div class="stat-value">{{ stats.deviceCount || 0 }}</div>
              <div class="stat-label">设备总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="stat-card-clickable" @click="showAlertList">
          <div class="stat-card">
            <el-icon class="stat-icon" color="#F56C6C"><Bell /></el-icon>
            <div class="stat-info">
              <div class="stat-value">{{ stats.alertCount || 0 }}</div>
              <div class="stat-label">当前告警</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="stat-card-clickable" @click="showDeviceList('online')">
          <div class="stat-card">
            <el-icon class="stat-icon" color="#67C23A"><CircleCheck /></el-icon>
            <div class="stat-info">
              <div class="stat-value">{{ stats.onlineCount || 0 }}</div>
              <div class="stat-label">在线设备</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 设备列表弹窗 -->
    <el-dialog
      v-model="deviceDialogVisible"
      :title="deviceDialogTitle"
      width="70%"
      :close-on-click-modal="false"
    >
      <el-table :data="deviceList" style="width: 100%" max-height="400">
        <el-table-column prop="ip" label="IP地址" width="150" />
        <el-table-column prop="name" label="设备名称" width="150" />
        <el-table-column prop="group" label="分组" width="120" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === '在线' ? 'success' : 'danger'">
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="last_check" label="最后检查" width="180">
          <template #default="{ row }">
            {{ formatTime(row.last_check) }}
          </template>
        </el-table-column>
      </el-table>
      <template #footer>
        <el-button @click="deviceDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 告警列表弹窗 -->
    <el-dialog
      v-model="alertDialogVisible"
      title="实时告警 (Zabbix Problems)"
      width="80%"
      :close-on-click-modal="false"
    >
      <el-table :data="alertList" style="width: 100%" max-height="400">
        <el-table-column prop="name" label="告警名称" min-width="250" />
        <el-table-column prop="severity" label="级别" width="100">
          <template #default="{ row }">
            <el-tag :type="getSeverityType(row.severity)">
              {{ getSeverityText(row.severity) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="clock" label="发生时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.clock) }}
          </template>
        </el-table-column>
        <el-table-column prop="acknowledged" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.acknowledged === '1' ? 'success' : 'warning'">
              {{ row.acknowledged === '1' ? '已确认' : '未确认' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="opdata" label="详细信息" min-width="150" />
      </el-table>
      <template #footer>
        <el-button @click="alertDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <el-card style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>Grafana 监控面板</span>
        </div>
      </template>
      <iframe
        :src="grafanaUrl"
        width="100%"
        height="600"
        frameborder="0"
      ></iframe>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { Monitor, Bell, CircleCheck } from '@element-plus/icons-vue'
import { getDeviceStats, getZabbixHosts, getZabbixProblems } from '@/api/devices'
import { getAlerts } from '@/api/alerts'

const stats = ref({
  deviceCount: 0,
  alertCount: 0,
  onlineCount: 0
})

const grafanaUrl = ref('http://192.168.134.24:3000/d/Bl2_wJ4mz/zabbix-linux-web-server-3-52b?orgId=1&theme=light&refresh=30s')

// 设备列表弹窗
const deviceDialogVisible = ref(false)
const deviceDialogTitle = ref('设备列表')
const deviceList = ref([])
const currentDeviceFilter = ref('all')

// 告警列表弹窗
const alertDialogVisible = ref(false)
const alertList = ref([])

const showDeviceList = async (type) => {
  currentDeviceFilter.value = type
  deviceDialogTitle.value = type === 'all' ? '设备总数' : '在线设备'
  deviceDialogVisible.value = true

  try {
    const params = type === 'online' ? { status: 'online' } : {}
    const res = await getZabbixHosts(params)
    deviceList.value = res.items || []
  } catch (error) {
    console.error('获取设备列表失败:', error)
    deviceList.value = []
  }
}

const showAlertList = async () => {
  alertDialogVisible.value = true
  try {
    const res = await getZabbixProblems({})
    alertList.value = res.items || []
  } catch (error) {
    console.error('获取实时告警失败:', error)
    alertList.value = []
  }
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
  const ts = Number(time)
  // Zabbix 返回的是 Unix 时间戳（秒），需转换为毫秒
  const date = !isNaN(ts) && ts > 1000000000 ? new Date(ts * 1000) : new Date(time)
  return date.toLocaleString('zh-CN')
}

const fetchStats = async () => {
  try {
    const data = await getDeviceStats()
    stats.value = {
      deviceCount: data.device_count || 0,
      alertCount: data.alert_count || 0,
      onlineCount: data.online_count || 0
    }
  } catch (error) {
    console.error('获取统计信息失败:', error)
  }
}

let statsTimer = null

onMounted(() => {
  fetchStats()
  statsTimer = setInterval(fetchStats, 30000)
})

onUnmounted(() => {
  clearInterval(statsTimer)
})
</script>

<style scoped>
.dashboard {
  padding: 20px;
}

.stat-card {
  display: flex;
  align-items: center;
  padding: 10px;
}

.stat-card-clickable {
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.stat-card-clickable:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.stat-icon {
  font-size: 48px;
  margin-right: 20px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #333;
}

.stat-label {
  font-size: 14px;
  color: #999;
  margin-top: 5px;
}

.card-header {
  font-weight: bold;
  font-size: 16px;
}
</style>
