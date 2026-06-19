<template>
  <div class="home-container font-[Cairo]" dir="rtl">
    <!-- ===== HERO ===== -->
    <header class="hero-section">
      <div class="hero-overlay"></div>
      <div class="hero-content">
        <div class="badge-ai">
          <span class="text-xs font-black tracking-widest text-red-100 uppercase">المستقبل الذكي للخدمات الحكومية</span>
        </div>
        <h1 class="main-title">نظام إدارة الشكاوى الذكي</h1>
        <p class="main-description">
          بيئة آمنة وشفافة لتقديم بلاغاتك ومتابعتها لحظة بلحظة مع تحليلات فورية مدعومة بالذكاء الاصطناعي لضمان حقوقك.
        </p>

        <!-- ===== الأزرار الثلاثة ===== -->
        <div class="action-buttons">
          <!-- تسجيل الشكوى — أكبر وأبرز -->
          <el-button
            color="#b30000"
            size="large"
            class="btn-main-action btn-complaint group"
            @click="handleComplaintClick"
          >
            <el-icon :size="22" class="ml-2"><EditPen /></el-icon>
            تقديم شكوى جديدة
          </el-button>

          <div class="secondary-actions">
            <!-- متابعة الشكوى -->
            <el-button
              size="large"
              class="btn-secondary-action btn-track"
              @click="navigateTo('/list')"
            >
              <el-icon :size="18" class="ml-2"><Search /></el-icon>
              متابعة شكواي
            </el-button>

            <!-- تقديم اقتراح -->
            <el-button
              size="large"
              class="btn-secondary-action btn-suggest"
              @click="handleSuggestionClick"
            >
              <el-icon :size="18" class="ml-2"><Promotion /></el-icon>
              تقديم مقترح
            </el-button>
          </div>
        </div>
      </div>
    </header>

    <!-- ===== كيف يعمل النظام ===== -->
    <section class="about-system py-32 bg-[#f8fafc]">
      <div class="container-limited">
        <div class="text-center mb-20">
          <h2 class="section-title text-4xl font-black text-slate-800">كيف يعمل النظام؟</h2>
          <div class="h-1.5 w-24 bg-[#b30000] mx-auto mt-4 rounded-full"></div>
        </div>

        <el-row :gutter="40">
          <el-col :xs="24" :sm="8" v-for="(step, index) in steps" :key="index">
            <el-card shadow="hover" class="step-card group">
              <div class="step-header">
                <div class="step-icon-box group-hover:bg-[#b30000] group-hover:text-white transition-all">
                  <el-icon><component :is="step.icon" /></el-icon>
                </div>
                <div class="step-number-bg">{{ step.number }}</div>
              </div>
              <h3 class="font-black text-xl text-slate-800 mb-4">{{ step.title }}</h3>
              <p class="text-slate-500 text-sm leading-relaxed">{{ step.desc }}</p>
            </el-card>
          </el-col>
        </el-row>

        <!-- الجهات الحكومية -->
        <div class="mt-32 pt-20 border-t border-slate-200/60">
          <p class="text-center text-[10px] font-black text-slate-400 uppercase tracking-widest mb-12">الجهات الحكومية والوزارات المتصلة بالنظام</p>
          <div class="flex flex-wrap justify-center items-center gap-12 opacity-30 grayscale hover:opacity-100 hover:grayscale-0 transition-all duration-700">
            <div class="logo-item flex flex-col items-center gap-3 text-slate-600">
              <el-icon size="40"><OfficeBuilding /></el-icon>
              <span class="text-[10px] font-bold">وزارة الصحة</span>
            </div>
            <div class="logo-item flex flex-col items-center gap-3 text-slate-600">
              <el-icon size="40"><Van /></el-icon>
              <span class="text-[10px] font-bold">وزارة النقل</span>
            </div>
            <div class="logo-item flex flex-col items-center gap-3 text-slate-600">
              <el-icon size="40"><School /></el-icon>
              <span class="text-[10px] font-bold">وزارة التعليم</span>
            </div>
            <div class="logo-item flex flex-col items-center gap-3 text-slate-600">
              <el-icon size="40"><Management /></el-icon>
              <span class="text-[10px] font-bold">وزارة الإسكان</span>
            </div>
            <div class="logo-item flex flex-col items-center gap-3 text-slate-600">
              <el-icon size="40"><Coordinate /></el-icon>
              <span class="text-[10px] font-bold">وزارة البيئة</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- ===== FOOTER ===== -->
    <footer class="modern-footer text-white">
      <div class="container-limited">
        <el-row :gutter="60">
          <el-col :span="14" :xs="24">
            <div class="footer-logo mb-6">
              <div class="logo-icon-box">
                <el-icon color="#fff" :size="24"><SuccessFilled /></el-icon>
              </div>
              <span class="text-2xl font-black tracking-tight">نظام الشكاوى <span class="text-[#b30000]">المتطور</span></span>
            </div>
            <p class="footer-bio leading-loose opacity-70 max-w-lg">
              المنصة الرائدة لإدارة بلاغات المواطنين وضمان جودة الخدمات الحكومية باستخدام تقنيات الذكاء الاصطناعي وتحليل البيانات.
            </p>
          </el-col>
          <el-col :span="10" :xs="24" class="mt-10 md:mt-0">
            <h4 class="text-xl font-black mb-8 border-r-4 border-[#b30000] pr-4">تواصل معنا</h4>
            <div class="contact-item">
              <div class="c-icon"><el-icon><Location /></el-icon></div>
              <div>
                <label class="block text-[11px] text-slate-400 font-black mb-1">المقر الرئيسي</label>
                <span class="font-bold">القاهرة، المنطقة المركزية</span>
              </div>
            </div>
            <div class="contact-item mt-6">
              <div class="c-icon"><el-icon><Phone /></el-icon></div>
              <div>
                <label class="block text-[11px] text-slate-400 font-black mb-1">الدعم الفني</label>
                <span dir="ltr" class="font-bold">+20 123 456 789</span>
              </div>
            </div>
          </el-col>
        </el-row>
        <div class="border-t border-white/5 mt-20 pt-8 text-center text-[10px] opacity-40 font-bold tracking-widest">
          جميع الحقوق محفوظة © ٢٠٢٦
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Search, EditPen, Cpu, CircleCheck, Location, Phone, SuccessFilled, Promotion,
  OfficeBuilding, Van, School, Management, Coordinate
} from '@element-plus/icons-vue'

