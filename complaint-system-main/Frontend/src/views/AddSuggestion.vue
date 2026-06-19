<template>
  <div class="add-suggestion-page font-[Cairo]" dir="rtl">
    <header class="hero-section small-hero">
      <div class="hero-overlay idea-overlay"></div>
      <div class="hero-content">
        <div class="badge-ai mb-6">
          <span class="text-xs font-black tracking-widest text-red-100 uppercase">نحن نقدر أفكارك الإبداعية</span>
        </div>
        <h1 class="main-title text-4xl md:text-6xl mb-4">تقديم مقترح جديد</h1>
        <p class="main-description text-lg max-w-2xl mx-auto">
          هل لديك فكرة لتطوير الخدمات؟ شاركنا مقترحاتك لنبني معاً مستقبلاً أفضل.
        </p>
      </div>
    </header>

    <main class="py-20 bg-[#f8fafc]">
      <div class="container-limited">
        <div class="max-w-4xl mx-auto">
          <div class="bg-white p-12 rounded-[3rem] shadow-xl shadow-slate-200/50 border border-slate-50 relative overflow-hidden">
            <div class="absolute -top-10 -left-10 w-40 h-40 bg-red-50 rounded-full opacity-50"></div>

            <div class="text-center mb-12 relative z-10">
              <h2 class="text-2xl font-black text-slate-800">بيانات المقترح</h2>
              <p class="text-slate-400 text-sm mt-2 font-bold">يرجى شرح فكرتك بوضوح لنتمكن من دراستها</p>
            </div>

            <el-form
              :model="form"
              ref="formRef"
              label-position="top"
              class="custom-modern-form relative z-10"
            >
              <el-form-item prop="title">
                <template #label>
                  <span class="form-label-bold">عنوان الفكرة <span class="text-red-500">*</span></span>
                </template>
                <el-input
                  v-model="form.title"
                  placeholder="اكتب عنواناً جذاباً وملخصاً لفكرتك"
                  class="modern-input"
                />
              </el-form-item>

              <el-form-item prop="description">
                <template #label>
                  <span class="form-label-bold">تفاصيل المقترح <span class="text-red-500">*</span></span>
                </template>
                <el-input
                  v-model="form.description"
                  type="textarea"
                  :rows="8"
                  placeholder="اشرح لنا تفاصيل الفكرة، وكيف يمكن أن تساهم في تحسين جودة الخدمات الحكومية؟"
                  class="modern-textarea"
                />
              </el-form-item>

              <div class="flex justify-center mt-10">
                <el-button
                  type="primary"
                  color="#b30000"
                  class="submit-idea-btn px-16"
                  :loading="loading"
                  @click="onSubmit"
                >
                  إرسال المقترح الآن
                </el-button>
              </div>
            </el-form>
          </div>

          <div class="mt-12 grid grid-cols-1 md:grid-cols-2 gap-6">
            <div class="bg-blue-50 p-6 rounded-3xl border border-blue-100 flex items-center gap-4">
              <div class="text-2xl">🌍</div>
              <div>
                <h4 class="font-black text-blue-900 text-sm">تأثير مجتمعي</h4>
                <p class="text-blue-700/60 text-xs font-bold">مقترحك قد يغير حياة الآلاف للأفضل.</p>
              </div>
            </div>
            <div class="bg-green-50 p-6 rounded-3xl border border-green-100 flex items-center gap-4">
              <div class="text-2xl">⚡</div>
              <div>
                <h4 class="font-black text-green-900 text-sm">سرعة الاستجابة</h4>
                <p class="text-green-700/60 text-xs font-bold">نقوم بمراجعة جميع المقترحات خلال ٤٨ ساعة.</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>

    <footer class="modern-footer">
      <div class="container-limited">
        <div class="border-t border-white/5 pt-8 text-center text-[10px] opacity-40 font-bold tracking-widest text-white">
          جميع الحقوق محفوظة © ٢٠٢٦
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '@/services/api'   // ✅ ربط حقيقي بالـ API

const formRef = ref(null)
const loading = ref(false)

const form = reactive({ title: '', description: '' })

const onSubmit = async () => {
  if (!form.title.trim() || !form.description.trim()) {
    ElMessageBox.alert('برجاء ملء حقلي العنوان والتفاصيل قبل الإرسال.', 'تنبيه', {
      confirmButtonText: 'حسناً', type: 'warning', center: true,
      customClass: 'modern-message-box'
    })
    return
  }

  try {
    loading.value = true
    await api.post('/suggestions', {
      title:       form.title,
      description: form.description,
    })

    ElMessageBox.alert(
      'شكراً لك! تم استلام مقترحك بنجاح وسنقوم بدراسته بعناية خلال 48 ساعة.',
      'تم الإرسال ✓',
      { confirmButtonText: 'رائع', type: 'success', center: true, customClass: 'modern-message-box' }
    )
    form.title       = ''
    form.description = ''

  } catch (err) {
    ElMessage.error(err.response?.data?.detail || 'حدث خطأ أثناء الإرسال، حاول مرة أخرى')
  } finally {
    loading.value = false
  }
}
</script>

<style>
.modern-message-box { border-radius: 2.5rem !important; font-family: 'Cairo', sans-serif !important; }
.modern-message-box .el-button--primary { background-color: #b30000 !important; border-color: #b30000 !important; border-radius: 15px !important; font-weight: 900 !important; }
</style>

<style scoped>
.container-limited { max-width: 1250px; margin: 0 auto; padding: 0 30px; }

.hero-section {
  position: relative; height: 45vh;
  background: url('https://i.pinimg.com/1200x/dd/08/5b/dd085b503402bcdd308d3faf4b6d5039.jpg') center/cover no-repeat fixed;
  display: flex; align-items: center; justify-content: center; overflow: hidden;
}
.hero-overlay { position: absolute; inset: 0; background: linear-gradient(135deg, rgba(15,23,42,0.98) 0%, rgba(179,0,0,0.6) 100%); }
.idea-overlay { background: linear-gradient(135deg, rgba(15,23,42,0.98) 0%, rgba(0,100,179,0.4) 100%); }
.hero-content { position: relative; z-index: 10; color: #fff; text-align: center; padding: 0 20px; }
.badge-ai { background: rgba(255,255,255,0.1); backdrop-filter: blur(10px); padding: 8px 24px; border-radius: 99px; display: inline-block; border: 1px solid rgba(255,255,255,0.15); }
.main-title { font-weight: 900; letter-spacing: -2px; }

.form-label-bold { font-weight: 800; color: #334155; font-size: 13px; padding-bottom: 8px; display: block; }

.modern-input :deep(.el-input__wrapper),
.modern-textarea :deep(.el-textarea__inner) {
  background-color: #f8fafc; border-radius: 15px !important;
  box-shadow: none !important; border: 1px solid #e2e8f0; padding: 12px 20px !important; transition: all 0.3s;
}
.modern-input :deep(.el-input__wrapper):hover,
.modern-textarea :deep(.el-textarea__inner):hover { border-color: #b30000; }

.submit-idea-btn { height: 65px !important; border-radius: 20px !important; font-size: 1.1rem !important; font-weight: 900 !important; box-shadow: 0 20px 40px rgba(179,0,0,0.2) !important; }

.modern-footer { background: #0f172a; padding: 40px 0; }
</style>