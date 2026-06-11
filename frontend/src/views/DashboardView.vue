<template>
  <div class="dashboard fade-in">
    <!-- Welcome Banner -->
    <div class="welcome-banner">
      <div class="welcome-text">
        <div class="welcome-greeting">{{ greeting }}，<span class="gradient-text">{{ user?.name || '用户' }}</span> 👋</div>
        <div class="welcome-sub">欢迎使用实验室综合管理系统，今天是 {{ todayStr }}</div>
      </div>
      <div class="welcome-badge">
        <el-icon :size="40" style="color: rgba(99,102,241,0.3)"><DataLine /></el-icon>
      </div>
    </div>

    <!-- Overdue Alert -->
    <div v-if="stats.overdue_count > 0" class="overdue-alert">
      <el-icon class="alert-icon"><Warning /></el-icon>
      <span>当前有 <strong>{{ stats.overdue_count }}</strong> 条借出记录已逾期，请及时跟进处理！</span>
      <el-button size="small" type="danger" text @click="$router.push('/return')">
        立即处理 →
      </el-button>
    </div>

    <!-- Main Stats Row -->
    <div v-loading="loading" class="stats-grid">
      <div
        v-for="card in mainStatCards"
        :key="card.key"
        class="stat-card"
        style="cursor: pointer;"
        :style="{ '--card-color': card.color, '--card-color-light': card.colorLight }"
        @click="handleStatClick(card)"
      >
        <div class="stat-icon-wrap">
          <el-icon :size="26"><component :is="card.icon" /></el-icon>
        </div>
        <div class="stat-body">
          <div class="stat-number">{{ stats[card.key] ?? 0 }}</div>
          <div class="stat-label">{{ card.label }}</div>
        </div>
        <div class="stat-trend" :class="card.trendClass">
          <el-icon :size="12"><component :is="card.trendIcon" /></el-icon>
          {{ card.trendText }}
        </div>
        <div class="stat-bg-icon">
          <el-icon :size="80"><component :is="card.icon" /></el-icon>
        </div>
      </div>
    </div>

    <!-- Secondary Stats Row -->
    <div class="secondary-stats">
      <div
        v-for="card in secondaryCards"
        :key="card.key"
        class="sec-card"
        style="cursor: pointer;"
        :style="{ '--card-color': card.color }"
        @click="handleStatClick(card)"
      >
        <div class="sec-icon">
          <el-icon :size="20"><component :is="card.icon" /></el-icon>
        </div>
        <div class="sec-info">
          <div class="sec-num">{{ stats[card.key] ?? 0 }}</div>
          <div class="sec-label">{{ card.label }}</div>
        </div>
        <div class="sec-bar">
          <div class="sec-bar-fill" :style="{ width: getPercent(card.key) + '%' }"></div>
        </div>
      </div>
    </div>

    <!-- Bottom Section -->
    <div class="bottom-grid">
      <!-- Recent Records Table -->
      <div class="recent-card glass-card">
        <div class="card-header-row">
          <div class="card-title-area">
            <el-icon class="card-title-icon"><List /></el-icon>
            <span>最近借出记录</span>
          </div>
          <el-button size="small" text type="primary" @click="$router.push('/records')">
            查看全部 →
          </el-button>
        </div>
        <el-table
          :data="recentRecords"
          v-loading="recordsLoading"
          empty-text="暂无借出记录"
          style="width: 100%; background: transparent;"
          :header-cell-style="tableHeaderStyle"
          :cell-style="tableCellStyle"
        >
          <el-table-column prop="instrument_code" label="仪器编号" width="130" />
          <el-table-column prop="instrument_name" label="仪器名称" min-width="130" show-overflow-tooltip />
          <el-table-column prop="student_name" label="学生姓名" width="100" />
          <el-table-column prop="student_id" label="学号" width="120" />
          <el-table-column prop="borrow_date" label="借出时间" width="110">
            <template #default="{ row }">
              {{ formatDate(row.borrow_date) }}
            </template>
          </el-table-column>
          <el-table-column label="状态" width="90" align="center">
            <template #default="{ row }">
              <span :class="['status-badge', getStatusClass(row.status)]">
                {{ row.status }}
              </span>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- Quick Actions + Status Breakdown -->
      <div class="right-column">
        <!-- Quick Actions -->
        <div class="quick-actions glass-card">
          <div class="card-header-row">
            <div class="card-title-area">
              <el-icon class="card-title-icon"><Lightning /></el-icon>
              <span>快捷操作</span>
            </div>
          </div>
          <div class="action-grid">
            <button class="action-btn" @click="$router.push('/borrow')">
              <div class="action-icon" style="background: linear-gradient(135deg,#6366f1,#8b5cf6);">
                <el-icon :size="22"><Upload /></el-icon>
              </div>
              <span>借出登记</span>
            </button>
            <button class="action-btn" @click="$router.push('/return')">
              <div class="action-icon" style="background: linear-gradient(135deg,#10b981,#059669);">
                <el-icon :size="22"><Download /></el-icon>
              </div>
              <span>归还登记</span>
            </button>
            <button class="action-btn" @click="$router.push('/instruments')">
              <div class="action-icon" style="background: linear-gradient(135deg,#f59e0b,#d97706);">
                <el-icon :size="22"><Box /></el-icon>
              </div>
              <span>仪器管理</span>
            </button>
            <button class="action-btn" @click="$router.push('/records')">
              <div class="action-icon" style="background: linear-gradient(135deg,#3b82f6,#2563eb);">
                <el-icon :size="22"><List /></el-icon>
              </div>
              <span>借出记录</span>
            </button>
          </div>
        </div>

        <!-- Status Breakdown -->
        <div class="status-breakdown glass-card">
          <div class="card-header-row">
            <div class="card-title-area">
              <el-icon class="card-title-icon"><PieChart /></el-icon>
              <span>仪器状态分布</span>
            </div>
          </div>
          <div class="breakdown-list">
            <div v-for="item in statusBreakdown" :key="item.label" class="breakdown-item">
              <div class="breakdown-dot" :style="{ background: item.color }"></div>
              <span class="breakdown-label">{{ item.label }}</span>
              <div class="breakdown-bar-wrap">
                <div
                  class="breakdown-bar"
                  :style="{ width: getBreakdownPercent(item.key) + '%', background: item.color }"
                ></div>
              </div>
              <span class="breakdown-count">{{ stats[item.key] ?? 0 }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth.js'
import { getStatistics } from '@/api/modules/dashboard.js'
import { getBorrows } from '@/api/modules/borrow.js'
import dayjs from 'dayjs'
import { ElMessage } from 'element-plus'

const router = useRouter()
const authStore = useAuthStore()
const user = computed(() => authStore.user)

const loading = ref(false)
const recordsLoading = ref(false)
const stats = ref({
  total_instruments: 0,
  available_count: 0,
  borrowed_count: 0,
  maintenance_count: 0,
  damaged_count: 0,
  teaching_count: 0,
  overdue_count: 0,
  today_borrow: 0,
  today_return: 0
})
const recentRecords = ref([])

const todayStr = dayjs().format('YYYY年MM月DD日')
const greeting = computed(() => {
  const h = new Date().getHours()
  if (h < 6) return '凌晨好'
  if (h < 12) return '早上好'
  if (h < 14) return '中午好'
  if (h < 18) return '下午好'
  return '晚上好'
})

const mainStatCards = [
  { key: 'total_instruments', label: '总仪器数', icon: 'Box', color: '#6366f1', colorLight: 'rgba(99,102,241,0.15)', trendClass: 'trend-up', trendIcon: 'TrendCharts', trendText: '全部仪器' },
  { key: 'available_count', label: '可借数量', icon: 'CircleCheck', color: '#10b981', colorLight: 'rgba(16,185,129,0.15)', trendClass: 'trend-up', trendIcon: 'ArrowUp', trendText: '空闲可用' },
  { key: 'borrowed_count', label: '已借出', icon: 'Ship', color: '#3b82f6', colorLight: 'rgba(59,130,246,0.15)', trendClass: 'trend-neutral', trendIcon: 'Right', trendText: '使用中' },
  { key: 'maintenance_count', label: '维修中', icon: 'Tools', color: '#f59e0b', colorLight: 'rgba(245,158,11,0.15)', trendClass: 'trend-warn', trendIcon: 'Warning', trendText: '待修复' },
]

const secondaryCards = [
  { key: 'today_borrow', label: '今日借出', icon: 'Upload', color: '#6366f1' },
  { key: 'today_return', label: '今日归还', icon: 'Download', color: '#10b981' },
  { key: 'overdue_count', label: '逾期未还', icon: 'AlarmClock', color: '#ef4444' },
]

const statusBreakdown = [
  { key: 'available_count', label: '可借用', color: '#10b981' },
  { key: 'borrowed_count', label: '已借出', color: '#3b82f6' },
  { key: 'maintenance_count', label: '维修中', color: '#f59e0b' },
  { key: 'damaged_count', label: '已损坏', color: '#ef4444' },
  { key: 'teaching_count', label: '教学中', color: '#8b5cf6' },
]

function getPercent(key) {
  const total = stats.value.today_borrow + stats.value.today_return + stats.value.overdue_count || 1
  return Math.min(100, Math.round((stats.value[key] ?? 0) / total * 100))
}

function getBreakdownPercent(key) {
  const total = stats.value.total_instruments || 1
  return Math.min(100, Math.round((stats.value[key] ?? 0) / total * 100))
}

function formatDate(date) {
  if (!date) return '-'
  return dayjs(date).format('MM-DD HH:mm')
}

function getStatusClass(status) {
  const map = { '可借': 'available', '借出': 'borrowed', '维修': 'maintenance', '损坏': 'scrapped', '教学中': 'maintenance', '已归还': 'returned', '逾期': 'overdue' }
  return map[status] || 'available'
}

const tableHeaderStyle = { background: '#f8fafc', color: '#475569', fontWeight: '600', fontSize: '13px', borderBottom: '1px solid #e5e7eb' }
const tableCellStyle = { background: 'transparent', color: '#1f2937', borderBottom: '1px solid #f1f5f9', fontSize: '13px' }

async function loadData() {
  loading.value = true
  try {
    const res = await getStatistics()
    if (res?.data) {
      stats.value = { ...stats.value, ...res.data }
    }
  } catch (e) {
    // Use mock data for demo
    stats.value = {
      total_instruments: 42,
      available_count: 28,
      borrowed_count: 9,
      maintenance_count: 4,
      damaged_count: 1,
      teaching_count: 2,
      overdue_count: 2,
      today_borrow: 5,
      today_return: 3
    }
  } finally {
    loading.value = false
  }
}

async function loadRecentRecords() {
  recordsLoading.value = true
  try {
    const res = await getBorrows({ page: 1, page_size: 5 })
    recentRecords.value = res?.data?.items || res?.data || []
  } catch (e) {
    recentRecords.value = []
  } finally {
    recordsLoading.value = false
  }
}

function handleStatClick(card) {
  if (card.key === 'total_instruments') router.push('/instruments')
  else if (card.key === 'available_count') router.push({ path: '/instruments', query: { status: '可借' } })
  else if (card.key === 'borrowed_count') router.push({ path: '/instruments', query: { status: '借出' } })
  else if (card.key === 'maintenance_count') router.push({ path: '/instruments', query: { status: '维修' } })
  else if (card.key === 'overdue_count') router.push({ path: '/return', query: { overdue: '1' } })
  else if (card.key === 'today_borrow') router.push('/records')
  else if (card.key === 'today_return') router.push('/records')
}

onMounted(() => {
  loadData()
  loadRecentRecords()
})
</script>

<style scoped>
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* Welcome Banner */
.welcome-banner {
  background: linear-gradient(135deg, #e0e7ff 0%, #ede9fe 100%);
  border: 1px solid #c7d2fe;
  border-radius: var(--radius-lg);
  padding: 22px 28px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  position: relative;
  overflow: hidden;
}
.welcome-banner::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: linear-gradient(90deg, #4f46e5, #8b5cf6);
}
.welcome-greeting {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 6px;
}
.welcome-sub {
  font-size: 13px;
  color: var(--text-secondary);
}
.welcome-badge .el-icon {
  color: #a5b4fc !important;
}

/* Overdue Alert */
.overdue-alert {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 20px;
  background: var(--danger-light);
  border: 1px solid #fecaca;
  border-radius: var(--radius-md);
  color: #b91c1c;
  font-size: 13px;
  animation: pulse 2s ease-in-out infinite;
}
.alert-icon {
  font-size: 18px;
  flex-shrink: 0;
}
.overdue-alert span { flex: 1; }
.overdue-alert strong { font-weight: 700; }

/* Main Stats Grid */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.stat-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 22px 20px;
  position: relative;
  overflow: hidden;
  cursor: default;
  transition: var(--transition);
  box-shadow: var(--shadow-sm);
}
.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
  border-color: var(--card-color, var(--primary));
}
.stat-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: var(--card-color, var(--primary));
  border-radius: var(--radius-lg) var(--radius-lg) 0 0;
}
.stat-icon-wrap {
  width: 48px;
  height: 48px;
  background: var(--card-color-light, var(--primary-light));
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--card-color, var(--primary));
  margin-bottom: 14px;
}
.stat-number {
  font-size: 32px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1;
  margin-bottom: 6px;
  font-variant-numeric: tabular-nums;
}
.stat-label {
  font-size: 13px;
  color: var(--text-secondary);
  font-weight: 500;
}
.stat-trend {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  margin-top: 10px;
  font-size: 11px;
  padding: 3px 8px;
  border-radius: 20px;
  font-weight: 600;
}
.trend-up { background: #d1fae5; color: #059669; }
.trend-warn { background: #fef3c7; color: #d97706; }
.trend-neutral { background: #dbeafe; color: #2563eb; }

.stat-bg-icon {
  position: absolute;
  right: -10px;
  bottom: -10px;
  opacity: 0.04;
  color: var(--card-color, var(--primary));
  transform: rotate(-10deg);
  pointer-events: none;
}

/* Secondary Stats */
.secondary-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}
.sec-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  padding: 16px 18px;
  display: flex;
  align-items: center;
  gap: 14px;
  position: relative;
  overflow: hidden;
  transition: var(--transition);
  box-shadow: var(--shadow-sm);
}
.sec-card:hover {
  transform: translateY(-2px);
  border-color: var(--card-color, var(--primary));
}
.sec-icon {
  width: 42px;
  height: 42px;
  border-radius: 12px;
  background: color-mix(in srgb, var(--card-color) 10%, transparent);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--card-color, var(--primary));
  flex-shrink: 0;
}
.sec-info { flex: 1; }
.sec-num {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1;
  font-variant-numeric: tabular-nums;
}
.sec-label {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 4px;
}
.sec-bar {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: #f1f5f9;
  border-radius: 0 0 var(--radius-md) var(--radius-md);
}
.sec-bar-fill {
  height: 100%;
  background: var(--card-color, var(--primary));
  border-radius: 0 0 var(--radius-md) var(--radius-md);
  transition: width 0.8s ease;
}

