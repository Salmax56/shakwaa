<template>
  <div class="app-layout font-[Cairo]" dir="rtl">
    <aside class="sidebar bg-[#b30000]">
      <div class="sidebar-header border-b border-white/10 p-8 flex items-center gap-4">
        <div class="logo-box bg-white/15 p-3 rounded-2xl shadow-inner">
          <el-icon size="26" color="#fff"><Management /></el-icon>
        </div>
        <span class="text-white font-black text-xl tracking-tight">نظام الشكاوى</span>
      </div>

      <nav class="sidebar-menu p-6 space-y-3 mt-6">
        <router-link to="/dashboard"     class="menu-item" active-class="active-link"><el-icon><Grid /></el-icon><span>لوحة التحكم</span></router-link>
        <router-link to="/my-complaints" class="menu-item" active-class="active-link"><el-icon><Document /></el-icon><span>سجل الشكاوى</span></router-link>
        <router-link to="/users"         class="menu-item" active-class="active-link"><el-icon><UserFilled /></el-icon><span>إدارة المستخدمين</span></router-link>
      </nav>

      <div class="sidebar-footer p-6 mt-auto border-t border-white/10">
        <button @click="handleLogout" class="logout-btn w-full bg-black/20 hover:bg-black/40 text-white rounded-2xl p-4 flex items-center justify-center gap-3 transition-all">
          <el-icon><SwitchButton /></el-icon><span class="font-bold text-sm">تسجيل الخروج</span>
        </button>
      </div>
    </aside>

    <main class="main-content bg-[#f8fafc]">
      <header class="bg-white p-6 shadow-sm border-b border-slate-100 flex justify-between items-center px-12 sticky top-0 z-50">
        <div class="flex items-center gap-6">
          <div>
            <h2 class="text-xl font-black text-slate-800">سجل الشكاوى والمقترحات</h2>
            <p class="text-slate-400 text-xs font-bold uppercase tracking-widest mt-1">إدارة واستعراض البلاغات المرفوعة</p>
          </div>
        </div>
        <div class="bg-slate-50 px-6 py-2 rounded-2xl border border-slate-100">
          <span class="text-slate-400 text-[10px] font-black block uppercase">إجمالي النتائج</span>
          <span class="text-[#b30000] font-black text-lg">{{ filteredComplaints.length }} شكوى</span>
        </div>
      </header>

      <div class="p-12 space-y-8">
        <div class="bg-white rounded-[2.5rem] p-8 shadow-sm border border-slate-50">
          <div class="flex flex-wrap gap-4 mb-8">
            <el-input v-model="searchQuery" placeholder="بحث سريع..." class="w-72 custom-filter-box" clearable>
              <template #prefix><el-icon><Search /></el-icon></template>
            </el-input>
            <el-select v-model="filterStatus" placeholder="الحالة" clearable class="w-44 custom-filter-box">
              <el-option label="قيد المعالجة" value="pending" />
              <el-option label="تم الحل"      value="solved" />
              <el-option label="مرفوضة"       value="rejected" />
            </el-select>
            <el-select v-model="filterPriority" placeholder="الأولوية" clearable class="w-44 custom-filter-box">
              <el-option label="عادية"     value="normal" />
              <el-option label="مرتفعة"   value="high" />
              <el-option label="عاجلة"    value="urgent" />
            </el-select>
          </div>

          <el-table
            :data="filteredComplaints"
            v-loading="loading"
            style="width: 100%"
            class="complaints-table rounded-2xl overflow-hidden"
            header-cell-class-name="bg-slate-50 text-slate-900 font-black py-4"
          >
            <el-table-column prop="id" label="رقم البلاغ" width="100" align="center">
              <template #default="scope">
                <span class="font-black text-slate-400 text-xs">#{{ scope.row.id }}</span>
              </template>
            </el-table-column>

            <el-table-column prop="title" label="عنوان الشكوى" min-width="200">
              <template #default="scope">
                <span class="font-bold text-slate-800">{{ scope.row.title }}</span>
              </template>
            </el-table-column>

            <el-table-column prop="category" label="التصنيف" width="140" align="center">
              <template #default="scope">
                <el-tag effect="plain" class="rounded-lg font-bold border-slate-200">{{ categoryLabel(scope.row.category) }}</el-tag>
              </template>
            </el-table-column>

            <el-table-column prop="priority" label="الأولوية" width="110" align="center">
              <template #default="scope">
                <el-tag :type="getPriorityType(scope.row.priority)" effect="light" class="rounded-lg font-bold">
                  {{ priorityLabel(scope.row.priority) }}
                </el-tag>
              </template>
            </el-table-column>

            <el-table-column label="الحالة" width="130" align="center">
              <template #default="scope">
                <el-tag :type="getStatusType(scope.row.status)" effect="light" class="rounded-lg font-bold">
                  {{ statusLabel(scope.row.status) }}
                </el-tag>
              </template>
            </el-table-column>

            <el-table-column label="الإجراءات" width="230" align="center">
              <template #default="scope">
                <div class="flex gap-2 justify-center">
                  <el-button link type="primary" color="#b30000" @click="viewDetails(scope.row)" class="font-bold text-xs">عرض</el-button>
                  <el-button link type="info" @click="getBrief(scope.row)" class="font-bold text-xs text-blue-600 ai-btn">
                    <el-icon class="ml-1"><MagicStick /></el-icon> ملخص AI
                  </el-button>
                  <el-select
                    v-model="scope.row.status"
                    size="small"
                    class="status-select w-28"
                    @change="(val) => updateStatus(scope.row, val)"
                  >
                    <el-option label="قيد المعالجة" value="pending" />
                    <el-option label="تم الحل"      value="solved" />
                    <el-option label="مرفوضة"       value="rejected" />
                  </el-select>
                  <el-button link type="danger" @click="handleDelete(scope.row)" class="font-bold text-xs">حذف</el-button>
                </div>
              </template>
            </el-table-column>

            <template #empty>
              <div class="p-16 flex flex-col items-center justify-center">
                <el-icon size="48" class="text-slate-200 mb-4"><Search /></el-icon>
                <p class="text-slate-400 font-bold">لا توجد بلاغات تطابق البحث</p>
                <el-button @click="resetFilters" link class="mt-2 text-[#b30000] font-black underline">تصفير الفلاتر</el-button>
              </div>
            </template>
          </el-table>
        </div>
      </div>
    </main>

    <!-- AI Brief Dialog -->
    <el-dialog v-model="briefDialogVisible" title="تحليل الذكاء الاصطناعي" width="35%" center class="ai-dialog">
      <div v-if="selectedComplaint" class="p-4 text-right">
        <div class="flex items-center gap-4 mb-6">
          <div class="p-3 bg-blue-50 rounded-2xl"><el-icon color="#2563eb" size="24"><MagicStick /></el-icon></div>
          <div>
            <h4 class="font-black text-slate-800">تقرير AI للبلاغ #{{ selectedComplaint.id }}</h4>
            <p class="text-slate-400 text-xs">ملخص تلقائي للشكوى</p>
          </div>
        </div>
        <div class="bg-slate-900 text-slate-100 p-8 rounded-[2rem] leading-loose italic border-r-8 border-blue-500 shadow-xl">
          {{ briefContent || 'جاري التحليل...' }}
        </div>
      </div>
    </el-dialog>

    <!-- Details Dialog -->
    <el-dialog v-model="dialogVisible" title="تفاصيل البلاغ" width="55%" center>
      <div v-if="selectedComplaint" class="p-4 text-right space-y-5">

        <!-- العنوان والحالة -->
        <div class="flex justify-between items-start">
          <h3 class="font-black text-xl text-[#b30000] flex-1 ml-4">{{ selectedComplaint.title }}</h3>
          <el-tag :type="getStatusType(selectedComplaint.status)" effect="light" class="font-bold rounded-xl shrink-0">
            {{ statusLabel(selectedComplaint.status) }}
          </el-tag>
        </div>

        <!-- التفاصيل -->
        <div class="bg-slate-50 p-5 rounded-2xl border border-slate-100">
          <p class="text-[10px] font-black text-slate-400 uppercase mb-2">وصف الشكوى</p>
          <p class="text-slate-700 leading-loose text-sm">{{ selectedComplaint.description || 'لا يوجد وصف تفصيلي.' }}</p>
        </div>

        <!-- AI Summary -->
        <div v-if="selectedComplaint.ai_summary" class="bg-blue-50 p-5 rounded-2xl border border-blue-100">
          <p class="text-[10px] font-black text-blue-400 uppercase mb-2 flex items-center gap-1">
            <el-icon size="10"><MagicStick /></el-icon> تحليل الذكاء الاصطناعي
          </p>
          <p class="text-blue-800 text-sm leading-loose italic">{{ selectedComplaint.ai_summary }}</p>
        </div>

        <!-- ═══ المرفقات ═══ -->
        <div v-if="attachmentsLoading" class="text-center py-4 text-slate-400 text-sm font-bold">
          <div class="inline-block w-5 h-5 border-2 border-[#b30000] border-t-transparent rounded-full animate-spin ml-2"></div>
          جارٍ تحميل المرفقات...
        </div>

        <div v-else-if="selectedAttachments.length" class="space-y-3">
          <p class="text-[10px] font-black text-slate-400 uppercase flex items-center gap-2">
            📎 المرفقات ({{ selectedAttachments.length }})
          </p>
          <div class="grid grid-cols-2 md:grid-cols-3 gap-3">
            <div
              v-for="att in selectedAttachments"
              :key="att.id"
              class="relative group rounded-2xl overflow-hidden border border-slate-100 bg-slate-50 cursor-pointer"
              @click="openImage(att.file_url)"
            >
              <img
                :src="att.file_url"
                :alt="att.file_name"
                class="w-full h-36 object-cover group-hover:scale-105 transition-transform duration-300"
              />
              <div class="absolute inset-0 bg-black/0 group-hover:bg-black/30 transition-all flex items-center justify-center">
                <span class="text-white font-black opacity-0 group-hover:opacity-100 text-xs">🔍 تكبير</span>
              </div>
              <!-- AI تحليل الصورة -->
              <div v-if="att.ai_analysis" class="p-3 border-t border-slate-100">
                <p class="text-[10px] font-black text-blue-500 mb-1 flex items-center gap-1">
                  <el-icon size="9"><MagicStick /></el-icon> تحليل AI
                </p>
                <p class="text-[10px] text-slate-600 leading-relaxed line-clamp-3">{{ att.ai_analysis }}</p>
              </div>
            </div>
          </div>
        </div>

        <div v-else-if="!attachmentsLoading" class="bg-slate-50 rounded-2xl p-4 text-center text-slate-400 text-xs font-bold border border-dashed border-slate-200">
          لا توجد صور مرفقة مع هذه الشكوى
        </div>

        <!-- التاريخ -->
        <div class="text-xs text-slate-400 font-bold border-t border-slate-100 pt-3">
          تاريخ التقديم: {{ selectedComplaint.created_at ? new Date(selectedComplaint.created_at).toLocaleDateString("ar-EG", {year:"numeric",month:"long",day:"numeric"}) : "—" }}
        </div>
      </div>
    </el-dialog>

    <!-- عرض الصورة بالحجم الكامل -->
    <el-dialog v-model="imageDialogVisible" width="80%" center :show-close="true">
      <img v-if="enlargedImage" :src="enlargedImage" class="w-full rounded-2xl" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Grid, Document, Management, SwitchButton, UserFilled, PieChart, Search, MagicStick } from '@element-plus/icons-vue'
