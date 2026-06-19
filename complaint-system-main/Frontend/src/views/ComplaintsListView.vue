<template>
  <div class="complaints-list-page font-[Cairo]" dir="rtl">

    <!-- Hero -->
    <header class="hero-section">
      <div class="hero-overlay"></div>
      <div class="hero-content">
        <div class="badge-ai mb-6">
          <span class="text-xs font-black tracking-widest text-red-100 uppercase">متابعة دقيقة لكل بلاغ</span>
        </div>
        <h1 class="main-title text-4xl md:text-6xl mb-4">تتبع شكواي</h1>
        <p class="main-description text-lg max-w-2xl mx-auto">
          أدخل رقم بلاغك لمتابعة حالته لحظة بلحظة والاطلاع على آخر التحديثات.
        </p>
      </div>
    </header>

    <main class="py-20 bg-[#f8fafc]">
      <div class="container-limited">

        <!-- Search Bar -->
        <div class="max-w-3xl mx-auto mb-16">
          <div class="bg-white p-2 rounded-[2rem] shadow-xl flex gap-2 border border-slate-100">
            <el-input
              v-model="searchId"
              placeholder="أدخل رقم البلاغ (مثال: 101)"
              class="search-input-modern flex-1"
              @keyup.enter="findComplaint"
              :disabled="loading"
            >
              <template #prefix>
                <el-icon class="text-slate-400 mr-2"><Search /></el-icon>
              </template>
            </el-input>
            <el-button
              color="#b30000" round
              class="px-10 h-14 font-black text-white"
              :loading="loading"
              @click="findComplaint"
            >
              بحث الآن
            </el-button>
          </div>
          <transition name="el-fade-in">
            <p v-if="searchError" class="text-center text-red-500 text-xs font-bold mt-4 animate-shake">
              {{ searchError }}
            </p>
          </transition>
        </div>

        <!-- Empty State -->
        <div v-if="!selectedComplaint && !loading" class="text-center py-20 opacity-40">
          <div class="text-7xl mb-6">📂</div>
          <p class="font-black text-slate-800">يرجى إدخال رقم البلاغ لعرض التفاصيل</p>
        </div>

        <!-- Complaint Details -->
        <transition name="el-zoom-in-bottom">
          <div v-if="selectedComplaint" class="space-y-8 max-w-5xl mx-auto">

            <!-- Main Card -->
            <div class="bg-white rounded-[3rem] p-12 shadow-xl shadow-slate-200/50 border border-slate-50 relative overflow-hidden">
              <div class="absolute top-0 right-0 w-3 h-full rounded-r-[3rem]"
                   :style="{ backgroundColor: getStatusColor(selectedComplaint.status) }">
              </div>

              <div class="flex justify-between items-start mb-10">
                <div>
                  <span class="text-[10px] font-black text-slate-400 uppercase tracking-widest mb-1 block">تفاصيل البلاغ</span>
                  <h2 class="text-3xl font-black text-slate-800">
                    #{{ selectedComplaint.id }} — {{ selectedComplaint.title }}
                  </h2>
                </div>
                <el-tag :type="getStatusType(selectedComplaint.status)" effect="dark" class="rounded-full px-6 py-2 font-black">
                  {{ getStatusLabel(selectedComplaint.status) }}
                </el-tag>
              </div>

              <!-- Info Grid -->
              <div class="grid grid-cols-1 md:grid-cols-3 gap-8 mb-10">
                <div class="info-chip">
                  <p class="chip-label">التصنيف</p>
                  <p class="chip-value">{{ categoryLabel(selectedComplaint.category) }}</p>
                </div>
                <div class="info-chip">
                  <p class="chip-label">الأولوية</p>
                  <el-tag :type="getPriorityType(selectedComplaint.priority)" effect="light" class="rounded-xl font-bold mt-1">
                    {{ priorityLabel(selectedComplaint.priority) }}
                  </el-tag>
                </div>
                <div class="info-chip">
                  <p class="chip-label">تاريخ التقديم</p>
                  <p class="chip-value">
                    {{ selectedComplaint.created_at
                        ? new Date(selectedComplaint.created_at).toLocaleDateString('ar-EG', { year:'numeric', month:'long', day:'numeric' })
                        : '—' }}
                  </p>
                </div>
              </div>

              <!-- Description -->
              <div class="bg-slate-50 p-8 rounded-3xl border border-slate-100 mb-10">
                <p class="text-[10px] font-black text-slate-400 uppercase mb-3">تفاصيل الشكوى</p>
                <p class="text-slate-700 leading-loose font-medium">{{ selectedComplaint.description }}</p>
              </div>

              <!-- AI Summary -->
              <div v-if="selectedComplaint.ai_summary" class="bg-blue-50 p-8 rounded-3xl border border-blue-100 mb-10">
                <p class="text-[10px] font-black text-blue-400 uppercase mb-3 flex items-center gap-2">
                  <el-icon><MagicStick /></el-icon> ملخص الذكاء الاصطناعي
                </p>
                <p class="text-blue-800 leading-loose font-medium italic">{{ selectedComplaint.ai_summary }}</p>
              </div>

              <!-- المرفقات -->
              <div v-if="selectedComplaint.attachments && selectedComplaint.attachments.length" class="mt-6">
                <p class="text-[10px] font-black text-slate-400 uppercase mb-4 flex items-center gap-2">
                  📎 الصور المرفقة ({{ selectedComplaint.attachments.length }})
                </p>
                <div class="grid grid-cols-2 md:grid-cols-3 gap-3">
                  <div
                    v-for="att in selectedComplaint.attachments"
                    :key="att.id"
                    class="relative group rounded-2xl overflow-hidden border border-slate-100 cursor-pointer"
                    @click="enlargedImg = att.file_url; showImg = true"
                  >
                    <img :src="att.file_url" class="w-full h-32 object-cover group-hover:scale-105 transition-transform duration-300" />
                    <div class="absolute inset-0 bg-black/0 group-hover:bg-black/30 transition-all flex items-center justify-center">
                      <span class="text-white font-black opacity-0 group-hover:opacity-100 text-xs">🔍 تكبير</span>
                    </div>
                    <div v-if="att.ai_analysis" class="p-2 bg-white border-t">
                      <p class="text-[9px] text-blue-600 font-black mb-0.5">🤖 AI</p>
                      <p class="text-[10px] text-slate-600 line-clamp-2">{{ att.ai_analysis }}</p>
                    </div>
                  </div>
                </div>
              </div>

              <!-- Add Comment -->
              <div class="mt-10 pt-8 border-t border-slate-100">
                <h5 class="font-black text-slate-800 text-xs uppercase mb-4">إضافة تعليق</h5>
                <div class="flex gap-3">
                  <el-input
                    v-model="newComment"
                    placeholder="اكتب تعليقك أو استفساراتك هنا..."
                    class="modern-input-small"
                    @keyup.enter="submitComment"
                  />
                  <el-button
                    color="#b30000"
                    class="h-12 px-8 rounded-xl font-bold"
                    :loading="commentLoading"
                    @click="submitComment"
                  >
                    إرسال
                  </el-button>
                </div>
              </div>
            </div>

            <!-- Comments Timeline -->
            <div class="bg-white rounded-[3rem] p-10 shadow-sm border border-slate-100">
              <h4 class="font-black text-slate-800 text-sm mb-8 flex items-center gap-2">
                <el-icon color="#b30000"><ChatLineSquare /></el-icon>
                سجل المتابعة والتعليقات
              </h4>

              <div v-if="selectedComplaint.comments && selectedComplaint.comments.length" class="space-y-6">
                <div
                  v-for="(c, i) in selectedComplaint.comments"
                  :key="i"
                  class="flex gap-4 p-6 bg-slate-50 rounded-3xl border border-slate-100"
                >
                  <div class="w-10 h-10 bg-[#b30000] rounded-xl flex items-center justify-center font-black text-white text-sm flex-shrink-0">
                    {{ i + 1 }}
                  </div>
                  <div class="flex-1">
                    <div class="flex justify-between items-center mb-2">
                      <span class="font-bold text-slate-800 text-sm">ملاحظة المتابعة</span>
                      <span class="text-[10px] text-slate-400 font-bold">
                        {{ c.created_at
                            ? new Date(c.created_at).toLocaleDateString('ar-EG')
                            : '' }}
                      </span>
                    </div>
                    <p class="text-slate-600 text-sm leading-loose">{{ c.text }}</p>
                  </div>
                </div>
              </div>

              <div v-else class="text-center py-10 opacity-30 text-sm font-bold">
                لا توجد تعليقات حتى الآن.
              </div>
            </div>

          </div>
        </transition>

      </div>
    </main>

    <!-- Footer -->
    <footer class="modern-footer">
      <div class="container-limited">
        <div class="border-t border-white/5 pt-8 text-center text-[10px] opacity-40 font-bold tracking-widest text-white">
          جميع الحقوق محفوظة © ٢٠٢٦
        </div>
      </div>
    </footer>

  <!-- تكبير الصورة -->
  <el-dialog v-model="showImg" width="75%" center>
    <img v-if="enlargedImg" :src="enlargedImg" class="w-full rounded-2xl" />
  </el-dialog>

  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Search, Document, ChatLineSquare, MagicStick } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import api from '@/services/api'   // ✅ ربط حقيقي بالـ API