/* Bottom Grid */
.bottom-grid {
  display: grid;
  grid-template-columns: 1fr 340px;
  gap: 16px;
}
.recent-card {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.right-column {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.quick-actions {
  padding: 18px;
}
.status-breakdown {
  padding: 18px;
}

/* Card header */
.card-header-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 2px;
}
.card-title-area {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 15px;
  font-weight: 600;
  color: var(--text-primary);
}
.card-title-icon {
  color: var(--primary);
  font-size: 16px;
}

/* Quick action buttons */
.action-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-top: 14px;
}
.action-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 14px 10px;
  background: var(--bg-page);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: var(--transition);
  color: var(--text-secondary);
  font-size: 12px;
  font-weight: 600;
  font-family: 'Inter', sans-serif;
}
.action-btn:hover {
  background: var(--primary-light);
  border-color: #bfdbfe;
  transform: translateY(-2px);
  color: var(--primary);
}
.action-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  box-shadow: 0 4px 6px rgba(0,0,0,0.1);
}

/* Breakdown */
.breakdown-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-top: 14px;
}
.breakdown-item {
  display: flex;
  align-items: center;
  gap: 8px;
}
.breakdown-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}
.breakdown-label {
  font-size: 12px;
  color: var(--text-secondary);
  width: 45px;
  flex-shrink: 0;
}
.breakdown-bar-wrap {
  flex: 1;
  height: 6px;
  background: #f1f5f9;
  border-radius: 3px;
  overflow: hidden;
}
.breakdown-bar {
  height: 100%;
  border-radius: 3px;
  transition: width 0.8s ease;
  min-width: 4px;
}
.breakdown-count {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
  width: 24px;
  text-align: right;
  font-variant-numeric: tabular-nums;
}

/* Responsive */
@media (max-width: 1200px) {
  .stats-grid { grid-template-columns: repeat(2, 1fr); }
  .bottom-grid { grid-template-columns: 1fr; }
}
@media (max-width: 768px) {
  .secondary-stats { grid-template-columns: 1fr; }
}
</style>
