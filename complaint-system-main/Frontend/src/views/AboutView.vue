<template>
  <div class="about-page font-[Cairo]" dir="rtl">
    <!-- Hero Section (Matching HomeView Style) -->
    <header class="hero-section small-hero">
      <div class="hero-overlay"></div>
      <div class="hero-content">
        <div class="badge-ai mb-6">
          <span class="text-xs font-black tracking-widest text-red-100 uppercase">عن نظامنا المتطور</span>
        </div>
        <h1 class="main-title text-4xl md:text-6xl mb-4">نبذة عنا</h1>
        <p class="main-description text-lg max-w-2xl mx-auto">
          نحن منصة رقمية تهدف إلى تسهيل التواصل بين المواطنين والجهات المعنية
          لحل المشكلات بسرعة وكفاءة وبأعلى مستوى من الشفافية.
        </p>
      </div>
    </header>

    <!-- Content Section -->
    <section class="py-32 bg-[#f8fafc]">
      <div class="container-limited">
        <div class="text-center mb-20">
          <h2 class="section-title text-4xl font-black text-slate-800">من نحن؟</h2>
          <div class="h-1.5 w-24 bg-[#b30000] mx-auto mt-4 rounded-full"></div>
          <p class="text-slate-500 mt-6 font-bold">صوتك مسموع وخدمتك أولويتنا</p>
        </div>

        <el-row :gutter="40">
          <el-col :xs="24" :sm="8">
            <el-card shadow="hover" class="step-card group">
              <div class="step-header">
                <div class="step-icon-box group-hover:bg-[#b30000] group-hover:text-white transition-all">
                  <el-icon><Aim /></el-icon>
                </div>
                <div class="step-number-bg">01</div>
              </div>
              <h3 class="font-black text-xl text-slate-800 mb-4">رؤيتنا</h3>
              <p class="text-slate-500 text-sm leading-relaxed">
                تحقيق الشفافية والسرعة في التعامل مع الشكاوى لضمان رضا المستخدمين في كل أنحاء الجمهورية.
              </p>
            </el-card>
          </el-col>

          <el-col :xs="24" :sm="8">
            <el-card shadow="hover" class="step-card group">
              <div class="step-header">
                <div class="step-icon-box group-hover:bg-[#b30000] group-hover:text-white transition-all">
                  <el-icon><Promotion /></el-icon>
                </div>
                <div class="step-number-bg">02</div>
              </div>
              <h3 class="font-black text-xl text-slate-800 mb-4">رسالتنا</h3>
              <p class="text-slate-500 text-sm leading-relaxed">
                تمكين المواطنين من إيصال صوتهم بسهولة وتوفير قناة فعالة وموثوقة للتواصل مع الجهات التنفيذية.
              </p>
            </el-card>
          </el-col>

          <el-col :xs="24" :sm="8">
            <el-card shadow="hover" class="step-card group">
              <div class="step-header">
                <div class="step-icon-box group-hover:bg-[#b30000] group-hover:text-white transition-all">
                  <el-icon><Opportunity /></el-icon>
                </div>
                <div class="step-number-bg">03</div>
              </div>
              <h3 class="font-black text-xl text-slate-800 mb-4">هدفنا</h3>
              <p class="text-slate-500 text-sm leading-relaxed">
                تحسين جودة الخدمات الحكومية من خلال تحليل الشكاوى وتطوير الأداء الإداري والخدمي بشكل مستمر.
              </p>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </section>

    <!-- CTA Section -->
    <section class="bg-[#b30000] py-20 text-center relative overflow-hidden">
      <div class="absolute top-0 left-0 w-64 h-64 bg-white/5 rounded-full -translate-x-1/2 -translate-y-1/2"></div>
      <div class="container-limited relative z-10">
        <h2 class="text-3xl font-black text-white mb-4">هل لديك شكوى أو مقترح؟</h2>
        <p class="text-red-100 mb-10 font-bold opacity-80">ابدأ الآن وساعدنا في تحسين مستوى الخدمات العامة</p>
        <el-button color="#fff" size="large" round class="cta-btn text-[#b30000] font-black" @click="$router.push('/add-complaint')">
          قدم شكوى الآن
        </el-button>
      </div>
    </section>

    <!-- Footer (Imported from HomeView) -->
    <footer class="modern-footer">
      <div class="container-limited">
        <el-row :gutter="60">
          <el-col :span="14" :xs="24">
            <div class="footer-logo mb-6">
              <div class="logo-icon-box">
                <el-icon color="#fff" :size="24"><SuccessFilled /></el-icon>
              </div>
              <span class="text-2xl font-black tracking-tight text-white">نظام الشكاوى <span class="text-[#b30000]">المتطور</span></span>
            </div>
            <p class="footer-bio leading-loose opacity-70 max-w-lg text-white/80">
              المنصة الرائدة لإدارة بلاغات المواطنين وضمان جودة الخدمات الحكومية والخاصة باستخدام تقنيات الربط الذكي وتحليل البيانات الجغرافي.
            </p>
          </el-col>

          <el-col :span="10" :xs="24" class="mt-10 md:mt-0">
            <h4 class="footer-h4 text-xl font-black mb-8 border-r-4 border-[#b30000] pr-4 text-white">تواصل معنا</h4>
            <div class="contact-grid text-white/80">
              <div class="contact-item">
                <div class="c-icon"><el-icon><Location /></el-icon></div>
                <div class="c-text">
                  <label class="block text-[11px] text-slate-400 font-black mb-1">المقر الرئيسي</label>
                  <span class="font-bold">القاهرة، المنطقة المركزية</span>
                </div>
              </div>
              <div class="contact-item mt-6">
                <div class="c-icon"><el-icon><Phone /></el-icon></div>
                <div class="c-text">
                  <label class="block text-[11px] text-slate-400 font-black mb-1">الدعم الفني</label>
                  <span dir="ltr" class="font-bold">+20 123 456 789</span>
                </div>
              </div>
            </div>
          </el-col>
        </el-row>
        
        <div class="footer-bottom border-t border-white/5 mt-20 pt-8 text-center text-[10px] opacity-40 font-bold tracking-widest text-white">
          جميع الحقوق محفوظة © ٢٠٢٦ 
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { SuccessFilled, Location, Phone, Aim, Promotion, Opportunity } from '@element-plus/icons-vue'
</script>

