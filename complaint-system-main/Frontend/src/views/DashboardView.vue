<template>
  <div class="app-layout font-[Cairo]" dir="rtl">
    <aside class="sidebar bg-[#b30000] text-white shadow-2xl z-20 flex flex-col transition-all duration-300">
      <div class="p-6 text-center border-b border-white/10 flex flex-col items-center gap-2">
        <div class="bg-white/20 p-3 rounded-2xl mb-2 backdrop-blur-sm">
          <el-icon size="32" color="white"><Grid /></el-icon>
        </div>
        <h1 class="font-black text-xl tracking-wide">نظام الشكاوى الموحد</h1>
        <p class="text-xs text-white/70 font-bold uppercase tracking-widest">لوحة التحكم المركزية</p>
      </div>
      <nav class="sidebar-menu p-5 space-y-3 flex-1 overflow-y-auto">
        <router-link to="/dashboard" class="menu-item" active-class="active-link">
          <el-icon size="20"><Grid /></el-icon><span>لوحة التحكم</span>
        </router-link>
        <router-link to="/my-complaints" class="menu-item" active-class="active-link">
          <el-icon size="20"><Document /></el-icon><span>سجل البلاغات</span>
        </router-link>
        <router-link to="/users" class="menu-item" active-class="active-link">
          <el-icon size="20"><UserFilled /></el-icon><span>إدارة المستخدمين</span>
        </router-link>
      </nav>
      <div class="p-5 mt-auto border-t border-white/10 bg-black/10">
        <button @click="handleLogout" class="w-full bg-white/10 hover:bg-white/20 text-white rounded-xl p-4 flex items-center justify-center gap-3 transition-all duration-300 group">
          <el-icon class="group-hover:rotate-180 transition-transform duration-500"><SwitchButton /></el-icon>
          <span class="font-bold text-sm">تسجيل الخروج</span>
        </button>
      </div>
    </aside>

    <main class="main-content bg-[#f8fafc] flex-1 flex flex-col h-screen overflow-hidden relative">
      <header class="bg-white p-5 shadow-sm border-b border-slate-200 flex flex-col md:flex-row justify-between items-center px-8 z-10 gap-4 shrink-0">
        <div class="flex items-center gap-4 w-full md:w-auto">
          <div class="flex flex-col gap-1 w-full md:w-80">
            <label class="text-[10px] font-black text-slate-400 uppercase tracking-widest flex items-center gap-1">
              <el-icon><Filter /></el-icon> تصفية الإحصائيات حسب الجهة
            </label>
            <el-select v-model="selectedDept" filterable placeholder="إجمالي الشكاوى (القطاع العام)" class="custom-select-header w-full" @change="fetchStats" size="large">
              <el-option label="إجمالي الشكاوى (القطاع العام)" :value="null" />
              <el-option-group label="الجهات الحكومية">
                <el-option v-for="d in departments" :key="d.id" :label="d.name" :value="d.id" />
              </el-option-group>
            </el-select>
          </div>
          <el-button @click="fetchStats" color="#b30000" class="rounded-xl h-10 px-6 font-bold shadow-md hover:shadow-lg transition-all mt-4" :loading="loading">
            تحديث
          </el-button>
        </div>
        
        <div class="flex items-center gap-4">
          <span class="text-xs text-slate-400 font-bold bg-slate-100 px-3 py-1.5 rounded-lg flex items-center gap-2">
            <el-icon class="is-loading" v-if="loading"><Loading /></el-icon>
            <el-icon v-else color="#10b981"><Check /></el-icon>
            آخر تحديث: {{ lastUpdate }}
          </span>
          <el-button @click="exportToCSV" color="#10b981" class="rounded-xl h-10 px-6 font-bold text-white shadow-md hover:shadow-lg transition-all" :disabled="loading">
            <el-icon class="mr-2"><Download /></el-icon> تصدير إكسيل
          </el-button>
        </div>
      </header>

      <div class="p-8 space-y-8 overflow-y-auto flex-1 scroll-smooth" v-loading="loading">
        
        <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-6">
          <div v-for="(card, index) in statCards" :key="index" class="bg-white rounded-2xl p-5 border border-slate-100 shadow-sm hover:shadow-md transition-shadow flex items-center gap-4 relative overflow-hidden group">
            <div class="absolute -right-4 -top-4 opacity-5 group-hover:scale-150 transition-transform duration-700">
              <el-icon :size="100" :color="card.color"><component :is="card.icon" /></el-icon>
            </div>
            <div class="w-14 h-14 rounded-2xl flex items-center justify-center shrink-0 z-10 shadow-inner" :style="{ background: card.bg, color: card.color }">
              <el-icon size="24"><component :is="card.icon" /></el-icon>
            </div>
            <div class="z-10 flex-1">
              <p class="text-[11px] font-black text-slate-500 uppercase tracking-wide">{{ card.label }}</p>
              <p class="text-2xl font-black mt-1" :style="{ color: card.color }">{{ card.value.toLocaleString('ar-EG') }}</p>
            </div>
          </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div class="bg-white rounded-3xl border border-slate-100 shadow-sm overflow-hidden flex flex-col">
            <div class="bg-slate-50 border-b border-slate-100 p-4 px-6 flex justify-between items-center">
              <h3 class="font-black text-slate-700 text-sm flex items-center gap-2"><el-icon color="#f59e0b"><PieChart /></el-icon> حالة الشكاوى الحالية</h3>
            </div>
            <div class="p-6 flex-1 flex items-center justify-center min-h-[300px]">
              <apexchart v-if="statusPieSeries.length && hasData(statusPieSeries)" width="100%" height="280" type="donut" :options="statusPieOptions" :series="statusPieSeries" />
              <div v-else class="text-slate-400 font-bold text-sm bg-slate-50 px-6 py-4 rounded-xl border border-dashed border-slate-200">لا توجد بيانات للعرض</div>
            </div>
          </div>

          <div class="bg-white rounded-3xl border border-slate-100 shadow-sm overflow-hidden flex flex-col">
            <div class="bg-slate-50 border-b border-slate-100 p-4 px-6 flex justify-between items-center">
              <h3 class="font-black text-slate-700 text-sm flex items-center gap-2"><el-icon color="#2563eb"><FolderOpened /></el-icon> تصنيفات الشكاوى</h3>
            </div>
            <div class="p-6 flex-1 flex items-center justify-center min-h-[300px]">
              <apexchart v-if="pieSeries.length && hasData(pieSeries)" width="100%" height="280" type="donut" :options="pieOptions" :series="pieSeries" />
              <div v-else class="text-slate-400 font-bold text-sm bg-slate-50 px-6 py-4 rounded-xl border border-dashed border-slate-200">لا توجد بيانات للعرض</div>
            </div>
          </div>

          <div class="bg-white rounded-3xl border border-slate-100 shadow-sm overflow-hidden flex flex-col relative">
            <div class="absolute top-0 right-0 w-16 h-16 bg-red-500 opacity-5 rounded-bl-[100px]"></div>
            <div class="bg-slate-50 border-b border-slate-100 p-4 px-6 flex justify-between items-center">
              <h3 class="font-black text-slate-700 text-sm flex items-center gap-2"><el-icon color="#dc2626"><WarningFilled /></el-icon> مؤشر الخطورة (الأولوية)</h3>
            </div>
            <div class="p-6 flex-1 flex items-center justify-center min-h-[300px]">
              <apexchart v-if="prioritySeries.length && hasData(prioritySeries)" width="100%" height="280" type="donut" :options="priorityOptions" :series="prioritySeries" />
              <div v-else class="text-slate-400 font-bold text-sm bg-slate-50 px-6 py-4 rounded-xl border border-dashed border-slate-200">لا توجد بيانات للعرض</div>
            </div>
          </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div class="bg-white rounded-3xl border border-slate-100 shadow-sm overflow-hidden flex flex-col">
            <div class="bg-[#b30000] text-white p-4 px-6 flex justify-between items-center">
              <h3 class="font-black text-sm flex items-center gap-2"><el-icon><DataLine /></el-icon> حجم الضغط الفعلي والتكليفات للجهات</h3>
            </div>
            <div class="p-6 flex-1 min-h-[320px]">
              <apexchart v-if="deptVolumeSeries[0].data.length" width="100%" height="100%" type="bar" :options="deptVolumeOptions" :series="deptVolumeSeries" />
              <div v-else class="h-full flex items-center justify-center text-slate-400 font-bold text-sm bg-slate-50 rounded-xl border border-dashed border-slate-200">لا توجد بيانات للعرض</div>
            </div>
          </div>

          <div class="bg-white rounded-3xl border border-slate-100 shadow-sm overflow-hidden flex flex-col">
            <div class="bg-[#10b981] text-white p-4 px-6 flex justify-between items-center">
              <h3 class="font-black text-sm flex items-center gap-2"><el-icon><Trophy /></el-icon> ترتيب الجهات في نسبة الإنجاز والحل (%)</h3>
            </div>
            <div class="p-6 flex-1 min-h-[320px]">
              <apexchart v-if="barSeries[0].data.length" width="100%" height="100%" type="bar" :options="barOptions" :series="barSeries" />
              <div v-else class="h-full flex items-center justify-center text-slate-400 font-bold text-sm bg-slate-50 rounded-xl border border-dashed border-slate-200">لا توجد بيانات للعرض</div>
            </div>
          </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div class="bg-white rounded-3xl border border-slate-100 shadow-sm overflow-hidden flex flex-col">
            <div class="bg-slate-50 border-b border-slate-100 p-4 px-6 flex justify-between items-center">
              <h3 class="font-black text-slate-700 text-sm flex items-center gap-2"><el-icon color="#b30000"><TrendCharts /></el-icon> حركة ورود الشكاوى (آخر 6 شهور)</h3>
            </div>
            <div class="p-6 flex-1 min-h-[320px]">
              <apexchart v-if="lineSeries[0].data.length" width="100%" height="100%" type="area" :options="lineOptions" :series="lineSeries" />
              <div v-else class="h-full flex items-center justify-center text-slate-400 font-bold text-sm bg-slate-50 rounded-xl border border-dashed border-slate-200">لا توجد بيانات للعرض</div>
            </div>
          </div>

          <div class="bg-white rounded-3xl border border-slate-100 shadow-sm overflow-hidden flex flex-col">
            <div class="bg-slate-50 border-b border-slate-100 p-4 px-6 flex justify-between items-center">
              <h3 class="font-black text-slate-700 text-sm flex items-center gap-2"><el-icon color="#b30000"><MapLocation /></el-icon> التوزيع الجغرافي (أعلى 10 محافظات)</h3>
            </div>
            <div class="p-6 flex-1 min-h-[320px]">
              <apexchart v-if="govBarSeries[0].data.length" width="100%" height="100%" type="bar" :options="govBarOptions" :series="govBarSeries" />
              <div v-else class="h-full flex items-center justify-center text-slate-400 font-bold text-sm bg-slate-50 rounded-xl border border-dashed border-slate-200">لا توجد بيانات للعرض</div>
            </div>
          </div>
        </div>

        <div class="bg-white rounded-3xl border border-red-100 shadow-sm overflow-hidden">
          <div class="bg-red-50 border-b border-red-100 p-5 px-8 flex justify-between items-center">
            <h3 class="font-black text-red-700 text-base flex items-center gap-2">
              <el-icon class="animate-pulse is-loading" size="20"><Warning /></el-icon> قائمة البلاغات الحرجة والعاجلة المفتوحة
            </h3>
            <el-tag type="danger" effect="dark" class="font-bold rounded-xl px-4">{{ urgentComplaints.length }} بلاغ حرج</el-tag>
          </div>
          <el-table :data="urgentComplaints" style="width:100%" header-cell-class-name="bg-white text-slate-800 font-black py-4 border-b-2 border-slate-100" class="custom-table">
            <el-table-column prop="id" label="رقم" width="100">
              <template #default="s"><span class="font-black text-slate-600">{{ s.row.id }}</span></template>
            </el-table-column>
            <el-table-column prop="title" label="عنوان البلاغ" min-width="220">
              <template #default="s"><span class="font-bold text-[#b30000] truncate block">{{ s.row.title }}</span></template>
            </el-table-column>
            <el-table-column prop="sector" label="الجهة المختصة" min-width="160">
              <template #default="s">
                <div class="flex items-center gap-2">
                  <el-icon color="#64748b"><OfficeBuilding /></el-icon>
                  <span class="font-bold text-slate-700">{{ s.row.sector || 'غير محدد' }}</span>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="gov" label="المحافظة" width="130">
              <template #default="s">
                <el-tag type="info" effect="plain" class="rounded-lg font-bold border-slate-200 text-slate-600">{{ s.row.gov || 'غير محدد' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="الأولوية" width="120" align="center">
              <template #default="s">
                <el-tag :type="s.row.status === 'عاجل جداً' || s.row.priority === 'urgent' ? 'danger' : 'warning'" effect="light" class="rounded-xl font-black w-full border-0">
                  {{ s.row.status === 'عاجل جداً' || s.row.priority === 'urgent' ? 'عاجل جداً' : 'مرتفع' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="ملخص الذكاء الاصطناعي" min-width="250">
              <template #default="s">
                <div class="bg-slate-50 p-2 px-3 rounded-xl border border-slate-100 flex items-start gap-2">
                  <el-icon color="#8b5cf6" class="mt-0.5 shrink-0"><MagicStick /></el-icon>
                  <span class="text-[11px] leading-relaxed text-slate-600 font-semibold line-clamp-2" :title="s.row.ai_brief">{{ s.row.ai_brief || 'لم يتم التلخيص الآلي بعد' }}</span>
                </div>
              </template>
            </el-table-column>
            <template #empty>
              <div class="p-10 flex flex-col items-center justify-center text-slate-400">
                <el-icon size="40" class="mb-3 text-emerald-400"><CircleCheckFilled /></el-icon>
                <p class="font-black text-slate-500">لا توجد بلاغات حرجة مفتوحة حالياً!</p>
              </div>
            </template>
          </el-table>
        </div>
      </div>

      <AdminChatPanel :session-id="sessionId" class="fixed bottom-6 left-6 z-50 shadow-2xl" />
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { 
  Grid, Document, UserFilled, SwitchButton, Warning, MagicStick, 
  CircleCheck, Download, Loading, Check, PieChart, 
  FolderOpened, WarningFilled, DataLine, Trophy, TrendCharts, 
  MapLocation, OfficeBuilding, CircleCheckFilled, RefreshRight, DataAnalysis
} from '@element-plus/icons-vue'

// هنا دمجناهم في سطر واحد عشان الإيرور يختفي
import { ElMessage, ElNotification } from 'element-plus' 

import VueApexCharts from 'vue3-apexcharts'
import api from '@/services/api'
import AdminChatPanel from '@/components/AdminChatPanel.vue'
// --- System & State ---
const router = useRouter()
const loading = ref(true)
const lastUpdate = ref('—')
const sessionId = ref(`admin-${Date.now()}`)
const selectedDept = ref(null)
const departments = ref([])
const urgentComplaints = ref([])

// --- Stats Object ---
const stats = ref({
  total: 0, pending: 0, processing: 0, solved: 0, rejected: 0, urgent: 0, high: 0
})

const statCards = computed(() => [
  { label: 'إجمالي البلاغات', value: stats.value.total, icon: 'Document', color: '#0f172a', bg: '#f1f5f9' },
  { label: 'قيد الانتظار', value: stats.value.pending, icon: 'Warning', color: '#d97706', bg: '#fef3c7' },
  { label: 'قيد المعالجة', value: stats.value.processing, icon: 'MagicStick', color: '#2563eb', bg: '#dbeafe' },
  { label: 'تم حلها بنجاح', value: stats.value.solved, icon: 'CircleCheck', color: '#059669', bg: '#d1fae5' },
  { label: 'بلاغات عاجلة', value: stats.value.urgent, icon: 'WarningFilled', color: '#dc2626', bg: '#fee2e2' },
])

// --- Helper Functions ---
const catLabels = { services: 'خدمات عامة', infrastructure: 'بنية تحتية', staff: 'إداري', social: 'اجتماعي', other: 'أخرى' }
const monthNames = { '01': 'يناير', '02': 'فبراير', '03': 'مارس', '04': 'أبريل', '05': 'مايو', '06': 'يونيو', '07': 'يوليو', '08': 'أغسطس', '09': 'سبتمبر', '10': 'أكتوبر', '11': 'نوفمبر', '12': 'ديسمبر' }
const hasData = (arr) => arr.some(val => val > 0)

// --- Chart Series Refs ---
const statusPieSeries = ref([])
const pieSeries = ref([])
const prioritySeries = ref([])
const deptVolumeSeries = ref([{ name: 'التكليفات', data: [] }])
const barSeries = ref([{ name: 'نسبة الإنجاز %', data: [] }])
const lineSeries = ref([{ name: 'حجم البلاغات', data: [] }])
const govBarSeries = ref([{ name: 'عدد البلاغات', data: [] }])

// --- Chart Options Refs (using ref for guaranteed reactivity) ---
const statusPieOptions = ref({
  chart: { fontFamily: 'Cairo', animations: { enabled: true, speed: 800 } },
  labels: ['قيد الانتظار', 'جاري المعالجة', 'تم الحل', 'مرفوضة'],
  colors: ['#f59e0b', '#3b82f6', '#10b981', '#ef4444'],
  legend: { position: 'bottom', fontFamily: 'Cairo', fontWeight: 800 },
  plotOptions: { pie: { donut: { size: '70%', labels: { show: true, name: { fontSize: '12px' }, value: { fontSize: '24px', fontWeight: 900 } } } } },
  stroke: { width: 0 },
  dataLabels: { enabled: false }
})

const pieOptions = ref({
  chart: { fontFamily: 'Cairo', animations: { enabled: true, speed: 800 } },
  labels: [],
  colors: ['#b30000', '#d97706', '#2563eb', '#059669', '#64748b'],
  legend: { position: 'bottom', fontFamily: 'Cairo', fontWeight: 800 },
  plotOptions: { pie: { donut: { size: '70%' } } },
  stroke: { width: 0 },
  dataLabels: { enabled: false }
})

const priorityOptions = ref({
  chart: { fontFamily: 'Cairo', animations: { enabled: true, speed: 800 } },
  labels: ['عاجلة جداً (حرجة)', 'مرتفعة الأهمية', 'عادية'],
  colors: ['#dc2626', '#f97316', '#94a3b8'],
  legend: { position: 'bottom', fontFamily: 'Cairo', fontWeight: 800 },
  plotOptions: { pie: { donut: { size: '70%' } } },
  stroke: { width: 0 },
  dataLabels: { enabled: false }
})

const deptVolumeOptions = ref({
  chart: { toolbar: { show: false }, fontFamily: 'Cairo' },
  colors: ['#0f172a'],
  plotOptions: { bar: { columnWidth: '40%', borderRadius: 6, dataLabels: { position: 'top' } } },
  dataLabels: { enabled: true, offsetBox: -20, style: { fontFamily: 'Cairo', fontWeight: 800, colors: ['#0f172a'] }, offsetY: -20 },
  xaxis: { categories: [], labels: { rotate: -45, trim: true, style: { fontFamily: 'Cairo', fontWeight: 700, fontSize: '11px' } }, axisBorder: { show: false } },
  yaxis: { labels: { style: { fontFamily: 'Cairo', fontWeight: 700 } } },
  grid: { borderColor: '#f1f5f9', strokeDashArray: 4 }
})

const barOptions = ref({
  chart: { toolbar: { show: false }, fontFamily: 'Cairo' },
  plotOptions: { bar: { horizontal: true, borderRadius: 6, dataLabels: { position: 'top' }, barHeight: '50%' } },
  dataLabels: { enabled: true, formatter: (v) => `${v}%`, style: { fontFamily: 'Cairo', fontWeight: 800, colors: ['#047857'] }, offsetX: 25 },
  xaxis: { categories: [], max: 100, labels: { style: { fontFamily: 'Cairo', fontWeight: 700 }, formatter: (v) => `${v}%` }, axisBorder: { show: false } },
  yaxis: { labels: { style: { fontFamily: 'Cairo', fontWeight: 700, fontSize: '11px' } } },
  colors: ['#10b981'],
  grid: { borderColor: '#f1f5f9', strokeDashArray: 4 }
})

const lineOptions = ref({
  chart: { toolbar: { show: false }, fontFamily: 'Cairo', animations: { enabled: true, easing: 'easeinout', speed: 800 } },
  stroke: { curve: 'smooth', width: 4 },
  fill: { type: 'gradient', gradient: { shadeIntensity: 1, opacityFrom: 0.4, opacityTo: 0.05, stops: [0, 100] } },
  xaxis: { categories: [], labels: { style: { fontFamily: 'Cairo', fontWeight: 800 } }, tooltip: { enabled: false }, axisBorder: { show: false } },
  yaxis: { labels: { style: { fontFamily: 'Cairo', fontWeight: 700 } } },
  colors: ['#b30000'],
  grid: { borderColor: '#f1f5f9', strokeDashArray: 4 },
  dataLabels: { enabled: false }
})

const govBarOptions = ref({
  chart: { toolbar: { show: false }, fontFamily: 'Cairo' },
  plotOptions: { bar: { horizontal: true, borderRadius: 5, barHeight: '50%', dataLabels: { position: 'top' } } },
  colors: ['#b30000'],
  dataLabels: { enabled: true, offsetX: 20, style: { fontFamily: 'Cairo', fontWeight: 800, colors: ['#b30000'] } },
  xaxis: { categories: [], labels: { style: { fontFamily: 'Cairo', fontWeight: 700 } }, axisBorder: { show: false } },
  yaxis: { labels: { style: { fontFamily: 'Cairo', fontWeight: 800, fontSize: '11px' } } },
  grid: { borderColor: '#f1f5f9', strokeDashArray: 4 }
})

// --- API Logic ---
const fetchStats = async () => {
  loading.value = true
  try {
    const res = await api.get('/dashboard/stats', { params: { department_id: selectedDept.value || null } })
    const d = res.data
    
    // Counters
    stats.value.total = d.total || 0
    stats.value.pending = d.pending || 0
    stats.value.processing = d.processing || 0
    stats.value.solved = d.solved || 0
    stats.value.rejected = d.rejected || 0
    stats.value.high = d.high || 0
    
    // Urgent logic (Backend fix: array vs count)
    const urgentArr = Array.isArray(d.urgent) ? d.urgent : (d.most_urgent_open || [])
    urgentComplaints.value = urgentArr
    stats.value.urgent = urgentArr.length

    const normalCount = Math.max(0, stats.value.total - (stats.value.urgent + stats.value.high))

    // Donuts
    statusPieSeries.value = [stats.value.pending, stats.value.processing, stats.value.solved, stats.value.rejected]
    prioritySeries.value = [stats.value.urgent, stats.value.high, normalCount]

    const cats = d.cat_stats || {}
    pieOptions.value = { ...pieOptions.value, labels: Object.keys(cats).map(k => catLabels[k] || k) }
    pieSeries.value = Object.values(cats)

    // Area Chart
    const monthly = d.monthly || {}
    lineOptions.value = { ...lineOptions.value, xaxis: { ...lineOptions.value.xaxis, categories: Object.keys(monthly).map(k => monthNames[k.split('-')[1]] || k) } }
    lineSeries.value = [{ name: 'البلاغات', data: Object.values(monthly) }]

    // Bars (Completion & Volume)
    const completion = d.dept_completion || {}
    const sortedCompletion = Object.entries(completion).sort((a, b) => b[1] - a[1])
    barOptions.value = { ...barOptions.value, xaxis: { ...barOptions.value.xaxis, categories: sortedCompletion.map(item => item[0].replace('وزارة ','')) } }
    barSeries.value = [{ name: 'نسبة الإنجاز %', data: sortedCompletion.map(item => item[1]) }]

    const deptVolume = d.dept_stats || {}
    const sortedVolume = Object.entries(deptVolume).sort((a, b) => b[1] - a[1])
    deptVolumeOptions.value = { ...deptVolumeOptions.value, xaxis: { ...deptVolumeOptions.value.xaxis, categories: sortedVolume.map(item => item[0].replace('وزارة ','')) } }
    deptVolumeSeries.value = [{ name: 'إجمالي البلاغات', data: sortedVolume.map(item => item[1]) }]

    // Horizontal Bar (Govs)
    const govs = d.gov_stats || {}
    const sortedGovs = Object.entries(govs).sort((a, b) => b[1] - a[1]).slice(0, 10)
    govBarOptions.value = { ...govBarOptions.value, xaxis: { ...govBarOptions.value.xaxis, categories: sortedGovs.map(item => item[0]) } }
    govBarSeries.value = [{ name: 'عدد البلاغات', data: sortedGovs.map(item => item[1]) }]

    lastUpdate.value = new Date().toLocaleTimeString('ar-EG', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
  } catch (error) {
    ElMessage.error('تعذّر الاتصال بالسيرفر لتحديث المؤشرات')
    console.error(error)
  } finally { 
    loading.value = false 
  }
}

// --- CSV Export ---
const exportToCSV = () => {
  let csvContent = "data:text/csv;charset=utf-8,\uFEFF"
  
  csvContent += "=== تقرير احصائيات نظام الشكاوى המوحد ===\r\n"
  csvContent += "المؤشر الرقمي,القيمة المسجلة\r\n"
  csvContent += `إجمالي البلاغات,${stats.value.total}\r\n`
  csvContent += `قيد الانتظار,${stats.value.pending}\r\n`
  csvContent += `قيد المعالجة,${stats.value.processing}\r\n`
  csvContent += `تم الحل,${stats.value.solved}\r\n`
  csvContent += `مرفوضة,${stats.value.rejected}\r\n`
  csvContent += `حالات حرجة,${stats.value.urgent}\r\n\r\n`

  csvContent += "=== التوزيع الجغرافي للمحافظات ===\r\n"
  csvContent += "اسم المحافظة,العدد\r\n"
  govBarOptions.value.xaxis.categories.forEach((gov, idx) => {
    csvContent += `${gov},${govBarSeries.value[0].data[idx]}\r\n`
  })
  csvContent += "\r\n"

  csvContent += "=== تحليل أداء الجهات الحكومية ===\r\n"
  csvContent += "الجهة,حجم الشكاوى,نسبة الإنجاز %\r\n"
  barOptions.value.xaxis.categories.forEach((dept, idx) => {
    const vol = deptVolumeSeries.value[0].data[idx] || 0
    const comp = barSeries.value[0].data[idx] || 0
    csvContent += `وزارة ${dept},${vol},${comp}%\r\n`
  })

  const encodedUri = encodeURI(csvContent)
  const link = document.createElement("a")
  link.setAttribute("href", encodedUri)
  link.setAttribute("download", `شakwaa_report_${new Date().toISOString().slice(0,10)}.csv`)
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  ElMessage.success('تم تصدير التقرير بنجاح')
}

const handleLogout = () => { localStorage.clear(); router.push('/login') }

// ═══════════════════════════════════════
// Real-time WebSockets & Audio
// ═══════════════════════════════════════
// صوت تنبيه احترافي (مستضاف على سيرفرات جوجل مجاناً)
const alertSound = new Audio('https://actions.google.com/sounds/v1/alarms/beep_short.ogg')

const initWebSocket = () => {
  // تغيير البورت أو الدومين حسب سيرفر الباك إند بتاعك
  const ws = new WebSocket('ws://localhost:8000/ws/admin')

  ws.onopen = () => {
    console.log('✅ متصل بسيرفر التنبيهات اللحظية')
  }

  ws.onmessage = (event) => {
    const data = JSON.parse(event.data)
    
    if (data.type === 'NEW_COMPLAINT') {
      // 1. تشغيل صوت التنبيه
      alertSound.play().catch(e => console.log('Autoplay prevented by browser'))

      // 2. إظهار الإشعار على الشاشة
      const isUrgent = data.priority === 'urgent' || data.priority === 'high'
      ElNotification({
        title: isUrgent ? '🚨 بلاغ طوارئ جديد!' : '📝 بلاغ جديد',
        message: `تم استلام بلاغ من محافظة ${data.gov} لـ ${data.department}\nالعنوان: ${data.title}`,
        type: isUrgent ? 'error' : 'warning',
        duration: isUrgent ? 0 : 5000, // البلاغ العاجل مش هيقفل لوحده لازم الموظف يقفله
        position: 'top-left'
      })

      // 3. تحديث الداشبورد والرسومات البيانية تلقائياً
      fetchStats()
    }
  }

  ws.onclose = () => {
    console.log('❌ انقطع الاتصال بسيرفر التنبيهات، جاري إعادة المحاولة...')
    setTimeout(initWebSocket, 5000) // إعادة الاتصال التلقائي لو السيرفر فصل
  }
}

// --- Initialization ---
onMounted(() => {
  api.get('/departments').then(r => { departments.value = r.data }).catch(()=>{})
  fetchStats()
  
  // تشغيل التنبيهات اللحظية
  initWebSocket()
})
</script>

<style scoped>
/* Layout Shell */
.app-layout { 
  display: flex; 
  height: 100vh; 
  width: 100vw; 
  overflow: hidden; 
  background-color: #f8fafc;
}
.sidebar { 
  width: 280px; 
  flex-shrink: 0; 
}

/* Custom Scrollbars */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: #94a3b8; }
.sidebar-menu::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.2); }

/* Navigation */
.menu-item { 
  display: flex; 
  align-items: center; 
  gap: 14px; 
  padding: 14px 20px; 
  color: rgba(255,255,255,0.6); 
  text-decoration: none; 
  border-radius: 16px; 
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1); 
  font-size: 0.95rem; 
  font-weight: 700; 
  position: relative;
  overflow: hidden;
}
.menu-item:hover { 
  background: rgba(255,255,255,0.1); 
  color: white; 
  transform: translateX(-4px);
}
.active-link { 
  background: white !important; 
  color: #b30000 !important; 
  font-weight: 900; 
  box-shadow: 0 10px 25px -5px rgba(0,0,0,0.3); 
}

/* UI Elements */
.custom-select-header :deep(.el-input__wrapper) { 
  border-radius: 12px; 
  box-shadow: none !important; 
  border: 1px solid #e2e8f0; 
  background-color: #f8fafc;
}
.custom-select-header :deep(.el-input__wrapper.is-focus) {
  border-color: #b30000;
  background-color: #fff;
}

/* Table Enhancements */
.custom-table {
  border-radius: 0 0 1.5rem 1.5rem;
}
:deep(.el-table__row) { transition: background-color 0.2s ease; }
:deep(.el-table__row:hover > td) { background-color: #fef2f2 !important; }
:deep(.el-table__empty-block) { min-height: 250px; background-color: #fafafa; }
</style>