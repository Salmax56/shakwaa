<template>
  <div class="add-complaint-page font-[Cairo]" dir="rtl">

    <header class="hero-section">
      <div class="hero-overlay"></div>
      <div class="hero-content">
        <div class="badge mb-6"><span>صوتك أمانة ومحل اهتمامنا</span></div>
        <h1 class="main-title">تقديم شكوى جديدة</h1>
        <p class="main-desc">ساهم في تحسين جودة الخدمات من خلال إيصال صوتك بوضوح</p>
      </div>
    </header>

    <main class="py-20 bg-[#f8fafc]">
      <div class="container-limited">
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-12">

          <div class="lg:col-span-1 space-y-6">
            <div class="bg-white p-8 rounded-[2rem] shadow-sm border border-slate-100">
              <h3 class="font-black text-slate-800 text-lg mb-6">نصائح للتقديم</h3>
              <ul class="space-y-4">
                <li v-for="tip in tips" :key="tip" class="flex gap-3 text-sm text-slate-500 leading-relaxed">
                  <el-icon color="#b30000" class="mt-0.5 shrink-0"><CircleCheck /></el-icon>
                  <span>{{ tip }}</span>
                </li>
              </ul>
            </div>
            <div class="bg-gradient-to-br from-slate-900 to-slate-800 p-8 rounded-[2rem] text-white">
              <div class="flex items-center gap-3 mb-4">
                <div class="w-10 h-10 bg-[#b30000] rounded-2xl flex items-center justify-center">
                  <el-icon size="20"><MagicStick /></el-icon>
                </div>
                <div>
                  <p class="font-black text-sm">توجيه ذكي بالـ AI</p>
                  <p class="text-slate-400 text-xs">بدون اختيار وزارة</p>
                </div>
              </div>
              <p class="text-slate-300 text-xs leading-relaxed">الذكاء الاصطناعي هيحلل شكواك تلقائياً ويوجهها للجهة الصح.</p>
            </div>
          </div>

          <div class="lg:col-span-2">
            <div class="bg-white p-10 rounded-[3rem] shadow-xl shadow-slate-200/50 border border-slate-50">
              <el-form :model="form" :rules="rules" ref="formRef" label-position="top" class="space-y-2">

                <div class="section-title">
                  <div class="section-line"></div><span>بيانات مقدم الشكوى</span><div class="section-line"></div>
                </div>

                <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <el-form-item prop="full_name">
                    <template #label><span class="field-label">الاسم الكامل <span class="text-red-500">*</span></span></template>
                    <el-input v-model="form.full_name" placeholder="الاسم الرباعي" class="modern-input" :disabled="form.is_anonymous" />
                  </el-form-item>
                  <el-form-item prop="national_id">
                    <template #label><span class="field-label">الرقم القومي <span class="text-red-500">*</span></span></template>
                    <el-input v-model="form.national_id" placeholder="14 رقم" class="modern-input" maxlength="14" :disabled="form.is_anonymous" />
                  </el-form-item>
                  <el-form-item prop="phone">
                    <template #label><span class="field-label">رقم الهاتف <span class="text-red-500">*</span></span></template>
                    <el-input v-model="form.phone" placeholder="01xxxxxxxxx" class="modern-input" maxlength="11" :disabled="form.is_anonymous" />
                  </el-form-item>
                  <el-form-item prop="location_id">
                    <template #label><span class="field-label">المحافظة <span class="text-red-500">*</span></span></template>
                    <el-select v-model="form.location_id" placeholder="اختر المحافظة" class="w-full modern-select" filterable>
                      <el-option v-for="loc in locations" :key="loc.id" :label="loc.name" :value="loc.id" />
                    </el-select>
                  </el-form-item>
                </div>

                <el-form-item prop="address">
                  <template #label><span class="field-label">العنوان التفصيلي <span class="text-red-500">*</span></span></template>
                  <el-input v-model="form.address" placeholder="الحي / القرية / الشارع / رقم المبنى" class="modern-input" />
                </el-form-item>

                <div class="anon-box">
                  <el-checkbox v-model="form.is_anonymous" @change="onAnonChange">
                    <span class="font-bold text-slate-700">إرسال الشكوى بشكل مجهول</span>
                  </el-checkbox>
                  <p class="text-[11px] text-slate-400 mt-1 mr-6">لن تُعرض بياناتك الشخصية للجهة المعنية</p>
                </div>

                <div class="section-title mt-4">
                  <div class="section-line"></div><span>تفاصيل الشكوى</span><div class="section-line"></div>
                </div>

                <el-form-item prop="title">
                  <template #label><span class="field-label">عنوان الشكوى <span class="text-red-500">*</span></span></template>
                  <el-input v-model="form.title" placeholder="اكتب عنواناً واضحاً يلخص المشكلة" class="modern-input" />
                </el-form-item>

                <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <el-form-item prop="category">
                    <template #label><span class="field-label">نوع الشكوى <span class="text-red-500">*</span></span></template>
                    <el-select v-model="form.category" placeholder="اختر النوع" class="w-full modern-select">
                      <el-option label="خدمات عامة (مياه، صحة، تعليم)" value="services" />
                      <el-option label="بنية تحتية (طرق، مرافق)" value="infrastructure" />
                      <el-option label="إداري (موظفون، وثائق)" value="staff" />
                      <el-option label="خدمات اجتماعية (معاشات، دعم)" value="social" />
                    </el-select>
                  </el-form-item>

                </div>

                <el-form-item prop="description">
                  <template #label><span class="field-label">وصف المشكلة بالتفصيل <span class="text-red-500">*</span></span></template>
                  <el-input v-model="form.description" type="textarea" :rows="6" placeholder="اكتب تفاصيل المشكلة، متى بدأت، وأي معلومات تساعد في حلها..." class="modern-textarea" />
                </el-form-item>

                <!-- رفع الصور -->
                <div class="upload-section">
                  <div class="section-title mt-2">
                    <div class="section-line"></div><span>صور المشكلة (اختياري)</span><div class="section-line"></div>
                  </div>

                  <div
                    class="upload-dropzone"
                    :class="{ 'dragover': isDragging }"
                    @dragover.prevent="isDragging = true"
                    @dragleave="isDragging = false"
                    @drop.prevent="onDrop"
                    @click="$refs.fileInput.click()"
                  >
                    <input ref="fileInput" type="file" accept="image/*" multiple class="hidden" @change="onFileSelect" />
                    <div v-if="!selectedImages.length" class="text-center">
                      <div class="text-4xl mb-3">📸</div>
                      <p class="font-bold text-slate-600 text-sm">اسحب الصور هنا أو اضغط للاختيار</p>
                      <p class="text-xs text-slate-400 mt-1">JPEG, PNG, WEBP — حد أقصى 10MB لكل صورة</p>
                    </div>
                    <div v-else class="flex flex-wrap gap-3">
                      <div
                        v-for="(img, i) in selectedImages"
                        :key="i"
                        class="relative w-24 h-24 rounded-2xl overflow-hidden border-2 border-slate-100 group"
                      >
                        <img :src="img.preview" class="w-full h-full object-cover" />
                        <div class="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 transition-all flex items-center justify-center">
                          <button @click.stop="removeImage(i)" class="text-white font-black text-lg">✕</button>
                        </div>
                        <div v-if="img.uploading" class="absolute inset-0 bg-black/60 flex items-center justify-center">
                          <div class="w-6 h-6 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                        </div>
                        <div v-if="img.done" class="absolute top-1 right-1 w-5 h-5 bg-green-500 rounded-full flex items-center justify-center text-white text-xs">✓</div>
                        <div v-if="img.error" class="absolute top-1 right-1 w-5 h-5 bg-red-500 rounded-full flex items-center justify-center text-white text-xs">!</div>
                      </div>
                      <div class="w-24 h-24 rounded-2xl border-2 border-dashed border-slate-200 flex items-center justify-center text-slate-400 cursor-pointer hover:border-[#b30000] transition-all" @click.stop="$refs.fileInput.click()">
                        <span class="text-2xl">+</span>
                      </div>
                    </div>
                  </div>

                  <!-- AI تحليل الصور -->
                  <div v-if="imageAnalyses.length" class="space-y-2 mt-3">
                    <div v-for="(analysis, i) in imageAnalyses" :key="i" class="bg-blue-50 rounded-2xl p-4 border border-blue-100">
                      <p class="text-[10px] font-black text-blue-400 uppercase mb-1 flex items-center gap-1">
                        <el-icon size="10"><MagicStick /></el-icon> تحليل AI للصورة {{ i + 1 }}
                      </p>
                      <p class="text-xs text-blue-800 leading-relaxed">{{ analysis }}</p>
                    </div>
                  </div>
                </div>

                <div class="flex gap-4 pt-6">
                  <el-button color="#b30000" class="submit-btn flex-1" :loading="loading" @click="handleSubmit">
                    <el-icon class="ml-2"><Promotion /></el-icon>
                    إرسال الشكوى الآن
                  </el-button>
                  <el-button class="reset-btn" @click="resetForm">مسح</el-button>
                </div>

              </el-form>
            </div>
          </div>
        </div>
      </div>
    </main>

    <!-- Dialog التوجيه -->
    <el-dialog v-model="routingDialogVisible" title="تحديد الجهة المختصة" width="420px" center :close-on-click-modal="false" :show-close="false">
      <div class="p-4 text-right">
        <div class="flex items-center gap-3 mb-6 bg-amber-50 p-4 rounded-2xl border border-amber-100">
          <el-icon color="#f59e0b" size="22"><WarningFilled /></el-icon>
          <p class="text-sm text-amber-800 font-bold">{{ routingReason }}</p>
        </div>
        <p class="text-slate-600 font-bold text-sm mb-4">اختر الجهة الأنسب لشكواك:</p>
        <div class="space-y-3">
          <button
            v-for="opt in routingOptions" :key="opt.id"
            @click="selectDepartment(opt)"
            class="w-full text-right p-5 rounded-2xl border-2 border-slate-100 hover:border-[#b30000] hover:bg-red-50 transition-all font-bold text-slate-700 flex items-center justify-between"
          >
            <span>{{ opt.name }}</span>
            <el-icon color="#b30000"><ArrowLeft /></el-icon>
          </button>
        </div>
      </div>
    </el-dialog>

    <!-- Dialog الاقتراحات المشابهة -->
    <el-dialog
      v-model="similarDialogVisible"
      title="💡 شكاوى مشابهة تم حلها سابقاً"
      width="500px"
      center
    >
      <div class="p-4 text-right space-y-4">
        <p class="text-sm text-slate-500 font-bold mb-4">
          بناءً على تحليل الذكاء الاصطناعي، هذه شكاوى مشابهة تم حلها — قد تساعد في تسريع حل شكواك:
        </p>
        <div
          v-for="s in similarSolutions"
          :key="s.id"
          class="bg-green-50 border border-green-100 rounded-2xl p-5"
        >
          <div class="flex items-start gap-3">
            <div class="w-8 h-8 bg-green-500 rounded-xl flex items-center justify-center flex-shrink-0 mt-0.5">
              <el-icon color="white" size="14"><CircleCheck /></el-icon>
            </div>
            <div>
              <p class="font-black text-slate-800 text-sm mb-1">#{{ s.id }} — {{ s.title }}</p>
              <p class="text-xs text-green-700 font-bold">✅ {{ s.solution_hint }}</p>
              <p class="text-xs text-slate-400 mt-1">{{ s.reason }}</p>
            </div>
          </div>
        </div>
      </div>
      <template #footer>
        <el-button color="#b30000" @click="similarDialogVisible = false" class="rounded-xl font-bold px-8">
          حسناً، شكراً
        </el-button>
      </template>
    </el-dialog>

    <footer class="bg-[#0f172a] py-10">
      <p class="text-center text-[10px] text-white/30 font-bold tracking-widest">جميع الحقوق محفوظة © ٢٠٢٦</p>
    </footer>
  </div>