<style scoped>
/* إعدادات القياسات العامة */
.container-limited {
  max-width: 1250px;
  margin: 0 auto;
  padding: 0 30px;
}

/* القسم الرئيسي (Small Hero) */
.hero-section {
  position: relative;
  height: 50vh;
  background: url('https://i.pinimg.com/1200x/dd/08/5b/dd085b503402bcdd308d3faf4b6d5039.jpg') center/cover no-repeat fixed;
  display: flex; 
  align-items: center; 
  justify-content: center;
  overflow: hidden;
}

.hero-overlay {
  position: absolute; 
  inset: 0;
  background: linear-gradient(135deg, rgba(15, 23, 42, 0.98) 0%, rgba(179, 0, 0, 0.6) 100%);
}

.hero-content { position: relative; z-index: 10; color: #fff; text-align: center; padding: 0 20px; }

.badge-ai {
  background: rgba(255, 255, 255, 0.1);
  backdrop-filter: blur(10px);
  padding: 8px 24px;
  border-radius: 99px;
  display: inline-block;
  border: 1px solid rgba(255, 255, 255, 0.15);
}

.main-title { 
  font-weight: 900; 
  letter-spacing: -2px;
}

.main-description {
  opacity: 0.85;
  line-height: 1.8;
}

/* تنسيق كروت الخطوات (Vision/Mission Style) */
.step-card {
  padding: 50px 30px;
  border-radius: 40px !important;
  border: 1px solid #f1f5f9 !important;
  position: relative;
  text-align: center;
  transition: all 0.4s ease;
  height: 100%;
}

.step-card:hover {
  transform: translateY(-15px);
  box-shadow: 0 40px 80px rgba(15, 23, 42, 0.08) !important;
}

.step-icon-box {
  width: 90px;
  height: 90px;
  background: #fff5f5;
  color: #b30000;
  border-radius: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 38px;
  margin: 0 auto 30px;
  position: relative;
  z-index: 2;
}

.step-number-bg {
  position: absolute;
  top: 10px;
  left: 30px;
  font-size: 6rem;
  font-weight: 900;
  color: #f8fafc;
  z-index: 1;
}

.cta-btn {
  height: 60px !important;
  padding: 0 40px !important;
  font-size: 1.1rem !important;
  box-shadow: 0 15px 30px rgba(0, 0, 0, 0.1) !important;
}

/* الفوتر المودرن */
.modern-footer {
  background: #0f172a;
  color: #fff;
  padding: 100px 0 40px;
}

.logo-icon-box {
  background: #b30000;
  width: 55px;
  height: 55px;
  border-radius: 18px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  margin-left: 20px;
}

.footer-bio { font-size: 0.95rem; line-height: 2; margin-top: 20px; }

.c-icon {
  width: 50px;
  height: 50px;
  background: rgba(255,255,255,0.03);
  border-radius: 15px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #b30000;
  font-size: 20px;
}

.contact-item { display: flex; gap: 20px; align-items: center; }
</style>