const router = useRouter()
const navigateTo = (path) => router.push(path)

// تقديم شكوى — يحتاج تسجيل دخول
const handleComplaintClick = () => {
  const token = localStorage.getItem('token')
  const role  = localStorage.getItem('user_role')
  if (!token) {
    ElMessage.warning('يرجى تسجيل الدخول أولاً لتقديم شكوى')
    router.push('/login')
    return
  }
  if (role !== 'user') {
    ElMessage.info('صفحة تقديم الشكاوى مخصصة للمواطنين')
    return
  }
  router.push('/add-complaint')
}

// تقديم مقترح — يحتاج تسجيل دخول
const handleSuggestionClick = () => {
  const token = localStorage.getItem('token')
  const role  = localStorage.getItem('user_role')
  if (!token) {
    ElMessage.warning('يرجى تسجيل الدخول أولاً لتقديم مقترح')
    router.push('/login')
    return
  }
  if (role !== 'user') {
    ElMessage.info('صفحة المقترحات مخصصة للمواطنين')
    return
  }
  router.push('/add-suggestion')
}

const steps = [
  { number: '01', title: 'التسجيل السريع',    desc: 'تقديم شكواك وتعبئة البيانات في أقل من دقيقتين بسهولة تامة.',                       icon: EditPen },
  { number: '02', title: 'المعالجة والتحليل', desc: 'تحويل الشكوى آلياً للقسم المختص باستخدام خوارزميات الذكاء الاصطناعي.',             icon: Cpu },
  { number: '03', title: 'الإغلاق والتقييم',  desc: 'بعد حل المشكلة، ننتظر منك تقييم جودة الخدمة لضمان رضاك.',                        icon: CircleCheck },
]
</script>