</template>

<script setup>
import { reactive, ref, computed, onMounted } from 'vue'
import { CircleCheck, MagicStick, Promotion, WarningFilled, ArrowLeft } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '@/services/api'

const formRef  = ref(null)
const loading  = ref(false)
const locations = ref([])
const routingDialogVisible = ref(false)
const routingOptions       = ref([])
const routingReason        = ref('')
const pendingComplaintId   = ref(null)
const similarDialogVisible = ref(false)
const similarSolutions     = ref([])

const form = reactive({
  title:'', category:'', description:'',
  is_anonymous:false, full_name:'', national_id:'',
  phone:'', location_id:null, address:'',
})

const tips = [
  'كن دقيقاً في وصف المشكلة وتحديد الزمان والمكان.',
  'الذكاء الاصطناعي سيوجّه شكواك تلقائياً للجهة المختصة.',
  'يمكنك الإرسال بشكل مجهول للحفاظ على خصوصيتك.',
  'ستحصل على رقم بلاغ لمتابعة الشكوى لاحقاً.',
]

const rules = computed(() => ({
  title:       [{ required: true, message: 'يرجى إدخال عنوان الشكوى',    trigger: 'blur' }],
  category:    [{ required: true, message: 'يرجى اختيار نوع الشكوى',      trigger: 'change' }],

  description: [{ required: true, message: 'يرجى كتابة وصف الشكوى',      trigger: 'blur' }],
  location_id: [{ required: true, message: 'يرجى اختيار المحافظة',        trigger: 'change' }],
  address:     [{ required: true, message: 'يرجى كتابة العنوان التفصيلي', trigger: 'blur' }],
  ...(!form.is_anonymous ? {
    full_name:   [{ required: true, message: 'يرجى إدخال الاسم الكامل',   trigger: 'blur' }],
    national_id: [
      { required: true, message: 'يرجى إدخال الرقم القومي',               trigger: 'blur' },
      { pattern: /^\d{14}$/, message: 'الرقم القومي 14 رقم',               trigger: 'blur' },
    ],
    phone: [
      { required: true, message: 'يرجى إدخال رقم الهاتف',                 trigger: 'blur' },
      { pattern: /^01[0-2,5]\d{8}$/, message: 'رقم الهاتف غير صحيح',      trigger: 'blur' },
    ],
  } : {}),
}))

