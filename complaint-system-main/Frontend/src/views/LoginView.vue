<template>
  <div class="login-page">
    <div class="login-card">
      <div class="image-side">
        <div class="logo-container">
          <div class="icon-wrapper">
            <el-icon :size="120" color="#fff"><Management /></el-icon>
          </div>
          <h2 class="text-white text-3xl font-black mt-6">نظام الشكاوى الذكي</h2>
          <p class="text-slate-300 mt-2">حلول تقنية لخدمة المواطن</p>
        </div>
      </div>

      <div class="form-side">
        <div class="welcome-section">
          <h1 class="welcome-text">تسجيل الدخول</h1>
          <p class="sub-text">مرحباً بك مجدداً، يرجى إدخال بياناتك</p>
        </div>

        <el-form :model="loginForm" class="mt-10 space-y-5" @submit.prevent="handleLogin">
          <el-form-item>
            <label class="input-label">البريد الإلكتروني</label>
            <el-input
              v-model="loginForm.username"
              placeholder="admin@mail.com"
              :prefix-icon="User"
              class="custom-input"
            />
          </el-form-item>

          <el-form-item>
            <label class="input-label">كلمة المرور</label>
            <el-input
              v-model="loginForm.password"
              type="password"
              placeholder="••••••••"
              show-password
              :prefix-icon="Lock"
              class="custom-input"
            />
          </el-form-item>

          <div class="flex flex-col gap-3 pt-4">
            <el-button
              type="primary"
              class="login-btn w-full"
              :loading="loading"
              @click="handleLogin"
            >
              دخول للنظام
            </el-button>

            <el-button
              class="register-secondary-btn w-full"
              @click="router.push('/create-account')"
            >
              إنشاء حساب جديد
            </el-button>
          </div>
        </el-form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { User, Lock, Management } from '@element-plus/icons-vue'
import api from '@/services/api'
import { ElMessage } from 'element-plus'

const router  = useRouter()
const loading = ref(false)

const loginForm = reactive({ username: '', password: '' })

const handleLogin = async () => {
  if (!loginForm.username || !loginForm.password) {
    ElMessage.warning('يرجى إدخال البريد الإلكتروني وكلمة المرور')
    return
  }

  loading.value = true
  try {
    // FastAPI OAuth2PasswordRequestForm يحتاج form-urlencoded
    const params = new URLSearchParams()
    params.append('username', loginForm.username)
    params.append('password', loginForm.password)

    const response = await api.post('/auth/login', params, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    })

    // ===== حفظ البيانات بالمفاتيح الموحّدة =====
    localStorage.setItem('token',     response.data.access_token)
    localStorage.setItem('user_role', response.data.role)
    localStorage.setItem('user_name', response.data.full_name)
    localStorage.setItem('user_id',   response.data.user_id)

    ElMessage.success('تم تسجيل الدخول بنجاح')

    // توجيه ذكي حسب الدور
    if (response.data.role === 'admin') {
      router.push('/dashboard')
    } else {
      router.push('/')
    }

  } catch (error) {
    const msg = error.response?.data?.detail
    ElMessage.error(typeof msg === 'string' ? msg : 'بيانات الدخول غير صحيحة')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f1f5f9;
  padding: 20px;
  font-family: 'Cairo', sans-serif;
}

.login-card {
  display: flex;
  width: 1050px;
  background: white;
  border-radius: 40px;
  overflow: hidden;
  min-height: 650px;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
}

.image-side {
  flex: 1.1;
  background: linear-gradient(135deg, #b30000 0%, #0f172a 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.form-side {
  flex: 1;
  padding: 60px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.welcome-text {
  font-size: 2.2rem;
  font-weight: 900;
  color: #0f172a;
  margin-bottom: 8px;
}

.sub-text { color: #64748b; font-weight: 600; }

.input-label {
  display: block;
  font-weight: 700;
  margin-bottom: 8px;
  color: #334155;
  font-size: 0.9rem;
}

.custom-input :deep(.el-input__wrapper) {
  background-color: #f8fafc;
  border-radius: 12px;
  padding: 5px 12px;
  box-shadow: none;
  border: 1px solid #e2e8f0;
}

.custom-input :deep(.el-input__wrapper.is-focus) { border-color: #b30000; }

.login-btn {
  height: 50px !important;
  border-radius: 12px !important;
  background-color: #b30000 !important;
  border: none !important;
  font-weight: 700 !important;
  font-size: 1rem !important;
}

.register-secondary-btn {
  height: 50px !important;
  border-radius: 12px !important;
  border: 2px solid #0f172a !important;
  color: #0f172a !important;
  font-weight: 700 !important;
  background: transparent !important;
}

.logo-container {
  animation: float 4s ease-in-out infinite;
  text-align: center;
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50%       { transform: translateY(-15px); }
}
</style>