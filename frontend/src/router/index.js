import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth.js'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/LoginView.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/components/AppLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        redirect: '/dashboard'
      },
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/DashboardView.vue'),
        meta: { title: '首页概览' }
      },
      {
        path: 'instruments',
        name: 'Instruments',
        component: () => import('@/views/InstrumentView.vue'),
        meta: { title: '仪器管理' }
      },
      {
        path: 'locations',
        name: 'Locations',
        component: () => import('@/views/LocationView.vue'),
        meta: { title: '地点总览' }
      },
      {
        path: 'borrow',
        name: 'Borrow',
        component: () => import('@/views/BorrowView.vue'),
        meta: { title: '借出登记' }
      },
      {
        path: 'return',
        name: 'Return',
        component: () => import('@/views/ReturnView.vue'),
        meta: { title: '归还登记' }
      },
      {
        path: 'records',
        name: 'Records',
        component: () => import('@/views/RecordsView.vue'),
        meta: { title: '借出记录' }
      },
      {
        path: 'teachers',
        name: 'Teachers',
        component: () => import('@/views/TeacherView.vue'),
        meta: { title: '教师管理', requiresAdmin: true }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  if (to.meta.requiresAuth !== false && !authStore.isLoggedIn) {
    next('/login')
  } else if (to.path === '/login' && authStore.isLoggedIn) {
    next('/dashboard')
  } else {
    next()
  }
})

export default router
