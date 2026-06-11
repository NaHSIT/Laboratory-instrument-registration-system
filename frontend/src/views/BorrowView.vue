<template>
  <div class="borrow-view fade-in">
    <!-- Page Header -->
    <div class="page-header">
      <div class="header-info">
        <h2 class="view-title">借出登记</h2>
        <p class="view-desc">登记仪器借出信息，填写学生信息和预期归还时间</p>
      </div>
      <div class="header-stats">
        <div class="stat-pill">
          <el-icon style="color:#10b981"><CircleCheck /></el-icon>
          <span>可借仪器：<strong>{{ availableCount }}</strong> 台</span>
        </div>
      </div>
    </div>

    <div class="borrow-layout">
      <!-- Left: Instrument Selection + Preview -->
      <div class="left-panel">
        <!-- Instrument Selection Card -->
        <div class="section-card glass-card">
          <div class="section-title">
            <el-icon><Box /></el-icon>
            选择仪器
          </div>
          <el-form-item class="no-margin">
            <el-select
              v-model="selectedInstrumentId"
              filterable
              clearable
              placeholder="输入编号或名称搜索可用仪器..."
              style="width: 100%"
              size="large"
              @change="onInstrumentChange"
              :loading="instrumentsLoading"
            >
              <el-option
                v-for="item in availableInstruments"
                :key="item.id"
                :label="`[${item.instrument_code}] ${item.name}`"
                :value="item.id"
              >
                <div class="option-row">
                  <span class="option-code">{{ item.instrument_code }}</span>
                  <span class="option-name">{{ item.name }}</span>
                  <span class="option-loc">
                    <el-icon :size="11"><Location /></el-icon>
                    {{ item.location || '未知位置' }}
                  </span>
                </div>
              </el-option>
            </el-select>
          </el-form-item>

          <!-- Instrument Preview -->
          <transition name="preview-slide">
            <div v-if="selectedInstrument" class="instrument-preview">
              <div class="preview-header">
                <div class="preview-icon">
                  <el-icon :size="22"><Box /></el-icon>
                </div>
                <div class="preview-info">
                  <div class="preview-name">{{ selectedInstrument.name }}</div>
                  <div class="preview-code">{{ selectedInstrument.instrument_code }}</div>
                </div>
                <span class="status-badge available">
                  <span style="width:6px;height:6px;background:currentColor;border-radius:50%;display:inline-block;"></span>
                  可借
                </span>
              </div>
              <div class="preview-details">
                <div class="detail-row">
                  <el-icon><Location /></el-icon>
                  <span class="detail-label">位置</span>
                  <span class="detail-val">{{ selectedInstrument.location || '未知' }}</span>
                </div>
                <div class="detail-row">
                  <el-icon><Collection /></el-icon>
                  <span class="detail-label">分类</span>
                  <span class="detail-val">{{ selectedInstrument.category || '未分类' }}</span>
                </div>
                <div v-if="selectedInstrument.remark" class="detail-row">
                  <el-icon><DocumentChecked /></el-icon>
                  <span class="detail-label">备注</span>
                  <span class="detail-val">{{ selectedInstrument.remark }}</span>
                </div>
              </div>
            </div>
            <div v-else-if="!instrumentsLoading" class="preview-empty">
              <el-icon :size="36" style="color: var(--text-muted); opacity:0.4"><Box /></el-icon>
              <p>请从上方下拉框中选择要借出的仪器</p>
            </div>
          </transition>
        </div>

        <!-- Notice Card -->
        <div class="notice-card">
          <el-icon class="notice-icon"><InfoFilled /></el-icon>
          <div>
            <div class="notice-title">借出须知</div>
            <ul class="notice-list">
              <li>请如实填写学生信息，以便后续联系</li>
              <li>请按时归还仪器，超期将产生逾期记录</li>
              <li>仪器损坏需照价赔偿，请谨慎使用</li>
              <li>如需延长借用时间，请提前联系管理员</li>
            </ul>
          </div>
        </div>
      </div>

      <!-- Right: Borrow Form -->
      <div class="right-panel">
        <div class="form-card glass-card">
          <div class="section-title">
            <el-icon><Edit /></el-icon>
            填写借出信息
          </div>
          <el-form
            ref="formRef"
            :model="form"
            :rules="rules"
            label-width="100px"
            class="borrow-form"
          >
            <div class="form-row">
              <el-form-item label="学生姓名" prop="student_name" class="form-item-half">
                <el-input
                  v-model="form.student_name"
                  placeholder="请输入学生姓名"
                  :prefix-icon="User"
                />
              </el-form-item>
              <el-form-item label="学号" prop="student_id" class="form-item-half">
                <el-input
                  v-model="form.student_id"
                  placeholder="请输入学号"
                  :prefix-icon="Tickets"
                />
              </el-form-item>
            </div>
            <div class="form-row">
              <el-form-item label="班级" prop="class_name" class="form-item-half">
                <el-input
                  v-model="form.class_name"
                  placeholder="如：计科2101班"
                />
              </el-form-item>
              <el-form-item label="学院" prop="college" class="form-item-half">
                <el-input
                  v-model="form.college"
                  placeholder="如：计算机学院"
                />
              </el-form-item>
            </div>
            <el-form-item label="联系电话" prop="student_phone">
              <el-input
                v-model="form.student_phone"
                placeholder="学生手机号"
                :prefix-icon="Phone"
              />
            </el-form-item>
            <el-form-item label="预计归还" prop="expected_return_date">
              <el-date-picker
                v-model="form.expected_return_date"
                type="date"
                placeholder="选择预计归还日期"
                style="width: 100%"
                :disabled-date="disabledDate"
                value-format="YYYY-MM-DD"
              />
            </el-form-item>
            <el-form-item label="备注" prop="remark">
              <el-input
                v-model="form.remark"
                type="textarea"
                :rows="3"
                placeholder="选填：借出目的、特殊要求等"
              />
            </el-form-item>

            <!-- Summary Preview -->
            <div v-if="selectedInstrument && form.student_name" class="borrow-summary">
              <div class="summary-title">
                <el-icon><DocumentChecked /></el-icon>
                借出信息摘要
              </div>
              <div class="summary-rows">
                <div class="summary-row">
                  <span class="summary-label">仪器</span>
                  <span class="summary-val">{{ selectedInstrument.name }} ({{ selectedInstrument.instrument_code }})</span>
                </div>
                <div class="summary-row">
                  <span class="summary-label">借出人</span>
                  <span class="summary-val">{{ form.student_name }} {{ form.student_id ? `(${form.student_id})` : '' }}</span>
                </div>
                <div v-if="form.expected_return_date" class="summary-row">
                  <span class="summary-label">归还日期</span>
                  <span class="summary-val" style="color: var(--warning)">{{ form.expected_return_date }}</span>
                </div>
              </div>
            </div>

            <div class="form-actions">
              <el-button size="large" @click="resetForm">
                <el-icon><RefreshLeft /></el-icon>
                清空重填
              </el-button>
              <el-button
                type="primary"
                size="large"
                class="submit-btn"
                :loading="submitting"
                :disabled="!selectedInstrumentId"
                @click="handleSubmit"
              >
                <el-icon><Check /></el-icon>
                确认借出
              </el-button>
            </div>
          </el-form>
        </div>
      </div>
    </div>

    <!-- Success Dialog -->
    <el-dialog v-model="successVisible" title="借出成功" width="420px" align-center>
      <div class="success-content">
        <div class="success-icon">
          <el-icon :size="40"><CircleCheck /></el-icon>
        </div>
        <p class="success-text">仪器借出登记已完成！</p>
        <div class="success-details">
          <div class="sd-row"><span>仪器</span><span>{{ lastBorrow.instrument_name }}</span></div>
          <div class="sd-row"><span>借出人</span><span>{{ lastBorrow.student_name }}</span></div>
          <div class="sd-row"><span>预计归还</span><span>{{ lastBorrow.expected_return_date }}</span></div>
        </div>
      </div>
      <template #footer>
        <el-button type="primary" @click="successVisible = false; loadAvailableInstruments()">完 成</el-button>
        <el-button @click="successVisible = false; $router.push('/records')">查看记录</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { getAvailableInstruments } from '@/api/modules/instrument.js'
