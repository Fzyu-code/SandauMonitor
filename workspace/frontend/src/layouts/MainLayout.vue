<template>
  <div class="main-layout">
    <el-menu
      :default-active="activeMenu"
      class="el-menu-horizontal"
      mode="horizontal"
      :router="true"
    >
      <el-menu-item index="/dashboard">
        <el-icon><House /></el-icon>
        首页
      </el-menu-item>
      <el-menu-item index="/alerts">
        <el-icon><Bell /></el-icon>
        告警中心
      </el-menu-item>
      <el-menu-item index="/knowledge">
        <el-icon><Reading /></el-icon>
        知识库
      </el-menu-item>
      <el-menu-item index="/devices">
        <el-icon><Monitor /></el-icon>
        设备纳管
      </el-menu-item>
      <el-menu-item v-if="userStore.isAdmin" index="/users">
        <el-icon><UserFilled /></el-icon>
        用户管理
      </el-menu-item>
      <div class="flex-grow"></div>
      <el-menu-item index="" @click="handleLogout">
        <el-icon><SwitchButton /></el-icon>
        退出
      </el-menu-item>
    </el-menu>

    <div class="content">
      <router-view />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { House, Bell, Reading, Monitor, UserFilled, SwitchButton } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const activeMenu = computed(() => route.path)

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.main-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.flex-grow {
  flex-grow: 1;
}

.content {
  padding: 20px;
  background-color: #f5f7fa;
  flex: 1;
}
</style>
