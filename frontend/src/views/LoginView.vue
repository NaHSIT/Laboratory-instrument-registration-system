<template>
  <div class="login-page">
    <!-- Animated background orbs -->
    <div class="bg-orb orb-1"></div>
    <div class="bg-orb orb-2"></div>
    <div class="bg-orb orb-3"></div>
    <div class="bg-grid"></div>

    <!-- Login Card -->
    <div class="login-card">
      <!-- Header -->
      <div class="card-header">
        <div class="card-logo">
          <el-icon :size="32"><Box /></el-icon>
        </div>
        <h1 class="card-title">实验室综合管理系统</h1>
        <p class="card-subtitle">实验室数字化管理平台</p>
      </div>

      <!-- Form -->
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        @submit.prevent="handleLogin"
        class="login-form"
      >
        <el-form-item prop="username" class="form-item">
          <el-input
            v-model="form.username"
            placeholder="请输入用户名"
            size="large"
            :prefix-icon="User"
            class="login-input"
            autocomplete="username"
          />
        </el-form-item>

        <el-form-item prop="password" class="form-item">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码"
            size="large"
            :prefix-icon="Lock"
            show-password
            class="login-input"
            autocomplete="current-password"
            @keyup.enter="handleLogin"
          />
        </el-form-item>

        <transition name="err-fade">
          <el-alert
            v-if="errorMsg"
            :title="errorMsg"
            type="error"
            show-icon
            :closable="false"
            class="error-alert"
          />
        </transition>

        <el-button
          type="primary"
          size="large"
          class="login-btn"
          :loading="loading"
          @click="handleLogin"
          native-type="submit"
        >
          <span v-if="!loading">登&nbsp;&nbsp;录</span>
          <span v-else>登录中...</span>
        </el-button>
      </el-form>

      <!-- Demo hint -->
      <div class="card-footer">
        <el-icon :size="13"><InfoFilled /></el-icon>
        默认管理员账号：admin / admin123
      </div>

      <!-- Decorative line -->
      <div class="card-glow"></div>
    </div>

    <div class="page-footer">© 2026 实验室综合管理系统 · 数字化管理平台</div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth.js'
import { User, Lock, InfoFilled } from '@element-plus/icons-vue'

const router = useRouter()
const authStore = useAuthStore()

const formRef = ref(null)
const loading = ref(false)
const errorMsg = ref('')

const form = reactive({
  username: '',
  password: ''
})

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 2, max: 30, message: '用户名长度 2-30 个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 4, message: '密码至少 4 位', trigger: 'blur' }
  ]
}

async function handleLogin() {
  if (!formRef.value) return
  formRef.value.validate(async (valid) => {
    if (!valid) return
    loading.value = true
    errorMsg.value = ''
    try {
      await authStore.login(form.username, form.password)
      router.push('/dashboard')
    } catch (e) {
      errorMsg.value = e?.response?.data?.detail || '用户名或密码错误，请重试'
    } finally {
      loading.value = false
    }
  })
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-page);
  position: relative;
  overflow: hidden;
}

/* Light grid overlay */
.bg-grid {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(37, 99, 235, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(37, 99, 235, 0.03) 1px, transparent 1px);
  background-size: 40px 40px;
  pointer-events: none;
}

/* Login Card */
.login-card {
  width: 440px;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: 44px 40px 36px;
  box-shadow: 0 10px 30px -5px rgba(0, 0, 0, 0.05), 0 4px 6px -2px rgba(0, 0, 0, 0.025);
  position: relative;
  z-index: 10;
  animation: cardEntrance 0.5s ease-out both;
  overflow: hidden;
}

.card-glow {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 4px;
  background: var(--primary);
}

@keyframes cardEntrance {
  from { opacity: 0; transform: translateY(20px); }
  to   { opacity: 1; transform: translateY(0); }
}

.card-header {
  text-align: center;
  margin-bottom: 34px;
}
.card-logo {
  width: 64px;
  height: 64px;
  background: var(--primary-light);
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--primary);
  margin: 0 auto 16px;
}
.card-title {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 8px;
}
.card-subtitle {
  font-size: 14px;
  color: var(--text-secondary);
}

.login-form {
  display: flex;
  flex-direction: column;
}
.form-item {
  margin-bottom: 20px !important;
}

.login-input :deep(.el-input__wrapper) {
  background: var(--bg-input) !important;
  border: 1px solid var(--border-color) !important;
  border-radius: 8px !important;
  padding: 4px 16px !important;
  transition: all 0.25s ease !important;
  box-shadow: none !important;
}
.login-input :deep(.el-input__wrapper):hover {
  border-color: var(--border-color-hover) !important;
}
.login-input :deep(.el-input__wrapper.is-focus) {
  border-color: var(--primary) !important;
  box-shadow: 0 0 0 2px var(--primary-light) !important;
}
.login-input :deep(.el-input__inner) {
  color: var(--text-primary) !important;
  font-size: 14px !important;
  height: 42px !important;
}
.login-input :deep(.el-input__prefix-icon) {
  color: var(--text-muted) !important;
}

.error-alert {
  margin-bottom: 16px;
  border-radius: 8px !important;
}

.login-btn {
  width: 100%;
  height: 48px !important;
  font-size: 16px !important;
  font-weight: 600 !important;
  background: var(--primary) !important;
  border: none !important;
  border-radius: 8px !important;
  letter-spacing: 2px;
  margin-top: 8px;
  transition: all 0.25s ease !important;
  box-shadow: 0 2px 4px rgba(37, 99, 235, 0.2) !important;
}
.login-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  background: var(--primary-hover) !important;
  box-shadow: 0 4px 8px rgba(37, 99, 235, 0.3) !important;
}
.login-btn:active {
  transform: translateY(0);
}

.card-footer {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  text-align: center;
  margin-top: 24px;
  font-size: 13px;
  color: var(--text-secondary);
  padding: 12px;
  background: var(--bg-page);
  border-radius: 8px;
}

.page-footer {
  position: fixed;
  bottom: 24px;
  color: var(--text-muted);
  font-size: 13px;
  z-index: 10;
}

/* Error transition */
.err-fade-enter-active, .err-fade-leave-active {
  transition: all 0.3s ease;
}
.err-fade-enter-from, .err-fade-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}
</style>