import { createBorrow } from '@/api/modules/borrow.js'
import { ElMessage } from 'element-plus'
import { User, Phone, Tickets, Check, RefreshLeft } from '@element-plus/icons-vue'
import dayjs from 'dayjs'

const instrumentsLoading = ref(false)
const submitting = ref(false)
const formRef = ref(null)
const availableInstruments = ref([])
const selectedInstrumentId = ref(null)
const selectedInstrument = ref(null)
const successVisible = ref(false)
const lastBorrow = reactive({ instrument_name: '', student_name: '', expected_return_date: '' })

const availableCount = computed(() => availableInstruments.value.length)

const form = reactive({
  student_name: '',
  student_id: '',
  class_name: '',
  college: '',
  student_phone: '',
  expected_return_date: '',
  remark: ''
})

const rules = {
  student_name: [{ required: true, message: '请输入学生姓名', trigger: 'blur' }],
  student_id: [{ required: true, message: '请输入学号', trigger: 'blur' }],
  expected_return_date: [{ required: true, message: '请选择预计归还日期', trigger: 'change' }]
}

function onInstrumentChange(id) {
  selectedInstrument.value = availableInstruments.value.find(i => i.id === id) || null
}

function disabledDate(time) {
  return time.getTime() < Date.now() - 86400000
}

