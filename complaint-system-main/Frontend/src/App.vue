<template>
  <div id="app" dir="rtl" class="font-[Cairo]">
    <nav class="navbar-main">
      <div class="right-section">
        <img src="@/assets/logo.jpg" alt="نظام الشكاوى" class="logo-img" />
      </div>

      <div class="center-section">
        <!-- روابط المستخدم العادي فقط -->
        <template v-if="userRole === 'user'">
          <router-link to="/"               active-class="active-link" class="nav-item">الرئيسية</router-link>
          <router-link to="/about"          active-class="active-link" class="nav-item">نبذة عنا</router-link>
          <router-link to="/add-complaint"  active-class="active-link" class="nav-item">تقديم شكوى</router-link>
          <router-link to="/add-suggestion" active-class="active-link" class="nav-item">المقترحات</router-link>
          <router-link to="/list"           active-class="active-link" class="nav-item">تتبع الشكوى</router-link>
        </template>

        <!-- روابط الأدمن فقط -->
        <template v-if="userRole === 'admin'">
          <router-link to="/dashboard"     active-class="active-link" class="nav-item">لوحة التحكم</router-link>
          <router-link to="/my-complaints" active-class="active-link" class="nav-item">سجل الشكاوى</router-link>
          <router-link to="/users"         active-class="active-link" class="nav-item">إدارة المستخدمين</router-link>
        </template>

        <!-- روابط الزوار (غير مسجلين) -->
        <template v-if="!isLoggedIn">
          <router-link to="/"      active-class="active-link" class="nav-item">الرئيسية</router-link>
          <router-link to="/about" active-class="active-link" class="nav-item">نبذة عنا</router-link>
          <router-link to="/list"  active-class="active-link" class="nav-item">تتبع شكوى</router-link>
        </template>
      </div>

      <div class="left-section">
        <template v-if="!isLoggedIn">
          <router-link to="/login">
            <el-button type="danger" class="btn-primary-red">تسجيل الدخول</el-button>
          </router-link>
        </template>
        <template v-else>
          <span class="user-greeting">أهلاً، {{ userName }}</span>
          <el-button type="info" plain @click="handleLogout" class="logout-btn">تسجيل الخروج</el-button>
        </template>
      </div>
    </nav>

    <main class="main-content">
      <router-view />
    </main>

    <!-- شات بوت للمواطن فقط -->
    <ChatBotButton v-if="isLoggedIn && userRole === 'user'" />
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import ChatBotButton from '@/components/ChatBotButton.vue'

const router = useRouter()
const route  = useRoute()

const isLoggedIn = ref(false)
const userRole   = ref(null)
const userName   = ref('')

// ===== المفاتيح الموحّدة — نفس LoginView.vue =====
const checkAuth = () => {
  const token = localStorage.getItem('token')
  const role  = localStorage.getItem('user_role')
  const name  = localStorage.getItem('user_name')

  isLoggedIn.value = !!token
  userRole.value   = role || null
  userName.value   = name || ''
}

// تحديث حالة الـ auth عند كل تنقل بين الصفحات
watch(() => route.path, checkAuth)
onMounted(checkAuth)

// مراقبة localStorage من تابات تانية (مثلاً تسجيل خروج من تاب آخر)
window.addEventListener('storage', checkAuth)

const handleLogout = () => {
  localStorage.clear()
  isLoggedIn.value = false
  userRole.value   = null
  userName.value   = ''
  router.push('/login')
}
</script>

<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;900&display=swap');

body {
  margin: 0;
  font-family: 'Cairo', sans-serif;
  background-color: #fcfcfc;
}

.navbar-main {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 50px;
  height: 80px;
  background-color: #ffffff;
  box-shadow: 0 2px 15px rgba(0, 0, 0, 0.06);
  position: sticky;
  top: 0;
  z-index: 9999;
}

.logo-img {
  height: 70px;
  width: auto;
  display: block;
}

.center-section {
  display: flex;
  gap: 6px;
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
  white-space: nowrap;
}

.nav-item {
  text-decoration: none;
  color: #334155;
  font-weight: 700;
  font-size: 0.9rem;
  padding: 8px 14px;
  transition: all 0.25s ease;
  border-radius: 10px;
}

.nav-item:hover {
  color: #b30000;
  background: #fff5f5;
}

.active-link {
  background-color: #b30000 !important;
  color: white !important;
}

.btn-primary-red {
  background-color: #b30000 !important;
  border-color: #b30000 !important;
  font-weight: bold;
  border-radius: 10px !important;
}

.logout-btn {
  font-weight: bold;
  border-radius: 10px !important;
}

.user-greeting {
  font-weight: 800;
  color: #334155;
  font-size: 0.9rem;
  margin-left: 12px;
}

.main-content {
  min-height: calc(100vh - 80px);
}
</style>