const onAnonChange = (val) => {
  if (val) { form.full_name = ''; form.national_id = ''; form.phone = '' }
  formRef.value?.clearValidate()
}

onMounted(async () => {
  try { const r = await api.get('/locations'); locations.value = r.data } catch {}
})

const handleSubmit = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) { ElMessage.error('يرجى ملء جميع الحقول المطلوبة'); return }

  loading.value = true
  try {
    const res = await api.post('/complaints', {
      title: form.title, category: form.category,
      description: form.description, is_anonymous: form.is_anonymous,
      location_id: form.location_id, address: form.address,
      full_name:   form.is_anonymous ? null : form.full_name,
      national_id: form.is_anonymous ? null : form.national_id,
      phone:       form.is_anonymous ? null : form.phone,
    })
    const routing = res.data.routing
    const complaintId = res.data.id

    // رفع الصور لو فيه
    if (selectedImages.value.length > 0) {
      await uploadImages(complaintId)
    }

    // عرض الأولوية اللي حددها الـ AI
    if (routing.priority && routing.priority !== 'normal') {
      const priorityLabels = { urgent: '🔴 عاجلة جداً', high: '🟠 مرتفعة' }
      ElMessage({
        message: `الذكاء الاصطناعي صنّف شكواك كـ: ${priorityLabels[routing.priority]}`,
        type: routing.priority === 'urgent' ? 'error' : 'warning',
        duration: 4000,
      })
    }

    if (!routing.auto_assigned) {
      pendingComplaintId.value   = complaintId
      routingOptions.value       = routing.options
      routingReason.value        = routing.reason
      routingDialogVisible.value = true
    } else {
      showSuccess(complaintId, routing.department_name)
      if (res.data.similar && res.data.similar.length > 0) {
        similarSolutions.value     = res.data.similar
        similarDialogVisible.value = true
      }
      resetForm()
    }
  } catch (err) {
    ElMessage.error(err.response?.data?.detail || 'حدث خطأ أثناء الإرسال')
  } finally { loading.value = false }
}