const searchId         = ref('')
const searchError      = ref('')
const loading          = ref(false)
const commentLoading   = ref(false)
const selectedComplaint = ref(null)
const newComment = ref('')
const enlargedImg  = ref('')
const showImg      = ref(false)

// ===== البحث عن الشكوى بالرقم من الـ API =====
const findComplaint = async () => {
  searchError.value      = ''
  selectedComplaint.value = null

  const id = Number(searchId.value.trim())
  if (!id || id <= 0) {
    searchError.value = 'يرجى إدخال رقم صحيح للبلاغ'
    return
  }

  loading.value = true
  try {
    const res = await api.get(`/complaints/${id}`)
    selectedComplaint.value = res.data
    searchId.value = ''
  } catch (err) {
    if (err.response?.status === 404) {
      searchError.value = 'عذراً، لا يوجد بلاغ مسجل بهذا الرقم.'
    } else {
      searchError.value = 'حدث خطأ أثناء البحث، حاول مجدداً.'
    }
  } finally {
    loading.value = false
  }
}

// ===== إرسال تعليق جديد =====
const submitComment = async () => {
  if (!newComment.value.trim() || !selectedComplaint.value) return

  commentLoading.value = true
  try {
    await api.post('/comments', {
      complaint_id: selectedComplaint.value.id,
      text:         newComment.value.trim(),
    })
    ElMessage.success('تم إرسال تعليقك بنجاح')
    newComment.value = ''
    // إعادة جلب الشكوى لعرض التعليق الجديد
    const res = await api.get(`/complaints/${selectedComplaint.value.id}`)
    selectedComplaint.value = res.data
  } catch {
    ElMessage.error('فشل إرسال التعليق، حاول مجدداً')
  } finally {
    commentLoading.value = false
  }
}

