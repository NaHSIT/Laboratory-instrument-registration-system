<template>
  <div class="teacher-view fade-in">
    <!-- Admin Guard -->
    <div v-if="!isAdmin" class="access-denied">
      <div class="denied-card glass-card">
        <el-icon :size="60" style="color: var(--warning); opacity: 0.7;"><Lock /></el-icon>
        <h3 class="denied-title">访问受限</h3>
        <p class="denied-desc">教师管理功能仅限管理员使用，请联系管理员获取相应权限</p>
        <el-button type="primary" @click="$router.push('/dashboard')">返回首页</el-button>
      </div>
    </div>

    <template v-else>
      <!-- Page Header -->
      <div class="page-header">
        <div class="header-info">
          <h2 class="view-title">教师管理</h2>
          <p class="view-desc">管理系统用户账号，包括教师和管理员账号的创建与维护</p>
        </div>
        <el-button type="primary" class="add-btn" @click="openAddDialog">
          <el-icon><Plus /></el-icon>
          新增教师
        </el-button>
      </div>

      <!-- Stats Row -->
      <div class="teacher-stats">
        <div class="ts-card">
          <div class="ts-icon" style="background: #e0e7ff; color: #4f46e5;">
            <el-icon :size="20"><User /></el-icon>
          </div>
          <div>
            <div class="ts-num">{{ teachers.length }}</div>
            <div class="ts-label">全部用户</div>
          </div>
        </div>
        <div class="ts-card">
          <div class="ts-icon" style="background: #fef3c7; color: #d97706;">
            <el-icon :size="20"><Crown /></el-icon>
          </div>
          <div>
            <div class="ts-num">{{ adminCount }}</div>
            <div class="ts-label">管理员</div>
          </div>
        </div>
        <div class="ts-card">
          <div class="ts-icon" style="background: #dbeafe; color: #2563eb;">
            <el-icon :size="20"><Avatar /></el-icon>
          </div>
          <div>
            <div class="ts-num">{{ teacherCount }}</div>
            <div class="ts-label">教师</div>
          </div>
        </div>
      </div>

      <!-- Table Card -->
      <div class="table-card glass-card">
        <div class="table-header">
          <el-input
            v-model="searchKw"
            placeholder="搜索姓名 / 用户名..."
            clearable
            style="width: 260px;"
            :prefix-icon="Search"
          />
          <el-button @click="loadTeachers">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>

        <el-table
          :data="filteredTeachers"
          v-loading="loading"
          element-loading-text="加载中..."
          empty-text="暂无用户数据"
          style="width: 100%"
          :header-cell-style="headerStyle"
          :cell-style="cellStyle"
        >
          <el-table-column type="index" label="序号" width="65" align="center" />
          <el-table-column label="头像" width="64" align="center">
            <template #default="{ row }">
              <div class="avatar-cell">{{ (row.name || row.username)?.charAt(0)?.toUpperCase() }}</div>
            </template>
          </el-table-column>
          <el-table-column prop="name" label="姓名" width="120">
            <template #default="{ row }">
              <span style="font-weight: 600; color: var(--text-primary);">{{ row.name || '-' }}</span>
              <span v-if="row.id === currentUser?.id" class="self-badge">我</span>
            </template>
          </el-table-column>
          <el-table-column prop="username" label="用户名" width="140">
            <template #default="{ row }">
              <span class="username-tag">@{{ row.username }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="phone" label="电话" width="140">
            <template #default="{ row }">
              <span style="color: var(--text-secondary);">{{ row.phone || '-' }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="role" label="角色" width="110" align="center">
            <template #default="{ row }">
              <el-tag
                :type="row.role === 'admin' ? 'warning' : 'info'"
                effect="dark"
                round
                size="small"
              >
                {{ row.role === 'admin' ? '👑 管理员' : '🎓 教师' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="注册时间" width="130">
            <template #default="{ row }">
              {{ formatDate(row.created_at) }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="160" align="center" fixed="right">
            <template #default="{ row }">
              <el-button size="small" type="primary" text @click="openEditDialog(row)">
                <el-icon><Edit /></el-icon> 编辑
              </el-button>
              <el-button
                size="small"
                type="danger"
                text
                :disabled="row.id === currentUser?.id"
                @click="handleDelete(row)"
              >
                <el-icon><Delete /></el-icon> 删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- Add / Edit Dialog -->
      <el-dialog
        v-model="dialogVisible"
        :title="isEdit ? '编辑教师信息' : '新增教师账号'"
        width="500px"
        align-center
        destroy-on-close
      >
        <div class="dialog-hint" v-if="!isEdit">
          <el-icon><InfoFilled /></el-icon>
          新增账号后，教师可使用设置的用户名和密码登录系统
        </div>

        <el-form
          ref="formRef"
          :model="form"
          :rules="formRules"
          label-width="90px"
          class="teacher-form"
        >
          <el-form-item label="用户名" prop="username">
            <el-input
              v-model="form.username"
              placeholder="登录用用户名"
              :disabled="isEdit"
              :prefix-icon="User"
            />
          </el-form-item>
          <el-form-item v-if="!isEdit" label="密码" prop="password">
            <el-input
              v-model="form.password"
              type="password"
              placeholder="至少6位密码"
              show-password
              :prefix-icon="Lock"
            />
          </el-form-item>
          <el-form-item label="姓名" prop="name">
            <el-input v-model="form.name" placeholder="教师真实姓名" />
          </el-form-item>
          <el-form-item label="电话" prop="phone">
            <el-input v-model="form.phone" placeholder="手机号码（选填）" />
          </el-form-item>
          <el-form-item label="角色" prop="role">
            <el-select v-model="form.role" style="width: 100%">
              <el-option label="🎓 教师" value="teacher" />
              <el-option label="👑 管理员" value="admin" />
            </el-select>
          </el-form-item>
        </el-form>

        <template #footer>
          <div class="dialog-footer">
            <el-button @click="dialogVisible = false">取 消</el-button>
            <el-button type="primary" :loading="submitting" @click="handleSubmit">
              {{ isEdit ? '保存修改' : '创建账号' }}
            </el-button>
          </div>
        </template>
      </el-dialog>
    </template>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth.js'
import { getTeachers, createTeacher, updateTeacher, deleteTeacher } from '@/api/modules/teacher.js'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Lock } from '@element-plus/icons-vue'
import dayjs from 'dayjs'

const authStore = useAuthStore()
const isAdmin = computed(() => authStore.isAdmin)
const currentUser = computed(() => authStore.user)

const loading = ref(false)
const submitting = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const formRef = ref(null)
const teachers = ref([])
const searchKw = ref('')

const adminCount = computed(() => teachers.value.filter(t => t.role === 'admin').length)
const teacherCount = computed(() => teachers.value.filter(t => t.role === 'teacher').length)

const filteredTeachers = computed(() => {
  if (!searchKw.value.trim()) return teachers.value
  const kw = searchKw.value.toLowerCase()
  return teachers.value.filter(t =>
    t.name?.toLowerCase().includes(kw) ||
    t.username?.toLowerCase().includes(kw)
  )
})

const form = reactive({
  username: '',
  password: '',
  name: '',
  phone: '',
  role: 'teacher'
})

const formRules = computed(() => ({
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' },
             { min: 3, max: 30, message: '3-30个字符', trigger: 'blur' }],
  password: isEdit.value ? [] : [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' }
  ],
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }]
}))

const headerStyle = {
  background: '#f8fafc', color: '#475569', fontSize: '13px',
  fontWeight: '600', borderBottom: '1px solid #e5e7eb'
}
const cellStyle = {
  background: 'transparent', color: '#1f2937', fontSize: '13px',
  borderBottom: '1px solid #f1f5f9'
}

function formatDate(d) { return d ? dayjs(d).format('YYYY-MM-DD') : '-' }

async function loadTeachers() {
  loading.value = true
  try {
    const res = await getTeachers()
    teachers.value = res?.data || []
  } catch (e) {
    teachers.value = []
  } finally {
    loading.value = false
  }
}

function openAddDialog() {
  isEdit.value = false
  Object.assign(form, { username: '', password: '', name: '', phone: '', role: 'teacher' })
  dialogVisible.value = true
}

let editId = null
function openEditDialog(row) {
  isEdit.value = true
  editId = row.id
  Object.assign(form, {
    username: row.username,
    password: '',
    name: row.name || '',
    phone: row.phone || '',
    role: row.role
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
        const payload = { name: form.name, phone: form.phone, role: form.role }
        await updateTeacher(editId, payload)
        ElMessage.success('教师信息已更新')
      } else {
        await createTeacher({ ...form })
        ElMessage.success('教师账号创建成功')
      }
      dialogVisible.value = false
      loadTeachers()
    } catch (e) {
      // handled by interceptor
    } finally {
      submitting.value = false
    }
  })
}

