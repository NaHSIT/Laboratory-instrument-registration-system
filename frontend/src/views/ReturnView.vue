<template>
  <div class="return-view fade-in">
    <!-- Page Header -->
    <div class="page-header">
      <div class="header-info">
        <h2 class="view-title">归还登记</h2>
        <p class="view-desc">确认仪器归还，查找借出中的记录并完成归还操作</p>
      </div>
      <div class="header-badges">
        <div class="badge-pill borrowed">
          <el-icon><Ship /></el-icon>
          借出中：<strong>{{ borrowedCount }}</strong>
        </div>
        <div class="badge-pill overdue">
          <el-icon><AlarmClock /></el-icon>
          逾期：<strong>{{ overdueCount }}</strong>
        </div>
      </div>
    </div>

    <!-- Overdue Warning -->
    <div v-if="overdueCount > 0" class="overdue-warning">
      <el-icon class="warn-icon"><Warning /></el-icon>
      <span>
        当前有 <strong>{{ overdueCount }}</strong> 条记录已超过预期归还时间，下表中以
        <span class="overdue-badge-inline">逾期</span> 标注，请优先处理！
      </span>
    </div>

    <!-- Search Bar -->
    <div class="search-bar glass-card">
      <div class="search-row">
        <el-input
          v-model="searchKeyword"
          placeholder="输入学生姓名、学号或仪器编号搜索..."
          clearable
          class="search-input"
          :prefix-icon="Search"
          @input="handleSearch"
          @clear="handleSearch"
        />
        <el-select v-model="statusFilter" placeholder="状态筛选" clearable style="width: 140px;" @change="handleSearch">
          <el-option label="全部借出" value="" />
          <el-option label="借出中" value="已借出" />
          <el-option label="逾期" value="逾期" />
        </el-select>
        <el-button type="primary" @click="loadBorrows">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
      <div class="search-summary">
        显示 <strong>{{ filteredRecords.length }}</strong> 条借出记录（共加载 {{ allBorrows.length }} 条）
      </div>
    </div>

    <!-- Records Table -->
    <div class="table-card glass-card">
      <el-table
        :data="filteredRecords"
        v-loading="loading"
        element-loading-text="加载中..."
        empty-text="暂无借出记录"
        style="width: 100%"
        :header-cell-style="headerStyle"
        :cell-style="cellStyle"
        :row-class-name="getRowClass"
      >
        <el-table-column prop="instrument_code" label="仪器编号" width="140">
          <template #default="{ row }">
            <span class="code-tag">{{ row.instrument_code }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="instrument_name" label="仪器名称" min-width="140" show-overflow-tooltip />
        <el-table-column prop="student_name" label="学生姓名" width="100" />
        <el-table-column prop="student_id" label="学号" width="130" />
        <el-table-column prop="class_name" label="班级" width="130" show-overflow-tooltip />
        <el-table-column prop="borrow_date" label="借出时间" width="130">
          <template #default="{ row }">
            {{ formatDateTime(row.borrow_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="expected_return_date" label="预期归还" width="120">
          <template #default="{ row }">
            <span :class="{ 'overdue-text': isOverdue(row) }">
              {{ formatDate(row.expected_return_date) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="90" align="center">
          <template #default="{ row }">
            <span :class="['status-badge', getStatusClass(row)]">
              <span class="badge-dot"></span>
              {{ getStatusLabel(row) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="借出天数" width="90" align="center">
          <template #default="{ row }">
            <span :class="{ 'overdue-text': isOverdue(row) }">
              {{ getDaysBorrowed(row.borrow_date) }} 天
            </span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="130" align="center" fixed="right">
          <template #default="{ row }">
            <el-button
              type="success"
              size="small"
              class="return-btn"
              @click="openReturnDialog(row)"
            >
              <el-icon><Check /></el-icon>
              确认归还
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- Empty State -->
      <div v-if="!loading && filteredRecords.length === 0" class="empty-state">
        <el-icon :size="56" style="color: var(--text-muted); opacity: 0.3;"><Check /></el-icon>
        <p class="empty-title">暂无借出记录</p>
        <p class="empty-sub">所有仪器均已归还，或搜索条件无匹配结果</p>
      </div>
    </div>

    <!-- Return Confirmation Dialog -->
    <el-dialog
      v-model="returnDialogVisible"
      title="确认归还"
      width="460px"
      align-center
      destroy-on-close
    >
      <div class="return-dialog-content" v-if="selectedRecord">
        <div class="return-summary-header">
          <el-icon :size="28" style="color: var(--success)"><Download /></el-icon>
          <span>请确认以下仪器的归还信息</span>
        </div>

        <div class="return-info-grid">
          <div class="return-info-row">
            <span class="info-label">仪器名称</span>
            <span class="info-val">{{ selectedRecord.instrument_name }}</span>
          </div>
          <div class="return-info-row">
            <span class="info-label">仪器编号</span>
            <span class="info-val"><span class="code-tag">{{ selectedRecord.instrument_code }}</span></span>
          </div>
          <div class="return-info-row">
            <span class="info-label">借用学生</span>
            <span class="info-val">{{ selectedRecord.student_name }}（{{ selectedRecord.student_id }}）</span>
          </div>
          <div class="return-info-row">
            <span class="info-label">借出时间</span>
            <span class="info-val">{{ formatDateTime(selectedRecord.borrow_date) }}</span>
          </div>
          <div class="return-info-row">
            <span class="info-label">预计归还</span>
            <span class="info-val" :class="{ 'overdue-text': isOverdue(selectedRecord) }">
              {{ formatDate(selectedRecord.expected_return_date) }}
              <el-tag v-if="isOverdue(selectedRecord)" type="danger" size="small" effect="dark" style="margin-left: 6px;">
                已逾期 {{ getOverdueDays(selectedRecord) }} 天
              </el-tag>
            </span>
          </div>
          <div class="return-info-row">
            <span class="info-label">实际归还</span>
            <span class="info-val" style="color: var(--success); font-weight: 600;">{{ todayStr }}</span>
          </div>
          <div class="return-info-row">
            <span class="info-label">借出时长</span>
            <span class="info-val">{{ getDaysBorrowed(selectedRecord.borrow_date) }} 天</span>
          </div>
        </div>

        <div v-if="isOverdue(selectedRecord)" class="overdue-notice">
          <el-icon><Warning /></el-icon>
          该仪器已逾期，归还时请检查仪器状态并做好记录。
        </div>
      </div>
      <template #footer>
        <el-button @click="returnDialogVisible = false">取 消</el-button>
        <el-button
          type="success"
          :loading="returning"
          @click="confirmReturn"
          style="background: var(--primary) !important; border:none !important;"
        >
          <el-icon><Check /></el-icon>
          确认归还
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getBorrows, returnBorrow } from '@/api/modules/borrow.js'
import { ElMessage } from 'element-plus'
import { Search, Check } from '@element-plus/icons-vue'
import dayjs from 'dayjs'

const route = useRoute()
const loading = ref(false)
const returning = ref(false)
const allBorrows = ref([])
const searchKeyword = ref('')
const statusFilter = ref('')
const returnDialogVisible = ref(false)
const selectedRecord = ref(null)

const todayStr = dayjs().format('YYYY-MM-DD')

const filteredRecords = computed(() => {
  let list = allBorrows.value
  if (statusFilter.value) {
    list = list.filter(r => r.status === statusFilter.value || getStatusLabel(r) === statusFilter.value)
  }
  if (searchKeyword.value.trim()) {
    const kw = searchKeyword.value.trim().toLowerCase()
    list = list.filter(r =>
      r.student_name?.toLowerCase().includes(kw) ||
      r.student_id?.toLowerCase().includes(kw) ||
      r.instrument_code?.toLowerCase().includes(kw) ||
      r.instrument_name?.toLowerCase().includes(kw)
    )
  }
  return list
})

const borrowedCount = computed(() => allBorrows.value.filter(r => !isOverdue(r)).length)
const overdueCount = computed(() => allBorrows.value.filter(r => isOverdue(r)).length)

const headerStyle = {
  background: '#f8fafc', color: '#475569', fontSize: '13px',
  fontWeight: '600', borderBottom: '1px solid #e5e7eb'
}
const cellStyle = {
  background: 'transparent', color: '#1f2937', fontSize: '13px',
  borderBottom: '1px solid #f1f5f9'
}

function isOverdue(row) {
  if (!row.expected_return_date) return false
  return dayjs(row.expected_return_date).isBefore(dayjs(), 'day')
}

function getStatusClass(row) {
  return isOverdue(row) ? 'overdue' : 'borrowed'
}

function getStatusLabel(row) {
  return isOverdue(row) ? '逾期' : '已借出'
}

function getRowClass({ row }) {
  return isOverdue(row) ? 'overdue-row' : ''
}

function formatDate(d) {
  return d ? dayjs(d).format('YYYY-MM-DD') : '-'
}

function formatDateTime(d) {
  return d ? dayjs(d).format('MM-DD HH:mm') : '-'
}

function getDaysBorrowed(date) {
  if (!date) return 0
  return dayjs().diff(dayjs(date), 'day')
}

function getOverdueDays(row) {
  if (!row.expected_return_date) return 0
  return Math.max(0, dayjs().diff(dayjs(row.expected_return_date), 'day'))
}

async function loadBorrows() {
  loading.value = true
  try {
    const res = await getBorrows({ status: '已借出', page: 1, page_size: 200 })
    allBorrows.value = res?.data?.items || res?.data || []
  } catch (e) {
    allBorrows.value = []
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  // reactive - filteredRecords auto-updates
}

function openReturnDialog(row) {
  selectedRecord.value = row
  returnDialogVisible.value = true
}

async function confirmReturn() {
  if (!selectedRecord.value) return
  returning.value = true
  try {
    await returnBorrow(selectedRecord.value.id)
    ElMessage.success(`仪器「${selectedRecord.value.instrument_name}」归还成功！`)
    returnDialogVisible.value = false
    await loadBorrows()
  } catch (e) {
    // handled by interceptor
  } finally {
    returning.value = false
  }
}

onMounted(() => {
  if (route.query.overdue) {
    statusFilter.value = '逾期'
  }
  loadBorrows()
})
</script>

<style scoped>
.return-view { display: flex; flex-direction: column; gap: 20px; }

.page-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
}
.view-title { font-size: 22px; font-weight: 800; color: var(--text-primary); margin-bottom: 4px; }
.view-desc { font-size: 13px; color: var(--text-muted); }

.header-badges { display: flex; gap: 10px; }
.badge-pill {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 7px 14px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 500;
}
.badge-pill.borrowed {
  background: #dbeafe;
  border: 1px solid #bfdbfe;
  color: #1d4ed8;
}
.badge-pill.overdue {
  background: #fee2e2;
  border: 1px solid #fecaca;
  color: #b91c1c;
}
.badge-pill strong { font-weight: 800; }

.overdue-warning {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 13px 20px;
  background: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: var(--radius-md);
  color: #b91c1c;
  font-size: 13px;
  animation: pulse 2.5s ease-in-out infinite;
}
.warn-icon { font-size: 18px; flex-shrink: 0; }
.overdue-warning strong { font-weight: 800; color: var(--danger); }
.overdue-badge-inline {
  display: inline-block;
  padding: 1px 7px;
  background: var(--danger-light);
  color: var(--danger);
  border-radius: 20px;
  font-size: 11px;
  font-weight: 700;
}

.search-bar {
  padding: 16px 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.search-row { display: flex; align-items: center; gap: 12px; }
.search-input { flex: 1; max-width: 420px; }
.search-summary { font-size: 12px; color: var(--text-muted); }
.search-summary strong { color: var(--primary); font-weight: 700; }

.table-card {
  padding: 0;
  overflow: hidden;
}

.code-tag {
  font-family: 'Courier New', monospace;
  font-size: 12px;
  background: #eff6ff;
  color: #1d4ed8;
  padding: 2px 8px;
  border-radius: 4px;
  font-weight: 600;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}
.badge-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: currentColor;
  flex-shrink: 0;
}

.overdue-text { color: var(--danger) !important; font-weight: 600; }

:deep(.overdue-row td) {
  background: #fef2f2 !important;
}

.return-btn {
  background: #d1fae5 !important;
  border: 1px solid #10b981 !important;
  color: #059669 !important;
  border-radius: 8px !important;
  font-size: 12px !important;
  font-weight: 600 !important;
}
.return-btn:hover {
  background: #10b981 !important;
  color: white !important;
  transform: translateY(-1px);
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 60px 20px;
  text-align: center;
}
.empty-title { font-size: 16px; font-weight: 600; color: var(--text-muted); }
.empty-sub { font-size: 13px; color: var(--text-muted); opacity: 0.7; }

/* Return Dialog */
.return-dialog-content { display: flex; flex-direction: column; gap: 18px; }
.return-summary-header {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 15px;
  font-weight: 600;
  color: var(--text-primary);
}

.return-info-grid {
  display: flex;
  flex-direction: column;
  gap: 0;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  overflow: hidden;
}
.return-info-row {
  display: flex;
  align-items: center;
  padding: 10px 16px;
  border-bottom: 1px solid var(--border-color);
  gap: 12px;
  font-size: 13px;
}
.return-info-row:last-child { border-bottom: none; }
.info-label {
  width: 80px;
  color: var(--text-muted);
  flex-shrink: 0;
  font-size: 12px;
}
.info-val { color: var(--text-primary); font-weight: 500; }

.overdue-notice {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 14px;
  background: var(--warning-light);
  border: 1px solid rgba(245,158,11,0.3);
  border-radius: var(--radius-sm);
  font-size: 12px;
  color: var(--warning);
}
</style>