import { ElMessageBox, ElMessage } from 'element-plus'
import api from '@/services/api'

const router = useRouter()

// ===== مفتاح الدور الموحّد =====
const userRole = localStorage.getItem('user_role') || 'admin'

const loading        = ref(false)
const searchQuery    = ref('')
const filterStatus   = ref('')
const filterPriority = ref('')
const complaints     = ref([])
const dialogVisible       = ref(false)
const briefDialogVisible  = ref(false)
const selectedComplaint   = ref(null)
const briefContent        = ref('')
const selectedAttachments = ref([])
const attachmentsLoading  = ref(false)
const imageDialogVisible  = ref(false)
const enlargedImage       = ref(null)

// جلب الشكاوى من الـ API
const fetchComplaints = async () => {
  loading.value = true
  try {
    const res = await api.get('/complaints')
    complaints.value = res.data
  } catch {
    ElMessage.error('تعذر جلب الشكاوى')
  } finally {
    loading.value = false
  }
}

onMounted(fetchComplaints)

const filteredComplaints = computed(() =>
  complaints.value.filter(item => {
    const s = searchQuery.value.trim().toLowerCase()
    const matchSearch   = !s || item.title.toLowerCase().includes(s) || String(item.id).includes(s)
    const matchStatus   = !filterStatus.value   || item.status === filterStatus.value
    const matchPriority = !filterPriority.value || item.priority === filterPriority.value
    return matchSearch && matchStatus && matchPriority
  })
)