async function handleDelete(row) {
  if (row.id === currentUser.value?.id) {
    ElMessage.warning('不能删除自己的账号')
    return
  }
  try {
    await ElMessageBox.confirm(
      `确定要删除用户「${row.name || row.username}」吗？此操作不可撤销！`,
      '删除确认',
      { confirmButtonText: '确定删除', cancelButtonText: '取消', type: 'warning', center: true }
    )
    await deleteTeacher(row.id)
    ElMessage.success('用户已删除')
    loadTeachers()
  } catch (e) {
    // cancelled
  }
}

onMounted(() => {
  if (isAdmin.value) loadTeachers()
})
</script>

<style scoped>
.teacher-view { display: flex; flex-direction: column; gap: 20px; }

.access-denied {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
}
.denied-card {
  max-width: 380px;
  text-align: center;
  padding: 48px 40px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}
.denied-title { font-size: 20px; font-weight: 700; color: var(--text-primary); }
.denied-desc { font-size: 14px; color: var(--text-muted); line-height: 1.6; }

.page-header { display: flex; align-items: flex-end; justify-content: space-between; }
.view-title { font-size: 22px; font-weight: 800; color: var(--text-primary); margin-bottom: 4px; }
.view-desc { font-size: 13px; color: var(--text-muted); }
.add-btn {
  background: var(--primary) !important;
  border: none !important;
  border-radius: 8px !important;
  font-weight: 600 !important;
  height: 40px !important;
  padding: 0 20px !important;
  box-shadow: 0 2px 4px rgba(37, 99, 235, 0.2) !important;
  transition: all 0.25s ease !important;
}
.add-btn:hover { transform: translateY(-1px) !important; box-shadow: 0 4px 8px rgba(37, 99, 235, 0.3) !important; background: var(--primary-hover) !important; }