const selectDepartment = async (opt) => {
  try {
    await api.patch(`/complaints/${pendingComplaintId.value}/assign-department`, null, {
      params: { department_id: opt.id }
    })
    routingDialogVisible.value = false
    showSuccess(pendingComplaintId.value, opt.name)
    resetForm()
    // عرض الاقتراحات لو الـ API رجّع حاجة
    // (بيتحدث لو الـ assign endpoint رجّع similar)
  } catch { ElMessage.error('فشل تعيين الجهة') }
}

const showSuccess = (id, dept) => {
  ElMessageBox.alert(
    `تم استلام شكواك برقم <strong>#${id}</strong><br>تم توجيهها إلى: <strong>${dept}</strong>`,
    'تم الإرسال بنجاح ✓',
    { dangerouslyUseHTMLString: true, type: 'success', confirmButtonText: 'حسناً' }
  )
}

// ── الصور ──
const isDragging     = ref(false)
const selectedImages = ref([])   // { file, preview, uploading, done, error, id }
const imageAnalyses  = ref([])
const uploadedIds    = ref([])   // IDs المرفقات المرفوعة

const onFileSelect = (e) => {
  addFiles(Array.from(e.target.files))
  e.target.value = ''
}

const onDrop = (e) => {
  isDragging.value = false
  addFiles(Array.from(e.dataTransfer.files))
}

const addFiles = (files) => {
  files.forEach(file => {
    if (!file.type.startsWith('image/')) {
      ElMessage.warning(`${file.name}: نوع الملف غير مدعوم`)
      return
    }
    if (file.size > 10 * 1024 * 1024) {
      ElMessage.warning(`${file.name}: حجم الملف أكبر من 10MB`)
      return
    }
    const preview = URL.createObjectURL(file)
    selectedImages.value.push({ file, preview, uploading: false, done: false, error: false, id: null })
  })
}