const updateStatus = async (row, newStatus) => {
  try {
    await api.patch(`/complaints/${row.id}/status`, { status: newStatus })
    ElMessage.success('تم تحديث الحالة')
  } catch {
    ElMessage.error('فشل تحديث الحالة')
    fetchComplaints() // أعد الجلب لإرجاع القيمة الأصلية
  }
}

const getBrief = (row) => {
  selectedComplaint.value = row
  briefContent.value = row.ai_summary || `بناءً على التحليل: الشكوى تتعلق بـ (${row.title}). التصنيف: ${categoryLabel(row.category)}. الأولوية: ${priorityLabel(row.priority)}.`
  briefDialogVisible.value = true
}

const viewDetails = async (row) => {
  selectedComplaint.value   = row
  selectedAttachments.value = []
  dialogVisible.value       = true
  attachmentsLoading.value  = true
  try {
    const res = await api.get(`/complaints/${row.id}/attachments`)
    selectedAttachments.value = res.data
  } catch {
    selectedAttachments.value = []
  } finally {
    attachmentsLoading.value = false
  }
}

const openImage = (url) => {
  enlargedImage.value    = url
  imageDialogVisible.value = true
}

const handleDelete = (row) => {
  ElMessageBox.confirm('سيتم حذف الشكوى نهائياً، هل أنت متأكد؟', 'تنبيه', { type: 'error' }).then(async () => {
    try {
      await api.delete(`/complaints/${row.id}`)
      complaints.value = complaints.value.filter(c => c.id !== row.id)
      ElMessage.success('تم الحذف بنجاح')
    } catch { ElMessage.error('فشل الحذف') }
  })
}

