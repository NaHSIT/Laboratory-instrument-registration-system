<template>
  <div class="layout-container">
    <!-- Sidebar -->
    <aside class="sidebar">
      <!-- Logo -->
      <div class="sidebar-logo">
        <div class="logo-icon">
          <el-icon :size="24"><Box /></el-icon>
        </div>
        <div class="logo-text">
          <span class="logo-title">实验室信息管理服务平台</span>
          <span class="logo-version">V1.0</span>
        </div>
      </div>

      <!-- Navigation -->
      <el-menu
        :default-active="route.path"
        class="sidebar-menu"
        router
        :border="false"
      >
        <el-menu-item index="/dashboard">
          <el-icon><DataLine /></el-icon>
          <template #title>首页概览</template>
        </el-menu-item>
        
        <el-menu-item index="/instruments">
          <el-icon><Box /></el-icon>
          <template #title>仪器管理</template>
        </el-menu-item>

        <el-menu-item index="/locations">
          <el-icon><Location /></el-icon>
          <template #title>地点总览</template>
        </el-menu-item>
        
        <el-sub-menu index="borrow-group">
          <template #title>
            <el-icon><Switch /></el-icon>
            <span>借还管理</span>
          </template>
          <el-menu-item index="/borrow">
            <template #title>借出登记</template>
          </el-menu-item>
          <el-menu-item index="/return">
            <template #title>归还登记</template>
          </el-menu-item>
          <el-menu-item index="/records">
            <template #title>借出记录</template>
          </el-menu-item>
        </el-sub-menu>

        <el-menu-item index="/teachers" :disabled="!isAdmin">
          <el-icon><UserFilled /></el-icon>
          <template #title>
            <span>教师管理</span>
            <span v-if="!isAdmin" class="admin-badge" style="margin-left: 8px;">管理员</span>
          </template>
        </el-menu-item>
      </el-menu>

      <!-- Sidebar Bottom decoration -->
      <div class="sidebar-decoration">
        <div class="deco-circle deco-1"></div>
        <div class="deco-circle deco-2"></div>
      </div>

      <!-- User Info -->
      <div class="sidebar-footer">
        <div class="user-info">
          <div class="user-avatar">{{ userInitial }}</div>
          <div class="user-details">
            <span class="user-name">{{ user?.name || '未登录' }}</span>
            <span class="user-role">{{ user?.role === 'admin' ? '管理员' : '教师' }}</span>
          </div>
        </div>
        <el-tooltip content="退出登录" placement="top">
          <el-button
            class="logout-btn"
            text
            @click="handleLogout"
          >
            <el-icon><SwitchButton /></el-icon>
          </el-button>
        </el-tooltip>
      </div>
    </aside>

    <!-- Main Content -->
    <div class="main-wrapper">
      <!-- Header -->
      <header class="main-header">
        <div class="header-left">
          <h1 class="page-title">{{ currentTitle }}</h1>
          <span class="page-breadcrumb">
            <el-icon :size="12"><House /></el-icon>
            实验室信息管理服务平台 / {{ currentTitle }}
          </span>
        </div>
        <div class="header-right">
          <div class="header-time">{{ currentTime }}</div>
          <el-divider direction="vertical" style="height:20px; border-color: var(--border-color);" />
          <el-tag
            :type="isAdmin ? 'warning' : 'info'"
            effect="dark"
            round
            style="font-size: 12px;"
          >
            {{ isAdmin ? '👑 管理员' : '🎓 教师' }}
          </el-tag>
          <span class="header-username">{{ user?.name }}</span>
          <el-button
            size="small"
            text
            class="header-logout-btn"
            @click="handleLogout"
          >
            <el-icon><SwitchButton /></el-icon>
            退出
          </el-button>
        </div>
      </header>

      <!-- Content -->
      <main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="page-fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onBeforeUnmount } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth.js'
import { ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const user = computed(() => authStore.user)
const isAdmin = computed(() => authStore.isAdmin)
const userInitial = computed(() => user.value?.name?.charAt(0)?.toUpperCase() || 'U')

const currentTime = ref('')

function updateTime() {
  const now = new Date()
  currentTime.value = now.toLocaleString('zh-CN', {
    year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit', second: '2-digit'
  })
}

let timer = null
onMounted(() => {
  updateTime()
  timer = setInterval(updateTime, 1000)
})
onBeforeUnmount(() => {
  if (timer) clearInterval(timer)
})

const allNavItems = [
  { path: '/dashboard', label: '首页概览', icon: 'DataLine' },
  { path: '/instruments', label: '仪器管理', icon: 'Box' },
  { path: '/locations', label: '地点总览', icon: 'Location' },
  { path: '/borrow', label: '借出登记', icon: 'Upload' },
  { path: '/return', label: '归还登记', icon: 'Download' },
  { path: '/records', label: '借出记录', icon: 'List' },
  { path: '/teachers', label: '教师管理', icon: 'UserFilled' },
]

const currentTitle = computed(() => {
  const item = allNavItems.find(i => route.path.startsWith(i.path))
  return item?.label || '首页概览'
})

async function handleLogout() {
  try {
    await ElMessageBox.confirm('确定要退出登录吗？退出后需重新登录才能访问系统。', '退出确认', {
      confirmButtonText: '确定退出',
      cancelButtonText: '取消',
      type: 'warning',
      center: true
    })
    await authStore.logout()
  } catch (e) {
    // user cancelled
  }
}
</script>

<style scoped>
.layout-container {
  display: flex;
  height: 100vh;
  overflow: hidden;
  background: var(--bg-page);
}

/* ===== Sidebar ===== */
.sidebar {
  width: 260px;
  min-width: 260px;
  background: var(--bg-sidebar);
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  position: relative;
  z-index: 10;
}

/* Logo */
.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 22px 20px;
  border-bottom: 1px solid var(--border-color);
  position: relative;
}
.logo-icon {
  width: 42px;
  height: 42px;
  background: var(--primary-light);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--primary);
  flex-shrink: 0;
}
.logo-text {
  display: flex;
  flex-direction: column;
}
.logo-title {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: 0.5px;
}
.logo-version {
  font-size: 11px;
  color: var(--primary);
  margin-top: 4px;
  background: var(--primary-light);
  padding: 2px 8px;
  border-radius: 4px;
  display: inline-block;
  width: fit-content;
  font-weight: 600;
}

/* Navigation */
.sidebar-menu {
  flex: 1;
  padding: 10px 0;
  border-right: none !important;
  background: transparent;
}
.sidebar-menu :deep(.el-menu-item),
.sidebar-menu :deep(.el-sub-menu__title) {
  height: 48px;
  line-height: 48px;
  margin: 4px 12px;
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  font-weight: 500;
}
.sidebar-menu :deep(.el-menu-item:hover),
.sidebar-menu :deep(.el-sub-menu__title:hover) {
  background-color: var(--bg-card-hover) !important;
  color: var(--text-primary) !important;
}
.sidebar-menu :deep(.el-menu-item.is-active) {
  background-color: var(--primary-light) !important;
  color: var(--primary) !important;
  font-weight: 600;
}
.sidebar-menu :deep(.el-menu-item.is-active::before) {
  content: '';
  position: absolute;
  left: -12px;
  top: 50%;
  transform: translateY(-50%);
  width: 4px;
  height: 24px;
  background: var(--primary);
  border-radius: 0 4px 4px 0;
}
.sidebar-menu :deep(.el-sub-menu .el-menu) {
  background: transparent;
}
.sidebar-menu :deep(.el-sub-menu .el-menu-item) {
  margin: 2px 12px 2px 24px;
  height: 42px;
  line-height: 42px;
}
.admin-badge {
  font-size: 10px;
  padding: 2px 6px;
  background: var(--warning-light);
  color: #d97706;
  border-radius: 4px;
  font-weight: 600;
  line-height: 1;
}

/* Footer user */
.sidebar-footer {
  padding: 16px;
  border-top: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  gap: 12px;
  background: #fafafa;
}
.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 1;
  min-width: 0;
}
.user-avatar {
  width: 38px;
  height: 38px;
  background: var(--primary-light);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--primary);
  font-weight: 700;
  font-size: 16px;
  flex-shrink: 0;
}
.user-details {
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.user-name {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.user-role {
  font-size: 12px;
  color: var(--text-muted);
}
.logout-btn {
  color: var(--text-muted) !important;
  font-size: 18px !important;
}
.logout-btn:hover {
  color: var(--danger) !important;
  background: var(--danger-light) !important;
}

/* ===== Main area ===== */
.main-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  min-width: 0;
}

.main-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 32px;
  height: 64px;
  background: var(--bg-card);
  border-bottom: 1px solid var(--border-color);
  flex-shrink: 0;
  box-shadow: 0 1px 2px rgba(0,0,0,0.02);
}
.header-left {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.page-title {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
}
.page-breadcrumb {
  font-size: 12px;
  color: var(--text-muted);
  display: flex;
  align-items: center;
  gap: 6px;
}
.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}
.header-time {
  font-size: 13px;
  color: var(--text-secondary);
  font-variant-numeric: tabular-nums;
  font-weight: 500;
}
.header-username {
  font-size: 14px;
  color: var(--text-primary);
  font-weight: 600;
}
.header-logout-btn {
  color: var(--text-secondary) !important;
  font-size: 14px !important;
}
.header-logout-btn:hover {
  color: var(--danger) !important;
}

.main-content {
  flex: 1;
  overflow-y: auto;
  padding: 24px 32px;
  background: var(--bg-page);
}

/* Page transition */
.page-fade-enter-active,
.page-fade-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}
.page-fade-enter-from {
  opacity: 0;
  transform: translateY(10px);
}
.page-fade-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}
</style>
