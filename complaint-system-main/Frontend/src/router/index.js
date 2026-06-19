import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import LoginView from '../views/LoginView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    // ===== صفحات عامة — لا تحتاج تسجيل دخول =====
    { path: '/',              name: 'home',           component: HomeView },
    { path: '/login',         name: 'login',          component: LoginView },
    { path: '/create-account',name: 'create-account', component: () => import('../views/CreateAccount.vue') },
    { path: '/about',         name: 'about',          component: () => import('../views/AboutView.vue') },
    // صفحة متابعة الشكوى عامة — أي زائر يقدر يتابع بالرقم
    { path: '/list',          name: 'list',           component: () => import('../views/ComplaintsListView.vue') },

    // ===== صفحات الأدمن فقط =====
    {
      path: '/dashboard',
      name: 'dashboard',
      component: () => import('../views/DashboardView.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/users',
      name: 'users',
      component: () => import('../views/UsersView.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/my-complaints',
      name: 'my-complaints',
      component: () => import('../views/MyComplaints.vue'),
      meta: { requiresAuth: true, role: 'admin' }
    },

    // ===== صفحات المستخدم المسجّل فقط =====
    {
      path: '/add-complaint',
      name: 'add-complaint',
      component: () => import('../views/AddComplaint.vue'),
      meta: { requiresAuth: true, role: 'user' }
    },
    {
      path: '/add-suggestion',
      name: 'add-suggestion',
      component: () => import('../views/AddSuggestion.vue'),
      meta: { requiresAuth: true, role: 'user' }
    },
  ]
})

// ===== منطق حماية الصفحات =====
router.beforeEach((to, from) => {
  const token    = localStorage.getItem('token')
  const userRole = localStorage.getItem('user_role')

  // 1. لو الصفحة محتاجة تسجيل دخول والمستخدم مش مسجّل
  if (to.meta.requiresAuth && !token) {
    return { name: 'login' }
  }

  // 2. لو الصفحة مخصصة لدور معيّن والمستخدم دوره مختلف
  if (to.meta.role && to.meta.role !== userRole) {
    // لو هو أدمن، حوّله للداشبورد
    if (userRole === 'admin') return { name: 'dashboard' }
    // لو هو يوزر عادي، حوّله للهوم
    return { name: 'home' }
  }

  // 3. لو مسجّل وبيحاول يدخل صفحة اللوجن أو التسجيل، حوّله لمكانه
  if ((to.name === 'login' || to.name === 'create-account') && token) {
    return userRole === 'admin' ? { name: 'dashboard' } : { name: 'home' }
  }

  return true
})

export default router



