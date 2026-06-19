<template>
  <div class="login-page font-[Cairo]" dir="rtl">
    <div class="login-card shadow-2xl">
      
      <div class="image-side">
        <div class="logo-container">
          <div class="icon-wrapper">
            <img src="@/assets/logo.jpg" alt="System Logo" class="custom-logo-img" />
          </div>
          <h2 class="text-white text-3xl font-black mt-6 tracking-tight">نظام الشكاوى</h2>
          <p class="text-red-100 opacity-80 mt-2 font-bold">انضم إلينا اليوم</p>
          <div class="decor-dots"></div>
        </div>
      </div>

      <div class="form-side overflow-y-auto">
        <div class="form-header">
          <h1 class="welcome-text">إنشاء حساب</h1>
          <p class="sub-text">قم بتعبئة البيانات التالية للبدء</p>
        </div>

        <el-form 
          :model="registerForm" 
          :rules="rules" 
          ref="registerFormRef"
          class="mt-8 space-y-4"
        >
          <el-form-item prop="fullName">
            <label class="input-label">الاسم بالكامل</label>
            <el-input 
              v-model="registerForm.fullName" 
              placeholder="أدخل اسمك الثلاثي"
              prefix-icon="User"
              class="custom-input"
            />
          </el-form-item>

          <el-form-item prop="email">
            <label class="input-label">البريد الإلكتروني</label>
            <el-input 
              v-model="registerForm.email" 
              placeholder="example@mail.com"
              prefix-icon="Message"
              class="custom-input"
            />
          </el-form-item>

          <el-form-item prop="password">
            <label class="input-label">كلمة المرور</label>
            <el-input 
              v-model="registerForm.password" 
              type="password" 
              placeholder="••••••••" 
              show-password
              prefix-icon="Lock"
              class="custom-input"
            />
          </el-form-item>

          <el-form-item prop="confirmPassword">
            <label class="input-label">تأكيد كلمة المرور</label>
            <el-input 
              v-model="registerForm.confirmPassword" 
              type="password" 
              placeholder="••••••••" 
              show-password
              prefix-icon="Lock"
              class="custom-input"
            />
          </el-form-item>

          <div class="flex flex-col gap-3 pt-4">
            <el-button 
              type="primary" 
              class="login-btn w-full" 
              @click="submitForm(registerFormRef)"
            >
              إنشاء الحساب
            </el-button>

            <el-button 
              class="register-secondary-btn w-full" 
              @click="router.push('/login')"
            >
              لديك حساب؟ تسجيل دخول
            </el-button>
          </div>
        </el-form>
      </div>

    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import { User, Lock, Message } from '@element-plus/icons-vue'
import api from '@/services/api'

const router = useRouter()
const registerFormRef = ref(null)

const registerForm = reactive({
  fullName: '',
  email: '',
  password: '',
  confirmPassword: ''
})

const rules = {
  fullName: [{ required: true, message: 'يرجى إدخال الاسم', trigger: 'blur' }],
  email: [
    { required: true, message: 'البريد الإلكتروني مطلوب', trigger: 'blur' },
    { type: 'email', message: 'يرجى إدخال بريد صحيح', trigger: 'blur' }
  ],
  password: [
    { required: true, message: 'كلمة المرور مطلوبة', trigger: 'blur' },
    { min: 6, message: 'يجب ألا تقل عن 6 أحرف', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: 'يرجى تأكيد كلمة المرور', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== registerForm.password) {
          callback(new Error('كلمات المرور غير متطابقة'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

const submitForm = async (formEl) => {
  if (!formEl) return
  await formEl.validate(async (valid) => {
    if (!valid) {
      ElMessage.error('يرجى التأكد من البيانات')
      return
    }

    try {
      await api.post('/auth/register', {
        full_name: registerForm.fullName,
        email: registerForm.email,
        password: registerForm.password
      })

      ElMessage.success('تم إنشاء الحساب بنجاح، سجل دخولك')
      router.push('/login')

    } catch (err) {
      ElMessage.error(err.response?.data?.detail || 'حدث خطأ في إنشاء الحساب')
    }
  })
}
</script>

<script>
export default {
  name: 'CreateAccount'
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
}

.login-card {
  display: flex;
  width: 1050px;
  background: white;
  border-radius: 40px;
  overflow: hidden;
  min-height: 700px;
}

.image-side {
  flex: 1.1;
  background: linear-gradient(135deg, #b30000 0%, #0f172a 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.icon-wrapper {
  background: rgba(255, 255, 255, 0.15);
  padding: 25px;
  border-radius: 35px;
  backdrop-filter: blur(10px);
}

.custom-logo-img {
  width: 120px;
  height: 120px;
  object-fit: contain;
  border-radius: 15px;
}

.form-side {
  flex: 1;
  padding: 40px 60px;
}

.welcome-text {
  font-size: 2.5rem;
  font-weight: 900;
  color: #0f172a;
}

.input-label {
  display: block;
  font-weight: 800;
  margin-bottom: 5px;
  color: #334155;
  font-size: 0.9rem;
}

.custom-input :deep(.el-input__wrapper) {
  background-color: #f8fafc;
  border-radius: 15px;
  padding: 10px;
}

.login-btn {
  height: 55px !important;
  border-radius: 18px !important;
  background-color: #0f172a !important;
  font-weight: 900 !important;
}

.register-secondary-btn {
  height: 55px !important;
  border-radius: 18px !important;
  border: 2px solid #0f172a !important;
  color: #0f172a !important;
  font-weight: 900 !important;
  background: transparent !important;
}

.register-secondary-btn:hover {
  background-color: #f8fafc !important;
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-20px); }
}

.logo-container { animation: float 5s ease-in-out infinite; }
</style>