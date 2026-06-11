<template>
  <div class="instrument-view fade-in">
    <!-- Page Header -->
    <div class="page-header">
      <div class="header-info">
        <h2 class="view-title">仪器管理</h2>
        <p class="view-desc">管理实验室所有仪器设备的信息，包括新增、编辑和删除</p>
      </div>
      <el-button
        v-if="isAdmin"
        type="primary"
        class="add-btn"
        @click="openAddDialog"
      >
        <el-icon><Plus /></el-icon>
        设备入库
      </el-button>
    </div>

    <!-- Filter Bar -->
    <div class="filter-bar glass-card">
      <div class="filter-row">
        <el-input
          v-model="filters.keyword"
          placeholder="搜索仪器名称 / 编号"
          clearable
          class="filter-input"
          :prefix-icon="Search"
          @keyup.enter="handleSearch"
        />
        <el-select
          v-model="filters.status"
          placeholder="借出状态"
          clearable
          class="filter-select"
          style="width: 110px"
        >
          <el-option label="在库" value="在库" />
          <el-option label="已借出" value="已借出" />
        </el-select>
        <el-select
          v-model="filters.condition"
          placeholder="仪器状况"
          clearable
          class="filter-select"
          style="width: 110px"
        >
          <el-option label="正常" value="正常" />
          <el-option label="维修" value="维修" />
          <el-option label="损坏" value="损坏" />
        </el-select>
        <el-select
          v-model="filters.location_id"
          placeholder="地点"
          clearable
          class="filter-select"
          style="width: 150px"
        >
          <el-option
            v-for="loc in allLocations"
            :key="loc.id"
            :label="loc.name"
            :value="loc.id"
          />
        </el-select>
        <el-select
          v-model="filters.category"
          placeholder="全部分类"
          clearable
          class="filter-select"
        >
          <el-option
            v-for="cat in categories"
            :key="cat"
            :label="cat"
            :value="cat"
          />
        </el-select>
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
        共找到 <strong>{{ total }}</strong> 条记录
      </div>
    </div>

    <!-- Table -->
    <div class="table-card glass-card">
      <el-table
        :data="instruments"
        v-loading="loading"
        element-loading-text="加载中..."
        empty-text="暂无仪器数据"
        style="width: 100%"
        :header-cell-style="headerStyle"
        :cell-style="cellStyle"
        stripe
      >
        <el-table-column type="index" label="序号" width="65" align="center" />
        <el-table-column prop="instrument_code" label="仪器编号" width="140">
          <template #default="{ row }">
            <span class="code-tag">{{ row.instrument_code }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="name" label="仪器名称" min-width="150" show-overflow-tooltip />
        <el-table-column prop="category" label="分类" width="110">
          <template #default="{ row }">
            <el-tag size="small" effect="plain" style="border-color: #bfdbfe; color: #1d4ed8; background: #eff6ff;">
              {{ row.category || '未分类' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="location_id" label="地点" min-width="130" show-overflow-tooltip>
          <template #default="{ row }">
            <span v-if="row.location_rel">{{ row.location_rel.name }} <el-tag size="small" :type="row.location_rel.location_type === '实验室' ? 'warning' : 'info'">{{ row.location_rel.location_type }}</el-tag></span>
            <span v-else style="color: #9ca3af">未分配</span>
          </template>
        </el-table-column>
        <el-table-column prop="condition" label="状况" width="80" align="center">
          <template #default="{ row }">
            <el-tag size="small" :type="row.condition === '正常' ? 'success' : 'danger'">{{ row.condition }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="借出状态" width="100" align="center">
          <template #default="{ row }">
            <span :class="['status-badge', getStatusClass(row.status)]">
              <span class="badge-dot"></span>
              {{ row.status }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="is_borrowable" label="是否可借" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_borrowable ? 'success' : 'danger'" size="small">
              {{ row.is_borrowable ? '可借' : '不可借' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="入库时间" width="130">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" min-width="120" show-overflow-tooltip>
          <template #default="{ row }">
            <span style="color: var(--text-muted); font-size: 12px;">{{ row.remark || '-' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" align="center" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="success" text @click="openLocationDialog(row)" :disabled="row.status === '已借出'">
              <el-icon><Location /></el-icon> 变更
            </el-button>
            <el-button v-if="isAdmin" size="small" type="primary" text @click="openEditDialog(row)">
              <el-icon><Edit /></el-icon> 编辑
            </el-button>
            <el-button v-if="isAdmin" size="small" type="danger" text @click="handleDelete(row)">
              <el-icon><Delete /></el-icon> 删除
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
          @change="loadInstruments"
          background
        />
      </div>
    </div>

    <!-- Add / Edit Dialog -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑设备信息' : '设备入库'"
      width="560px"
      destroy-on-close
      align-center
    >
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="90px"
        class="instrument-form"
      >
        <el-form-item label="仪器编号" prop="instrument_code">
          <el-input
            v-model="form.instrument_code"
            placeholder="请输入唯一仪器编号，如 INS-001"
            :disabled="isEdit"
          />
        </el-form-item>
        <el-form-item label="仪器名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入仪器名称" />
        </el-form-item>
        <el-form-item label="仪器分类" prop="category">
          <el-select
            v-model="form.category"
            placeholder="请选择或输入分类"
            allow-create
            filterable
            style="width: 100%"
          >
            <el-option v-for="cat in categories" :key="cat" :label="cat" :value="cat" />
          </el-select>
        </el-form-item>
        <el-form-item label="存放地点" prop="location_id">
          <el-select v-model="form.location_id" placeholder="请选择存放地点" filterable style="width: 100%">
            <el-option
              v-for="loc in allLocations"
              :key="loc.id"
              :label="loc.name"
              :value="loc.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="状况" prop="condition">
          <el-select v-model="form.condition" style="width: 100%">
            <el-option label="正常" value="正常" />
            <el-option label="维修" value="维修" />
            <el-option label="损坏" value="损坏" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-select v-model="form.status" placeholder="请选择状态" style="width: 100%">
            <el-option label="在库" value="在库" />
            <el-option label="已借出" value="已借出" />
          </el-select>
        </el-form-item>
        <el-form-item label="是否可借" prop="is_borrowable">
          <el-switch v-model="form.is_borrowable" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input
            v-model="form.remark"
            type="textarea"
            :rows="3"
            placeholder="可填写仪器相关备注信息"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="dialogVisible = false">取 消</el-button>
          <el-button type="primary" :loading="submitting" @click="handleSubmit">
            {{ isEdit ? '保存修改' : '确认新增' }}
          </el-button>
        </div>
      </template>
    </el-dialog>

    <!-- Location Update Dialog -->
    <el-dialog
      v-model="locationDialogVisible"
      title="变更仪器地点及状况"
      width="460px"
      destroy-on-close
      align-center
    >
      <el-form ref="locationFormRef" :model="locationForm" label-width="90px" class="instrument-form">
        <el-form-item label="存放地点" prop="location_id">
          <el-select v-model="locationForm.location_id" placeholder="请选择新的存放地点" filterable style="width: 100%">
            <el-option
              v-for="loc in allLocations"
              :key="loc.id"
              :label="loc.name"
              :value="loc.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="状况" prop="condition">
          <el-select v-model="locationForm.condition" style="width: 100%">
            <el-option label="正常" value="正常" />
            <el-option label="维修" value="维修" />
            <el-option label="损坏" value="损坏" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="locationDialogVisible = false">取 消</el-button>
          <el-button type="primary" :loading="submitting" @click="handleLocationSubmit">确认变更</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth.js'
import {
  getInstruments, createInstrument, updateInstrument, deleteInstrument, updateInstrumentLocation
} from '@/api/modules/instrument.js'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import dayjs from 'dayjs'
import { getAllLocations } from '@/api/modules/location.js'

const route = useRoute()
const authStore = useAuthStore()
const isAdmin = computed(() => authStore.isAdmin)

const loading = ref(false)
const submitting = ref(false)
const dialogVisible = ref(false)
const locationDialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const locationFormRef = ref(null)
const instruments = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const allLocations = ref([])

const categories = ref(['电子仪器', '光学仪器', '力学仪器', '热学仪器', '通信设备', '计算设备', '其他'])

const filters = reactive({
  keyword: '',
  status: '',
  condition: '',
  location_id: null,
  category: ''
})

const form = reactive({
  instrument_code: '',
  name: '',
  category: '',
  location_id: null,
  condition: '正常',
  status: '在库',
  is_borrowable: true,
  remark: ''
})

const locationForm = reactive({
  id: null,
  location_id: null,
  condition: '正常'
})

const rules = {
  instrument_code: [{ required: true, message: '请输入仪器编号', trigger: 'blur' }],
  name: [{ required: true, message: '请输入仪器名称', trigger: 'blur' }],
  status: [{ required: true, message: '请选择状态', trigger: 'change' }]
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

function getStatusClass(status) {
  const map = { '在库': 'available', '已借出': 'borrowed', '维修': 'maintenance', '损坏': 'scrapped', '教学中': 'maintenance' }
  return map[status] || 'available'
}

function formatDate(d) {
  return d ? dayjs(d).format('YYYY-MM-DD') : '-'
}

async function loadInstruments() {
  loading.value = true
  try {
    const res = await getInstruments({
      page: currentPage.value,
      page_size: pageSize.value,
      keyword: filters.keyword || undefined,
      status: filters.status || undefined,
      condition: filters.condition || undefined,
      location_id: filters.location_id || undefined,
      category: filters.category || undefined
    })
    instruments.value = res?.data?.items || res?.data || []
    total.value = res?.data?.total || instruments.value.length
  } catch (e) {
    instruments.value = []
  } finally {
    loading.value = false
  }
}

function handleSearch() {
  currentPage.value = 1
  loadInstruments()
}

function resetFilters() {
  filters.keyword = ''
  filters.status = ''
  filters.condition = ''
  filters.location_id = null
  filters.category = ''
  currentPage.value = 1
  loadInstruments()
}

function openAddDialog() {
  isEdit.value = false
  Object.assign(form, { instrument_code: '', name: '', category: '', location_id: null, condition: '正常', status: '在库', is_borrowable: true, remark: '' })
  dialogVisible.value = true
}

let editId = null
function openEditDialog(row) {
  isEdit.value = true
  editId = row.id
  Object.assign(form, {
    instrument_code: row.instrument_code,
    name: row.name,
    category: row.category || '',
    location_id: row.location_id || null,
    condition: row.condition || '正常',
    status: row.status,
    is_borrowable: row.is_borrowable !== false,
    remark: row.remark || ''
  })
  dialogVisible.value = true
}

function openLocationDialog(row) {
  Object.assign(locationForm, {
    id: row.id,
    location_id: row.location_id || null,
    condition: row.condition || '正常'
  })
  locationDialogVisible.value = true
}

async function handleLocationSubmit() {
  submitting.value = true
  try {
    await updateInstrumentLocation(locationForm.id, {
      location_id: locationForm.location_id,
      condition: locationForm.condition
    })
    ElMessage.success('地点及状况已更新')
    locationDialogVisible.value = false
    loadInstruments()
  } catch (e) {
  } finally {
    submitting.value = false
  }
}

async function handleSubmit() {
  if (!formRef.value) return
  formRef.value.validate(async (valid) => {
    if (!valid) return
    submitting.value = true
    try {
      if (isEdit.value) {
        await updateInstrument(editId, { ...form })
        ElMessage.success('仪器信息已更新')
      } else {
        await createInstrument({ ...form })
        ElMessage.success('仪器新增成功')
      }
      dialogVisible.value = false
      loadInstruments()
    } catch (e) {
      // Error already shown by interceptor
    } finally {
      submitting.value = false
    }
  })
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(
      `确定要删除仪器「${row.name}」吗？此操作不可撤销。`,
      '删除确认',
      { confirmButtonText: '确定删除', cancelButtonText: '取消', type: 'warning', center: true }
    )
    await deleteInstrument(row.id)
    ElMessage.success('仪器已删除')
    loadInstruments()
  } catch (e) {
    // cancelled
  }
}

async function fetchLocations() {
  try {
    const res = await getAllLocations()
    allLocations.value = res?.data || []
  } catch (e) {
  }
}

onMounted(() => {
  if (route.query.status) {
    filters.status = route.query.status
  }
  if (route.query.location_id) {
    filters.location_id = parseInt(route.query.location_id)
  }
  fetchLocations()
  loadInstruments()
})
</script>

<style scoped>
.instrument-view { display: flex; flex-direction: column; gap: 20px; }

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
.add-btn:hover {
  transform: translateY(-1px) !important;
  box-shadow: 0 4px 8px rgba(37, 99, 235, 0.3) !important;
  background: var(--primary-hover) !important;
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
  flex-wrap: wrap;
}
.filter-input { width: 220px; }
.filter-input-sm { width: 180px; }
.filter-select { width: 130px; }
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

.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  padding: 16px 20px;
  border-top: 1px solid var(--border-color);
  background: var(--bg-card);
}

.instrument-form :deep(.el-form-item__label) {
  color: var(--text-secondary) !important;
  font-weight: 500;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
</style>