const removeImage = (index) => {
  URL.revokeObjectURL(selectedImages.value[index].preview)
  selectedImages.value.splice(index, 1)
  imageAnalyses.value.splice(index, 1)
}

// رفع الصور بعد حفظ الشكوى
const uploadImages = async (complaintId) => {
  for (let i = 0; i < selectedImages.value.length; i++) {
    const img = selectedImages.value[i]
    if (img.done) continue

    img.uploading = true
    try {
      const formData = new FormData()
      formData.append('file', img.file)

      const res = await api.post(
        `/complaints/${complaintId}/upload`,
        formData,
        { headers: { 'Content-Type': 'multipart/form-data' } }
      )
      img.uploading = false
      img.done      = true
      img.id        = res.data.id

      if (res.data.ai_analysis) {
        imageAnalyses.value[i] = res.data.ai_analysis
      }
    } catch (err) {
      img.uploading = false
      img.error     = true
      ElMessage.error(`فشل رفع الصورة ${i + 1}: ${err.response?.data?.detail || 'خطأ'}`)
    }
  }
}

const resetForm = () => {
  formRef.value?.resetFields()
  Object.assign(form, { title:'', category:'', description:'',
    is_anonymous:false, full_name:'', national_id:'', phone:'', location_id:null, address:'' })
  selectedImages.value.forEach(img => URL.revokeObjectURL(img.preview))
  selectedImages.value = []
  imageAnalyses.value  = []
  uploadedIds.value    = []
}
</script>

<style scoped>
.container-limited { max-width: 1250px; margin: 0 auto; padding: 0 30px; }
.hero-section { position:relative; height:42vh; background:url('https://i.pinimg.com/1200x/dd/08/5b/dd085b503402bcdd308d3faf4b6d5039.jpg') center/cover no-repeat fixed; display:flex; align-items:center; justify-content:center; }
.hero-overlay { position:absolute; inset:0; background:linear-gradient(135deg,rgba(15,23,42,0.97),rgba(179,0,0,0.55)); }
.hero-content { position:relative; z-index:10; color:#fff; text-align:center; padding:0 20px; }
.badge { background:rgba(255,255,255,0.1); backdrop-filter:blur(10px); padding:8px 24px; border-radius:99px; display:inline-block; border:1px solid rgba(255,255,255,0.15); font-size:12px; font-weight:900; color:#fecaca; letter-spacing:2px; }
.main-title { font-size:clamp(2rem,5vw,3.5rem); font-weight:900; letter-spacing:-2px; margin-bottom:16px; }
.main-desc { font-size:1.1rem; opacity:0.8; }
.section-title { display:flex; align-items:center; gap:16px; margin:24px 0 20px; color:#64748b; font-size:11px; font-weight:900; text-transform:uppercase; letter-spacing:2px; }
.section-line { flex:1; height:1px; background:#f1f5f9; }
.field-label { font-weight:800; color:#334155; font-size:12px; display:block; padding-bottom:6px; }
.modern-input :deep(.el-input__wrapper),
.modern-select :deep(.el-select__wrapper),
.modern-textarea :deep(.el-textarea__inner) { background:#f8fafc; border-radius:14px!important; box-shadow:none!important; border:1.5px solid #e2e8f0; padding:10px 16px; transition:all 0.2s; }
.modern-input :deep(.el-input__wrapper:hover),.modern-select :deep(.el-select__wrapper:hover) { border-color:#b30000; }
.anon-box { background:#f8fafc; padding:16px 20px; border-radius:20px; border:1px solid #f1f5f9; }
.submit-btn { height:60px!important; border-radius:18px!important; font-size:1rem!important; font-weight:900!important; box-shadow:0 15px 35px rgba(179,0,0,0.25)!important; display:flex; align-items:center; justify-content:center; }
.reset-btn { height:60px!important; padding:0 28px!important; border-radius:18px!important; font-weight:700!important; color:#64748b!important; }

.upload-dropzone {
  border: 2px dashed #e2e8f0; border-radius: 20px;
  padding: 24px; cursor: pointer; transition: all 0.25s;
  min-height: 100px; display: flex; align-items: center; justify-content: center;
}
.upload-dropzone:hover, .upload-dropzone.dragover {
  border-color: #b30000; background: #fff5f5;
}
.hidden { display: none; }
</style>