.teacher-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}
.ts-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  padding: 18px 20px;
  display: flex;
  align-items: center;
  gap: 14px;
  transition: var(--transition);
  box-shadow: var(--shadow-sm);
}
.ts-card:hover { transform: translateY(-2px); border-color: var(--border-color-hover); }
.ts-icon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.ts-num { font-size: 28px; font-weight: 800; color: var(--text-primary); line-height: 1; }
.ts-label { font-size: 12px; color: var(--text-muted); margin-top: 4px; }

.table-card { padding: 0; overflow: hidden; }
.table-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-color);
  background: var(--bg-card);
}

.avatar-cell {
  width: 34px;
  height: 34px;
  background: var(--primary-light);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--primary);
  font-weight: 800;
  font-size: 14px;
  margin: 0 auto;
}

.self-badge {
  display: inline-block;
  margin-left: 6px;
  padding: 1px 6px;
  background: var(--primary-light);
  color: var(--primary);
  border-radius: 10px;
  font-size: 10px;
  font-weight: 700;
}
.username-tag {
  font-family: monospace;
  font-size: 13px;
  color: #1d4ed8;
}

.dialog-hint {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 10px 14px;
  background: #eff6ff;
  border: 1px solid #bfdbfe;
  border-radius: var(--radius-sm);
  font-size: 12px;
  color: #1d4ed8;
  margin-bottom: 18px;
}
.dialog-hint .el-icon { flex-shrink: 0; margin-top: 1px; }

.teacher-form :deep(.el-form-item) { margin-bottom: 18px; }
.dialog-footer { display: flex; justify-content: flex-end; gap: 10px; }
</style>