async function loadAvailableInstruments() {
  instrumentsLoading.value = true
  try {
    const res = await getAvailableInstruments()
    availableInstruments.value = res?.data || []
  } catch (e) {
    availableInstruments.value = []
  } finally {
    instrumentsLoading.value = false
  }
}

function resetForm() {
  formRef.value?.resetFields()
  selectedInstrumentId.value = null
  selectedInstrument.value = null
}

async function handleSubmit() {
  if (!selectedInstrumentId.value) {
    ElMessage.warning('请先选择要借出的仪器')
    return
  }
  formRef.value?.validate(async (valid) => {
    if (!valid) return
    submitting.value = true
    try {
      await createBorrow({
        instrument_id: selectedInstrumentId.value,
        ...form
      })
      // Set last borrow info for success dialog
      Object.assign(lastBorrow, {
        instrument_name: selectedInstrument.value?.name || '',
        student_name: form.student_name,
        expected_return_date: form.expected_return_date
      })
      successVisible.value = true
      resetForm()
    } catch (e) {
      // interceptor handles display
    } finally {
      submitting.value = false
    }
  })
}

onMounted(loadAvailableInstruments)
</script>

<style scoped>
.borrow-view { display: flex; flex-direction: column; gap: 20px; }

.page-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
}
.view-title { font-size: 22px; font-weight: 800; color: var(--text-primary); margin-bottom: 4px; }
.view-desc { font-size: 13px; color: var(--text-muted); }
.stat-pill {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  background: #d1fae5;
  border: 1px solid #a7f3d0;
  border-radius: 20px;
  font-size: 13px;
  color: var(--text-secondary);
}
.stat-pill strong { color: #10b981; font-weight: 700; }

.borrow-layout {
  display: grid;
  grid-template-columns: 380px 1fr;
  gap: 20px;
  align-items: start;
}

.left-panel { display: flex; flex-direction: column; gap: 16px; }
.right-panel { display: flex; flex-direction: column; }

.section-card, .form-card {
  padding: 22px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 700;
  color: var(--text-primary);
  padding-bottom: 12px;
  border-bottom: 1px solid var(--border-color);
}
.section-title .el-icon { color: var(--primary); font-size: 16px; }

.no-margin { margin-bottom: 0 !important; }

.option-row {
  display: flex;
  align-items: center;
  gap: 8px;
}
.option-code {
  font-family: monospace;
  font-size: 11px;
  background: #eff6ff;
  color: #1d4ed8;
  padding: 1px 6px;
  border-radius: 4px;
  flex-shrink: 0;
}
.option-name { flex: 1; font-size: 13px; color: var(--text-primary); }
.option-loc { font-size: 11px; color: var(--text-muted); display: flex; align-items: center; gap: 2px; }

/* Instrument Preview */
.instrument-preview {
  border: 1px solid #c7d2fe;
  border-radius: var(--radius-md);
  padding: 16px;
  background: #eff6ff;
}
.preview-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 14px;
}
.preview-icon {
  width: 46px;
  height: 46px;
  background: var(--primary-light);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--primary);
  flex-shrink: 0;
}
.preview-name { font-size: 15px; font-weight: 700; color: var(--text-primary); margin-bottom: 3px; }
.preview-code { font-size: 12px; color: var(--text-muted); font-family: monospace; }

