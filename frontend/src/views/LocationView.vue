<template>
  <div class="location-view fade-in">
    <!-- Page Header -->
    <div class="page-header">
      <div class="header-info">
        <h2 class="view-title">地点总览</h2>
        <p class="view-desc">管理实验室和库房的地点信息，支持批量转入和仪器查询</p>
      </div>
      <el-button
        v-if="isAdmin"
        type="primary"
        class="add-btn"
        @click="openAddDialog"
      >
        <el-icon><Plus /></el-icon>
        新建地点
      </el-button>
    </div>

    <!-- Filter Bar -->
    <div class="filter-bar glass-card">
      <div class="filter-row">
        <el-input
          v-model="filters.keyword"
          placeholder="搜索地点名称"
          clearable
          class="filter-input"
          :prefix-icon="Search"
          @keyup.enter="handleSearch"
        />
        <el-button type="primary" @click="handleSearch">
          <el-icon><Search /></el-icon>
          查询
        </el-button>
        <el-button @click="resetFilters">
          <el-icon><Refresh /></el-icon>
          重置
        </el-button>
      </div>
      <div class="filter-summary">
        共找到 <strong>{{ total }}</strong> 个地点
      </div>
    </div>

    <!-- Table -->
    <div class="table-card glass-card">
      <el-table
        :data="locations"
        v-loading="loading"
        element-loading-text="加载中..."
        empty-text="暂无地点数据"
        style="width: 100%"
        :header-cell-style="headerStyle"
        :cell-style="cellStyle"
        stripe
      >
        <el-table-column prop="id" label="ID" width="80" align="center" />
        <el-table-column prop="name" label="地点名称" min-width="150">
          <template #default="{ row }">
            <span class="location-name" @click="viewInstruments(row)">{{ row.name }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="location_type" label="类型" width="100" align="center">
          <template #default="{ row }">
            <el-tag size="small" :type="row.location_type === '实验室' ? 'warning' : 'info'">{{ row.location_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <span style="color: var(--text-muted); font-size: 13px;">{{ row.description || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="instrument_count" label="仪器数量" width="100" align="center">
          <template #default="{ row }">
            <el-link type="primary" :underline="false" @click="viewInstruments(row)">
              {{ row.instrument_count }}
            </el-link>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="260" align="center" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" text @click="viewInstruments(row)">
              <el-icon><View /></el-icon> 查看仪器
            </el-button>
            <el-button v-if="isAdmin" size="small" type="success" text @click="openTransferDialog(row)">
              <el-icon><Switch /></el-icon> 批量转入
            </el-button>
            <el-button v-if="isAdmin" size="small" type="warning" text @click="openEditDialog(row)">
              <el-icon><Edit /></el-icon>
            </el-button>
            <el-button v-if="isAdmin" size="small" type="danger" text @click="handleDelete(row)" :disabled="row.instrument_count > 0">
              <el-icon><Delete /></el-icon>
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- Pagination -->
      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @change="loadLocations"
          background
        />
      </div>
    </div>

    <!-- Add / Edit Dialog -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑地点' : '新建地点'"
      width="500px"
      destroy-on-close
      align-center
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="90px"
      >
        <el-form-item label="地点名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入地点名称" />
        </el-form-item>
        <el-form-item label="类型" prop="location_type">
          <el-select v-model="form.location_type" style="width: 100%">
            <el-option label="实验室" value="实验室" />
            <el-option label="库房" value="库房" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="3"
            placeholder="地点描述"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="dialogVisible = false">取 消</el-button>
          <el-button type="primary" :loading="submitting" @click="handleSubmit">
            {{ isEdit ? '保存修改' : '确认新建' }}
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- Batch Transfer Dialog -->
    <el-dialog
      v-model="transferDialogVisible"
      title="批量转入仪器"
      width="600px"
      destroy-on-close
      align-center
    >
      <div style="margin-bottom: 15px; color: var(--text-primary);">
        将选中的仪器批量转移至：<strong>{{ targetLocationName }}</strong>
      </div>
      <el-select
        v-model="selectedInstruments"
        multiple
        filterable
        placeholder="请选择要转移的仪器（可搜索）"
        style="width: 100%;"
      >
        <el-option
          v-for="inst in allInstruments"
          :key="inst.id"
          :label="`${inst.name} (${inst.instrument_code})`"
          :value="inst.id"
        />
      </el-select>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="transferDialogVisible = false">取 消</el-button>
          <el-button type="primary" :loading="transferSubmitting" @click="submitTransfer" :disabled="selectedInstruments.length === 0">
            确认转移 ({{ selectedInstruments.length }})
          </el-button>
        </div>
      </template>
    </el-dialog>

  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth.js'
import { getLocationList, createLocation, updateLocation, deleteLocation, batchTransfer } from '@/api/modules/location.js'
import { getInstruments } from '@/api/modules/instrument.js'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search } from '@element-plus/icons-vue'

const router = useRouter()
const authStore = useAuthStore()
const isAdmin = computed(() => authStore.isAdmin)

const loading = ref(false)
const submitting = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const locations = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)

const filters = reactive({
  keyword: ''
})

const form = reactive({
  name: '',
  location_type: '库房',
  description: ''
})

const rules = {
  name: [{ required: true, message: '请输入地点名称', trigger: 'blur' }]
}

const headerStyle = {
  background: '#f8fafc',
  color: '#475569',
  fontSize: '13px',
  fontWeight: '600',
  borderBottom: '1px solid #e5e7eb'
}
const cellStyle = {
  background: 'transparent',
  color: '#1f2937',
  borderBottom: '1px solid #f1f5f9',
  fontSize: '13px'
}

async function loadLocations() {
  loading.value = true
  try {
    const res = await getLocationList({
      page: currentPage.value,
      page_size: pageSize.value,
      keyword: filters.keyword || undefined
    })
    locations.value = res?.data?.items || []
    total.value = res?.data?.total || 0
  } catch (e) {
    locations.value = []
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  currentPage.value = 1
  loadLocations()
}

function resetFilters() {
  filters.keyword = ''
  currentPage.value = 1
  loadLocations()
}

function openAddDialog() {
  isEdit.value = false
  Object.assign(form, { name: '', location_type: '库房', description: '' })
  dialogVisible.value = true
}

let editId = null
function openEditDialog(row) {
  isEdit.value = true
  editId = row.id
  Object.assign(form, {
    name: row.name,
    location_type: row.location_type || '库房',
    description: row.description || ''
  })
  dialogVisible.value = true
}

async function handleSubmit() {
  if (!formRef.value) return
  formRef.value.validate(async (valid) => {
    if (!valid) return
    submitting.value = true
    try {
      if (isEdit.value) {
        await updateLocation(editId, { ...form })
        ElMessage.success('地点信息已更新')
      } else {
        await createLocation({ ...form })
        ElMessage.success('地点新建成功')
      }
      dialogVisible.value = false
      loadLocations()
    } catch (e) {
    } finally {
      submitting.value = false
    }
  })
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(
      `确定要删除地点「${row.name}」吗？此操作不可撤销。`,
      '删除确认',
      { confirmButtonText: '确定删除', cancelButtonText: '取消', type: 'warning', center: true }
    )
    await deleteLocation(row.id)
    ElMessage.success('地点已删除')
    loadLocations()
  } catch (e) {
  }
}

function viewInstruments(row) {
  router.push({ path: '/instruments', query: { location_id: row.id } })
}

// 批量转移逻辑
const transferDialogVisible = ref(false)
const targetLocationId = ref(null)
const targetLocationName = ref('')
const allInstruments = ref([])
const selectedInstruments = ref([])
const transferSubmitting = ref(false)

async function fetchAllInstruments() {
  // 简易处理：拉取第一页最多 500 个仪器供选择（生产环境可换为支持远程搜索的组件）
  try {
    const res = await getInstruments({ page: 1, page_size: 500 })
    allInstruments.value = res?.data?.items || []
  } catch (e) { }
}

function openTransferDialog(row) {
  targetLocationId.value = row.id
  targetLocationName.value = row.name
  selectedInstruments.value = []
  fetchAllInstruments()
  transferDialogVisible.value = true
}

async function submitTransfer() {
  transferSubmitting.value = true
  try {
    await batchTransfer({
      instrument_ids: selectedInstruments.value,
      target_location_id: targetLocationId.value
    })
    ElMessage.success('批量转移成功')
    transferDialogVisible.value = false
    loadLocations()
  } catch (e) {
  } finally {
    transferSubmitting.value = false
  }
}

onMounted(() => {
  loadLocations()
})
</script>

<style scoped>
.location-view { display: flex; flex-direction: column; gap: 20px; }

.page-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
}
.view-title {
  font-size: 22px;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: 4px;
}
.view-desc { font-size: 13px; color: var(--text-muted); }
.add-btn {
  background: var(--primary) !important;
  border: none !important;
  border-radius: 8px !important;
  font-weight: 600 !important;
  padding: 0 20px !important;
  height: 40px !important;
  box-shadow: 0 2px 4px rgba(37, 99, 235, 0.2) !important;
  transition: all 0.25s ease !important;
}

.filter-bar {
  padding: 18px 22px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.filter-row {
  display: flex;
  align-items: center;
  gap: 12px;
}
.filter-input { width: 220px; }
.filter-summary {
  font-size: 12px;
  color: var(--text-muted);
}
.filter-summary strong { color: var(--primary); font-weight: 700; }

.table-card {
  padding: 0;
  overflow: hidden;
}
.table-card :deep(.el-table) {
  border-radius: 0;
}

.location-name {
  color: var(--primary);
  cursor: pointer;
  font-weight: 600;
}
.location-name:hover {
  text-decoration: underline;
}

.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  padding: 16px 20px;
  border-top: 1px solid var(--border-color);
  background: var(--bg-card);
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
</style>