// ===== Helpers =====
const getStatusType  = (s) => ({ pending: 'warning', processing: 'primary', solved: 'success', rejected: 'danger' }[s] || 'info')
const getStatusColor = (s) => ({ pending: '#f59e0b',  processing: '#3b82f6',  solved: '#10b981',  rejected: '#ef4444' }[s] || '#94a3b8')
const getStatusLabel = (s) => ({ pending: 'قيد الانتظار', processing: 'قيد المعالجة', solved: 'تم الحل', rejected: 'مرفوضة' }[s] || s)
const getPriorityType = (p) => ({ urgent: 'danger', high: 'warning', normal: 'info' }[p] || 'info')
const priorityLabel   = (p) => ({ urgent: 'عاجلة', high: 'مرتفعة', normal: 'عادية' }[p] || p)
const categoryLabel   = (c) => ({ staff: 'إداري', infrastructure: 'بنية تحتية', services: 'خدمات عامة', social: 'اجتماعي', other: 'أخرى' }[c] || c)
</script>

<style scoped>
.container-limited { max-width: 1250px; margin: 0 auto; padding: 0 30px; }

.hero-section {
  position: relative; height: 45vh;
  background: url('https://i.pinimg.com/1200x/dd/08/5b/dd085b503402bcdd308d3faf4b6d5039.jpg') center/cover no-repeat fixed;
  display: flex; align-items: center; justify-content: center; overflow: hidden;
}
.hero-overlay {
  position: absolute; inset: 0;
  background: linear-gradient(135deg, rgba(15,23,42,0.98) 0%, rgba(179,0,0,0.6) 100%);
}
.hero-content  { position: relative; z-index: 10; color: #fff; text-align: center; padding: 0 20px; }
.badge-ai      { background: rgba(255,255,255,0.1); backdrop-filter: blur(10px); padding: 8px 24px; border-radius: 99px; display: inline-block; border: 1px solid rgba(255,255,255,0.15); }
.main-title    { font-weight: 900; letter-spacing: -2px; }

.info-chip    { background: #f8fafc; padding: 20px 24px; border-radius: 24px; border: 1px solid #f1f5f9; }
.chip-label   { font-size: 10px; font-weight: 900; color: #94a3b8; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 6px; }
.chip-value   { font-weight: 800; color: #1e293b; font-size: 0.95rem; }

.search-input-modern :deep(.el-input__wrapper) { box-shadow: none !important; border: none !important; padding-right: 20px; }
.search-input-modern :deep(.el-input__inner)   { font-weight: 700; font-size: 1rem; }

.modern-input-small :deep(.el-input__wrapper) {
  background-color: #f8fafc; border-radius: 12px !important;
  box-shadow: none !important; border: 1px solid #e2e8f0;
}

.modern-footer { background: #0f172a; padding: 40px 0; }

@keyframes shake { 0%,100% { transform: translateX(0); } 25% { transform: translateX(-5px); } 75% { transform: translateX(5px); } }
.animate-shake { animation: shake 0.4s ease-in-out; }
</style>