<template>
  <div class="records-view fade-in">
    <!-- Page Header -->
    <div class="page-header">
      <div class="header-info">
        <h2 class="view-title">借出记录</h2>
        <p class="view-desc">查询所有仪器借出和归还历史记录，支持多条件筛选和导出</p>
      </div>
      <el-button class="export-btn" @click="handleExport" :loading="exporting">
        <el-icon><Download /></el-icon>
        导出 CSV
      </el-button>
    </div>

    <!-- Filter Bar -->
    <div class="filter-bar glass-card">
      <div class="filter-row">
        <el-input
          v-model="filters.keyword"
          placeholder="学生姓名 / 学号 / 班级"
          clearable
          class="filter-input-lg"
          :prefix-icon="Search"
        />
        <el-input
          v-model="filters.instrument_code"
          placeholder="仪器编号"
          clearable
          class="filter-input-sm"
        />
        <el-select
          v-model="filters.status"
          placeholder="全部状态"
          clearable
          class="filter-select"
        >
          <el-option label="全部" value="" />
          <el-option label="已借出" value="已借出" />
          <el-option label="已归还" value="已归还" />
          <el-option label="逾期" value="逾期" />
        </el-select>
        <el-date-picker
          v-model="filters.dateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
          value-format="YYYY-MM-DD"
          class="filter-date"
        />
      </div>
      <div class="filter-actions">
        <el-button type="primary" @click="handleSearch">
          <el-icon><Search /></el-icon> 查询
        </el-button>
        <el-button @click="resetFilters">
          <el-icon><Refresh /></el-icon> 重置
        </el-button>
        <span class="filter-summary">
          共 <strong>{{ total }}</strong> 条记录
        </span>
      </div>
    </div>

    <!-- Stats Row -->
    <div class="status-summary">
      <div v-for="s in statusSummary" :key="s.label" class="summary-pill" :style="{'--c': s.color}">
        <span class="pill-dot"></span>
        {{ s.label }}：<strong>{{ s.count }}</strong>
      </div>
    </div>

    <!-- Table -->
    <div class="table-card glass-card">
      <el-table
        :data="records"
        v-loading="loading"
        element-loading-text="加载中..."
        empty-text="暂无记录"
        style="width: 100%"
        :header-cell-style="headerStyle"
        :cell-style="cellStyle"
      >
        <el-table-column prop="id" label="ID" width="65" align="center">
          <template #default="{ row }">
            <span style="color: var(--text-muted); font-size: 12px;">#{{ row.id }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="instrument_code" label="仪器编号" width="130">
          <template #default="{ row }">
            <span class="code-tag">{{ row.instrument_code }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="instrument_name" label="仪器名称" min-width="130" show-overflow-tooltip />
        <el-table-column prop="student_name" label="学生姓名" width="90" />
        <el-table-column prop="student_id" label="学号" width="130" />
        <el-table-column prop="class_name" label="班级" width="120" show-overflow-tooltip />
        <el-table-column prop="borrow_date" label="借出时间" width="130">
          <template #default="{ row }">
            {{ formatDateTime(row.borrow_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="expected_return_date" label="预计归还" width="110">
          <template #default="{ row }">
            <span :class="{ 'warn-date': isExpectedOverdue(row) }">
              {{ formatDate(row.expected_return_date) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="actual_return_date" label="实际归还" width="110">
          <template #default="{ row }">
            <span v-if="row.actual_return_date" style="color: var(--success)">
              {{ formatDate(row.actual_return_date) }}
            </span>
            <span v-else style="color: var(--text-muted); font-size: 12px;">未归还</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="90" align="center">
          <template #default="{ row }">
            <span :class="['status-badge', getStatusClass(row.status)]">
              <span class="badge-dot"></span>
              {{ row.status }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="90" align="center" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" text @click="openDetail(row)">
              <el-icon><View /></el-icon> 详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- Pagination -->
      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @change="loadRecords"
          background
        />
      </div>
    </div>

    <!-- Detail Dialog -->
    <el-dialog
      v-model="detailVisible"
      title="借出记录详情"
      width="520px"
      align-center
      destroy-on-close
    >
      <div class="detail-content" v-if="detailRecord">
        <!-- Status Banner -->
        <div class="detail-status-banner" :class="detailRecord.status">
          <el-icon :size="20"><component :is="getStatusIcon(detailRecord.status)" /></el-icon>
          <span>{{ detailRecord.status }}</span>
          <span v-if="detailRecord.status === '逾期'" class="overdue-days-badge">
            逾期 {{ getOverdueDays(detailRecord) }} 天
          </span>
        </div>

        <div class="detail-sections">
          <div class="detail-section">
            <div class="detail-section-title">
              <el-icon><Box /></el-icon> 仪器信息
            </div>
            <div class="detail-grid">
              <div class="detail-item">
                <span class="di-label">仪器名称</span>
                <span class="di-val">{{ detailRecord.instrument_name }}</span>
              </div>
              <div class="detail-item">
                <span class="di-label">仪器编号</span>
                <span class="di-val"><span class="code-tag">{{ detailRecord.instrument_code }}</span></span>
              </div>
            </div>
          </div>

          <div class="detail-section">
            <div class="detail-section-title">
              <el-icon><User /></el-icon> 借用人信息
            </div>
            <div class="detail-grid">
              <div class="detail-item">
                <span class="di-label">学生姓名</span>
                <span class="di-val">{{ detailRecord.student_name }}</span>
              </div>
              <div class="detail-item">
                <span class="di-label">学号</span>
                <span class="di-val">{{ detailRecord.student_id }}</span>
              </div>
              <div class="detail-item">
                <span class="di-label">班级</span>
                <span class="di-val">{{ detailRecord.class_name || '-' }}</span>
              </div>
              <div class="detail-item">
                <span class="di-label">学院</span>
                <span class="di-val">{{ detailRecord.college || '-' }}</span>
              </div>
              <div class="detail-item">
                <span class="di-label">联系电话</span>
                <span class="di-val">{{ detailRecord.student_phone || '-' }}</span>
              </div>
            </div>
          </div>

          <div class="detail-section">
            <div class="detail-section-title">
              <el-icon><Calendar /></el-icon> 时间信息
            </div>
            <div class="detail-grid">
              <div class="detail-item">
                <span class="di-label">借出时间</span>
                <span class="di-val">{{ formatDateTime(detailRecord.borrow_date) }}</span>
              </div>
              <div class="detail-item">
                <span class="di-label">预计归还</span>
                <span class="di-val" :class="{ 'warn-date': isExpectedOverdue(detailRecord) }">
                  {{ formatDate(detailRecord.expected_return_date) }}
                </span>
              </div>
              <div class="detail-item">
                <span class="di-label">实际归还</span>
                <span class="di-val" style="color: var(--success)">
                  {{ detailRecord.actual_return_date ? formatDate(detailRecord.actual_return_date) : '尚未归还' }}
                </span>
              </div>
            </div>
          </div>

          <div v-if="detailRecord.remark" class="detail-section">
            <div class="detail-section-title">
              <el-icon><DocumentChecked /></el-icon> 备注
            </div>
            <div class="remark-box">{{ detailRecord.remark }}</div>
          </div>
        </div>
      </div>
      <template #footer>
        <el-button type="primary" @click="detailVisible = false">关 闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { getBorrows, exportBorrows } from '@/api/modules/borrow.js'
import { ElMessage } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import dayjs from 'dayjs'

const loading = ref(false)
const exporting = ref(false)
const records = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const detailVisible = ref(false)
const detailRecord = ref(null)

const filters = reactive({
  keyword: '',
  instrument_code: '',
  status: '',
  dateRange: null
})

const statusSummary = computed(() => [
  { label: '已借出', count: records.value.filter(r => r.status === '已借出').length, color: '#3b82f6' },
  { label: '已归还', count: records.value.filter(r => r.status === '已归还').length, color: '#10b981' },
  { label: '逾期', count: records.value.filter(r => r.status === '逾期').length, color: '#ef4444' },
])

const headerStyle = {
  background: '#f8fafc', color: '#475569', fontSize: '13px',
  fontWeight: '600', borderBottom: '1px solid #e5e7eb'
}
const cellStyle = {
  background: 'transparent', color: '#1f2937', fontSize: '13px',
  borderBottom: '1px solid #f1f5f9'
}

function getStatusClass(status) {
  const map = { '已借出': 'borrowed', '已归还': 'returned', '逾期': 'overdue' }
  return map[status] || 'borrowed'
}

function getStatusIcon(status) {
  const map = { '已借出': 'Ship', '已归还': 'CircleCheck', '逾期': 'Warning' }
  return map[status] || 'Ship'
}

function formatDate(d) { return d ? dayjs(d).format('YYYY-MM-DD') : '-' }
function formatDateTime(d) { return d ? dayjs(d).format('YYYY-MM-DD HH:mm') : '-' }

function isExpectedOverdue(row) {
  if (!row.expected_return_date || row.actual_return_date) return false
  return dayjs(row.expected_return_date).isBefore(dayjs(), 'day')
}

function getOverdueDays(row) {
  if (!row.expected_return_date) return 0
  return Math.max(0, dayjs().diff(dayjs(row.expected_return_date), 'day'))
}

async function loadRecords() {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
      keyword: filters.keyword || undefined,
      instrument_code: filters.instrument_code || undefined,
      status: filters.status || undefined,
      start_date: filters.dateRange?.[0] || undefined,
      end_date: filters.dateRange?.[1] || undefined
    }
    const res = await getBorrows(params)
    records.value = res?.data?.items || res?.data || []
    total.value = res?.data?.total || records.value.length
  } catch (e) {
    records.value = []
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  currentPage.value = 1
  loadRecords()
}

function resetFilters() {
  filters.keyword = ''
  filters.instrument_code = ''
  filters.status = ''
  filters.dateRange = null
  currentPage.value = 1
  loadRecords()
}

function openDetail(row) {
  detailRecord.value = row
  detailVisible.value = true
}

async function handleExport() {
  exporting.value = true
  try {
    const blob = await exportBorrows()
    const url = URL.createObjectURL(blob instanceof Blob ? blob : new Blob([blob]))
    const a = document.createElement('a')
    a.href = url
    a.download = `借出记录_${dayjs().format('YYYYMMDD_HHmmss')}.csv`
    a.click()
    URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (e) {
    ElMessage.error('导出失败，请重试')
  } finally {
    exporting.value = false
  }
}

onMounted(loadRecords)
</script>

<style scoped>
.records-view { display: flex; flex-direction: column; gap: 20px; }

.page-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
}
.view-title { font-size: 22px; font-weight: 800; color: var(--text-primary); margin-bottom: 4px; }
.view-desc { font-size: 13px; color: var(--text-muted); }
.export-btn {
  border-color: var(--primary-light) !important;
  color: var(--primary) !important;
  background: var(--bg-page) !important;
  border-radius: 8px !important;
  font-weight: 600 !important;
  height: 38px !important;
  padding: 0 18px !important;
  transition: all 0.25s ease !important;
}
.export-btn:hover {
  background: var(--primary-light) !important;
  color: var(--primary) !important;
  border-color: #bfdbfe !important;
  transform: translateY(-1px);
}

.filter-bar {
  padding: 18px 22px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.filter-row { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.filter-input-lg { width: 240px; }
.filter-input-sm { width: 150px; }
.filter-select { width: 140px; }
.filter-date { width: 280px !important; }

.filter-actions { display: flex; align-items: center; gap: 10px; }
.filter-summary { font-size: 12px; color: var(--text-muted); margin-left: 4px; }
.filter-summary strong { color: var(--primary); font-weight: 700; }

.status-summary {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}
.summary-pill {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 14px;
  border-radius: 20px;
  font-size: 12px;
  background: color-mix(in srgb, var(--c) 12%, transparent);
  border: 1px solid color-mix(in srgb, var(--c) 25%, transparent);
  color: var(--c, var(--primary));
  font-weight: 500;
}
.pill-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--c);
  flex-shrink: 0;
}
.summary-pill strong { font-weight: 800; }

.table-card { padding: 0; overflow: hidden; }

.code-tag {
  font-family: 'Courier New', monospace;
  font-size: 12px;
  background: #eff6ff;
  color: #1d4ed8;
  padding: 2px 8px;
  border-radius: 4px;
  font-weight: 600;
}

.status-badge { display: inline-flex; align-items: center; gap: 5px; }
.badge-dot { width: 6px; height: 6px; border-radius: 50%; background: currentColor; flex-shrink: 0; }
.warn-date { color: var(--warning) !important; font-weight: 600; }

.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  padding: 16px 20px;
  border-top: 1px solid var(--border-color);
  background: var(--bg-card);
}

/* Detail Dialog */
.detail-content { display: flex; flex-direction: column; gap: 0; }
.detail-status-banner {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 16px;
  border-radius: var(--radius-md);
  font-size: 14px;
  font-weight: 700;
  margin-bottom: 16px;
}
.detail-status-banner.已借出 { background: #dbeafe; color: #1d4ed8; }
.detail-status-banner.已归还 { background: #d1fae5; color: #059669; }
.detail-status-banner.逾期 { background: var(--danger-light); color: var(--danger); }
.overdue-days-badge {
  margin-left: auto;
  font-size: 11px;
  padding: 2px 8px;
  background: var(--danger);
  color: white;
  border-radius: 10px;
}

.detail-sections { display: flex; flex-direction: column; gap: 16px; }
.detail-section {
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  overflow: hidden;
}
.detail-section-title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  font-weight: 700;
  color: var(--text-muted);
  padding: 8px 14px;
  background: #f8fafc;
  border-bottom: 1px solid var(--border-color);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.detail-grid { display: grid; grid-template-columns: 1fr 1fr; }
.detail-item {
  display: flex;
  flex-direction: column;
  gap: 3px;
  padding: 10px 14px;
  border-bottom: 1px solid var(--border-color);
  border-right: 1px solid var(--border-color);
}
.detail-item:nth-child(2n) { border-right: none; }
.di-label { font-size: 11px; color: var(--text-muted); }
.di-val { font-size: 13px; color: var(--text-primary); font-weight: 500; }
.remark-box {
  padding: 12px 14px;
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.6;
}
</style>