.preview-details { display: flex; flex-direction: column; gap: 8px; }
.detail-row {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}
.detail-row .el-icon { color: var(--text-muted); font-size: 13px; }
.detail-label { color: var(--text-muted); width: 36px; flex-shrink: 0; }
.detail-val { color: var(--text-secondary); }

.preview-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 28px;
  border: 1px dashed #cbd5e1;
  border-radius: var(--radius-md);
}
.preview-empty p { font-size: 13px; color: var(--text-muted); text-align: center; }

.preview-slide-enter-active, .preview-slide-leave-active {
  transition: all 0.3s ease;
}
.preview-slide-enter-from { opacity: 0; transform: translateY(-8px); }
.preview-slide-leave-to { opacity: 0; transform: translateY(8px); }

/* Notice */
.notice-card {
  display: flex;
  gap: 12px;
  padding: 16px;
  background: #eff6ff;
  border: 1px solid #bfdbfe;
  border-radius: var(--radius-md);
}
.notice-icon { color: var(--info); font-size: 18px; margin-top: 1px; flex-shrink: 0; }
.notice-title { font-size: 13px; font-weight: 700; color: var(--text-primary); margin-bottom: 8px; }
.notice-list { font-size: 12px; color: var(--text-muted); padding-left: 16px; display: flex; flex-direction: column; gap: 4px; }

/* Form */
.borrow-form { display: flex; flex-direction: column; gap: 4px; }
.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.form-item-half { margin-bottom: 18px; }

.borrow-summary {
  border: 1px solid #c7d2fe;
  border-radius: var(--radius-md);
  padding: 14px 16px;
  background: #eff6ff;
  margin-top: 4px;
}
.summary-title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  font-weight: 700;
  color: var(--primary);
  margin-bottom: 10px;
}
.summary-rows { display: flex; flex-direction: column; gap: 6px; }
.summary-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
}
.summary-label { color: var(--text-muted); }
.summary-val { color: var(--text-primary); font-weight: 500; }

.form-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  padding-top: 8px;
  border-top: 1px solid var(--border-color);
  margin-top: 8px;
}
.submit-btn {
  background: var(--primary) !important;
  border: none !important;
  border-radius: 8px !important;
  font-weight: 600 !important;
  padding: 0 28px !important;
  box-shadow: 0 2px 4px rgba(37,99,235,0.2) !important;
  transition: all 0.25s ease !important;
}
.submit-btn:hover:not(:disabled) {
  transform: translateY(-1px) !important;
  background: var(--primary-hover) !important;
  box-shadow: 0 4px 8px rgba(37,99,235,0.3) !important;
}

/* Success Dialog */
.success-content { display: flex; flex-direction: column; align-items: center; gap: 14px; padding: 10px 0; }
.success-icon {
  width: 72px;
  height: 72px;
  background: rgba(16,185,129,0.15);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #10b981;
}
.success-text { font-size: 16px; font-weight: 700; color: var(--text-primary); }
.success-details {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 14px 16px;
  background: #f8fafc;
  border-radius: var(--radius-md);
  border: 1px solid var(--border-color);
}
.sd-row {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
}
.sd-row span:first-child { color: var(--text-muted); }
.sd-row span:last-child { color: var(--text-primary); font-weight: 500; }
</style>
