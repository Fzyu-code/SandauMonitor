<template>
  <div class="devices-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>添加新设备</span>
        </div>
      </template>
      <el-form :model="form" :rules="rules" ref="formRef" label-width="120px" style="max-width: 520px">
        <el-form-item label="IP地址" prop="ip">
          <el-input v-model="form.ip" placeholder="请输入设备IP地址" />
        </el-form-item>
        <el-form-item label="SNMP团体名" prop="community">
          <el-input v-model="form.community" placeholder="请输入SNMP团体名" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="handleSubmit">
            纳管
          </el-button>
        </el-form-item>
      </el-form>

      <el-alert
        v-if="result"
        :title="result.success ? '成功' : '失败'"
        :type="result.success ? 'success' : 'error'"
        :description="result.message"
        style="margin-top: 20px"
        show-icon
        closable
      />
    </el-card>

    <el-card style="margin-top: 20px" v-if="deviceList.length > 0">
      <template #header>
        <div class="card-header">
          <span>已纳管设备列表</span>
        </div>
      </template>
      <el-table :data="deviceList" style="width: 100%; table-layout: fixed">
        <el-table-column prop="ip" label="IP地址" width="150" />
        <el-table-column prop="community" label="团体名" width="150" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'success' ? 'success' : 'danger'">
              {{ row.status === 'success' ? '成功' : '失败' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="message" label="消息" />
        <el-table-column prop="created_at" label="添加时间" width="160">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { addDevice, getDevices } from '@/api/devices'

const formRef = ref(null)
const loading = ref(false)
const result = ref(null)
const deviceList = ref([])

const form = reactive({
  ip: '',
  community: 'public'
})

const rules = {
  ip: [
    { required: true, message: '请输入IP地址', trigger: 'blur' },
    {
      pattern: /^(\d{1,3}\.){3}\d{1,3}$/,
      message: '请输入正确的IP地址',
      trigger: 'blur'
    }
  ],
  community: [{ required: true, message: '请输入SNMP团体名', trigger: 'blur' }]
}

const handleSubmit = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      result.value = null
      try {
        const res = await addDevice(form)
        result.value = res
        if (res.success) {
          ElMessage.success('设备纳管成功')
          fetchDevices()
        } else {
          ElMessage.error(res.message)
        }
      } catch (error) {
        console.error(error)
      } finally {
        loading.value = false
      }
    }
  })
}

const fetchDevices = async () => {
  try {
    const res = await getDevices()
    deviceList.value = res.items
  } catch (error) {
    console.error(error)
  }
}

const formatTime = (time) => {
  if (!time) return '-'
  return new Date(time).toLocaleString('zh-CN')
}

onMounted(() => {
  fetchDevices()
})
</script>

<style scoped>
.devices-container {
  padding: 20px;
}

.card-header {
  font-weight: bold;
  font-size: 16px;
}
</style>