<style scoped>
.container-limited { max-width: 1250px; margin: 0 auto; padding: 0 30px; }

.hero-section {
  position: relative;
  height: 95vh;
  background: url('https://i.pinimg.com/1200x/dd/08/5b/dd085b503402bcdd308d3faf4b6d5039.jpg') center/cover no-repeat fixed;
  display: flex; align-items: center; justify-content: center; overflow: hidden;
}

.hero-overlay {
  position: absolute; inset: 0;
  background: linear-gradient(135deg, rgba(15, 23, 42, 0.95) 0%, rgba(179, 0, 0, 0.4) 100%);
}

.hero-content { position: relative; z-index: 10; color: #fff; text-align: center; padding: 0 20px; }

.badge-ai {
  background: rgba(255,255,255,0.1); backdrop-filter: blur(10px);
  padding: 8px 24px; border-radius: 99px; display: inline-block;
  margin-bottom: 30px; border: 1px solid rgba(255,255,255,0.15);
}

.main-title {
  font-size: clamp(2.5rem, 6vw, 4.5rem);
  font-weight: 900; margin-bottom: 25px; letter-spacing: -2px;
}

.main-description {
  font-size: 1.2rem; opacity: 0.85;
  max-width: 700px; margin: 0 auto 50px; line-height: 1.8;
}

/* ===== الأزرار الثلاثة ===== */
.action-buttons {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}

.btn-main-action {
  height: 72px !important;
  padding: 0 70px !important;
  font-size: 1.25rem !important;
  font-weight: 900 !important;
  border-radius: 22px !important;
  box-shadow: 0 25px 50px rgba(179, 0, 0, 0.4) !important;
  transition: all 0.35s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
  display: flex; align-items: center;
}

.btn-main-action:hover {
  transform: translateY(-5px);
  box-shadow: 0 35px 60px rgba(179, 0, 0, 0.55) !important;
}

.secondary-actions { display: flex; gap: 16px; }

.btn-secondary-action {
  height: 56px !important;
  padding: 0 36px !important;
  font-size: 1rem !important;
  font-weight: 800 !important;
  border-radius: 16px !important;
  background: rgba(255,255,255,0.12) !important;
  border: 1.5px solid rgba(255,255,255,0.3) !important;
  color: #fff !important;
  backdrop-filter: blur(8px);
  transition: all 0.3s ease !important;
  display: flex; align-items: center;
}

.btn-secondary-action:hover {
  background: rgba(255,255,255,0.22) !important;
  border-color: rgba(255,255,255,0.6) !important;
  transform: translateY(-3px);
}

/* كروت الخطوات */
.step-card {
  padding: 50px 30px; border-radius: 40px !important;
  border: 1px solid #f1f5f9 !important; position: relative;
  text-align: center; transition: all 0.4s ease;
}
.step-card:hover { transform: translateY(-15px); box-shadow: 0 40px 80px rgba(15,23,42,0.08) !important; }

.step-icon-box {
  width: 90px; height: 90px; background: #fff5f5; color: #b30000;
  border-radius: 28px; display: flex; align-items: center; justify-content: center;
  font-size: 38px; margin: 0 auto 30px; position: relative; z-index: 2;
}

.step-number-bg {
  position: absolute; top: 10px; left: 30px;
  font-size: 6rem; font-weight: 900; color: #f8fafc; z-index: 1;
}

/* الفوتر */
.modern-footer { background: #0f172a; padding: 120px 0 40px; }
.logo-icon-box { background: #b30000; width: 55px; height: 55px; border-radius: 18px; display: inline-flex; align-items: center; justify-content: center; margin-left: 20px; }
.footer-bio { font-size: 0.95rem; line-height: 2; margin-top: 20px; }
.c-icon { width: 50px; height: 50px; background: rgba(255,255,255,0.03); border-radius: 15px; display: flex; align-items: center; justify-content: center; color: #b30000; font-size: 20px; }
.contact-item { display: flex; gap: 20px; align-items: center; }
</style>