const resetFilters = () => {
  searchQuery.value    = ''
  filterStatus.value   = ''
  filterPriority.value = ''
}

const handleLogout = () => { localStorage.clear(); router.push('/login') }

// helpers
const getStatusType   = (s) => ({ pending: 'warning', solved: 'success', rejected: 'danger' }[s] || 'info')
const getPriorityType = (p) => ({ urgent: 'danger', high: 'warning', normal: 'info' }[p] || 'info')
const statusLabel     = (s) => ({ pending: 'قيد المعالجة', solved: 'تم الحل', rejected: 'مرفوضة' }[s] || s)
const priorityLabel   = (p) => ({ urgent: 'عاجلة', high: 'مرتفعة', normal: 'عادية' }[p] || p)
const categoryLabel   = (c) => ({ staff: 'إداري', infrastructure: 'بنية تحتية', services: 'خدمات عامة', social: 'اجتماعي', other: 'أخرى' }[c] || c)
</script>

<style scoped>
.app-layout { display: flex; height: 100vh; overflow: hidden; }
.sidebar { width: 280px; display: flex; flex-direction: column; flex-shrink: 0; }
.menu-item { display: flex; align-items: center; gap: 15px; padding: 16px 24px; color: rgba(255,255,255,0.7); text-decoration: none; border-radius: 20px; margin-bottom: 8px; transition: 0.3s; font-size: 0.9rem; font-weight: 600; }
.menu-item:hover { background: rgba(255,255,255,0.1); color: white; }
.active-link { background: white !important; color: #b30000 !important; box-shadow: 0 10px 30px rgba(0,0,0,0.1); }
.main-content { flex: 1; overflow-y: auto; }
.custom-filter-box :deep(.el-input__wrapper) { border-radius: 14px; background: white; box-shadow: 0 2px 8px rgba(0,0,0,0.02) !important; border: 1px solid #edf2f7; }
.status-select :deep(.el-input__wrapper) { border-radius: 10px !important; font-size: 11px; }
.ai-btn:hover { background-color: #f0f7ff; border-radius: 8px; }
:deep(.el-dialog) { border-radius: 2.5rem !important; overflow: hidden; }
</style>