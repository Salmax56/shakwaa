<template>
  <div class="app-layout font-[Cairo]" dir="rtl">
    <aside class="sidebar bg-[#b30000]">
      <div class="sidebar-header border-b border-white/10 p-8 flex items-center gap-4">
        <div class="logo-box bg-white/15 p-3 rounded-2xl">
          <el-icon size="26" color="#fff"><Management /></el-icon>
        </div>
        <span class="text-white font-black text-xl">نظام الشكاوى</span>
      </div>

      <nav class="sidebar-menu p-6 space-y-3 mt-6">
        <router-link to="/dashboard"     class="menu-item" active-class="active-link"><el-icon><Grid /></el-icon><span>لوحة التحكم</span></router-link>
        <router-link to="/my-complaints" class="menu-item" active-class="active-link"><el-icon><Document /></el-icon><span>سجل الشكاوى</span></router-link>
        <router-link to="/users"         class="menu-item" active-class="active-link"><el-icon><UserFilled /></el-icon><span>إدارة المستخدمين</span></router-link>
      </nav>

      <div class="sidebar-footer p-6 mt-auto border-t border-white/10">
        <button @click="handleLogout" class="logout-btn w-full bg-black/20 hover:bg-black/40 text-white rounded-2xl p-4 flex items-center justify-center gap-3 transition-all">
          <el-icon><SwitchButton /></el-icon>
          <span class="font-bold text-sm">تسجيل الخروج</span>
        </button>
      </div>
    </aside>

    <main class="main-content bg-[#f8fafc]">
      <header class="bg-white p-6 shadow-sm border-b border-slate-100 flex justify-between items-center px-12 sticky top-0 z-50">
        <div>
          <h2 class="text-xl font-black text-slate-800">إدارة المستخدمين</h2>
          <p class="text-slate-400 text-xs font-bold uppercase tracking-widest mt-1">إدارة حسابات الموظفين وصلاحيات النظام</p>
        </div>
        <el-tag type="info" effect="plain" class="rounded-lg font-bold px-4">
          إجمالي: {{ users.length }} مستخدم
        </el-tag>
      </header>

      <div class="p-12 space-y-8">

        <!-- ===== إضافة مستخدم ===== -->
        <div class="bg-white rounded-[2.5rem] p-10 shadow-sm border border-slate-50">
          <div class="flex items-center gap-4 mb-8">
            <div class="p-3 bg-red-50 rounded-2xl">
              <el-icon color="#b30000" size="24"><Plus /></el-icon>
            </div>
            <div>
              <h3 class="font-black text-slate-800 text-lg">إضافة مستخدم جديد</h3>
              <p class="text-slate-400 text-xs font-bold">كلمة المرور الافتراضية: Welcome@123</p>
            </div>
          </div>

          <el-form :model="newUser" label-position="top" class="grid grid-cols-1 md:grid-cols-3 gap-6">
            <el-form-item label="الاسم الكامل">
              <el-input v-model="newUser.full_name" placeholder="أدخل اسم الموظف" class="custom-input" />
            </el-form-item>
            <el-form-item label="البريد الإلكتروني">
              <el-input v-model="newUser.email" placeholder="example@domain.com" class="custom-input" />
            </el-form-item>
            <el-form-item label="الدور في النظام">
              <el-select v-model="newUser.role" class="w-full custom-input">
                <el-option label="موظف دعم"    value="agent" />
                <el-option label="مسؤول نظام" value="admin" />
                <el-option label="مستخدم عادي" value="user" />
              </el-select>
            </el-form-item>
            <div class="md:col-span-3 flex justify-end">
              <el-button
                type="primary" color="#b30000"
                class="rounded-2xl px-12 h-12 font-bold shadow-lg shadow-red-900/20"
                :loading="addLoading"
                @click="handleAddUser"
              >
                حفظ المستخدم الجديد
              </el-button>
            </div>
          </el-form>
        </div>

        <!-- ===== قائمة المستخدمين ===== -->
        <div class="bg-white rounded-[2.5rem] p-10 shadow-sm border border-slate-50">
          <div class="flex justify-between items-center mb-10">
            <div>
              <h3 class="font-black text-slate-800 text-lg">قائمة المستخدمين</h3>
              <p class="text-slate-400 text-xs font-bold">استعراض وتعديل حالات الحسابات</p>
            </div>
            <el-button :loading="listLoading" @click="fetchUsers" size="small" class="rounded-xl font-bold">
              تحديث
            </el-button>
          </div>

          <el-table
            :data="users"
            v-loading="listLoading"
            style="width: 100%"
            class="complaints-table rounded-2xl overflow-hidden"
            header-cell-class-name="bg-slate-50 text-slate-900 font-black py-4"
          >
            <!-- المستخدم -->
            <el-table-column label="المستخدم" min-width="250">
              <template #default="scope">
                <div class="flex items-center gap-3">
                  <el-avatar :size="35" class="bg-slate-200 text-slate-600 font-bold text-sm">
                    {{ scope.row.full_name?.charAt(0) }}
                  </el-avatar>
                  <div class="flex flex-col">
                    <span class="font-bold text-slate-800">{{ scope.row.full_name }}</span>
                    <span class="text-[10px] text-slate-400 font-bold">{{ scope.row.email }}</span>
                  </div>
                </div>
              </template>
            </el-table-column>

            <!-- الدور -->
            <el-table-column label="الدور" width="160">
              <template #default="scope">
                <el-tag :type="getRoleType(scope.row.role)" effect="light" class="rounded-lg font-bold">
                  {{ roleLabel(scope.row.role) }}
                </el-tag>
              </template>
            </el-table-column>

            <!-- الحالة -->
            <el-table-column label="الحالة" width="130" align="center">
              <template #default="scope">
                <div class="flex items-center justify-center gap-2">
                  <div class="w-2 h-2 rounded-full" :class="scope.row.active ? 'bg-green-500' : 'bg-red-400'"></div>
                  <span class="text-xs font-bold" :class="scope.row.active ? 'text-green-600' : 'text-red-500'">
                    {{ scope.row.active ? 'مفعّل' : 'موقوف' }}
                  </span>
                </div>
              </template>
            </el-table-column>

            <!-- الإجراءات -->
            <el-table-column label="الإجراءات" width="200" align="center">
              <template #default="scope">
                <el-button
                  link
                  :type="scope.row.active ? 'warning' : 'success'"
                  @click="toggleStatus(scope.row)"
                  class="font-bold"
                >
                  {{ scope.row.active ? 'إيقاف' : 'تفعيل' }}
                </el-button>
                <el-button link type="danger" @click="removeUser(scope.row)" class="font-bold">
                  حذف
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>

      </div>
    </main>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Grid, Document, Management, SwitchButton, UserFilled, PieChart, Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '@/services/api'   // ✅ ربط حقيقي بالـ API

const router = useRouter()

const users       = ref([])
const listLoading = ref(false)
const addLoading  = ref(false)

const newUser = reactive({ full_name: '', email: '', role: 'agent' })

// ===== جلب المستخدمين من الـ API =====
const fetchUsers = async () => {
  listLoading.value = true
  try {
    const res = await api.get('/users')
    users.value = res.data
  } catch {
    ElMessage.error('تعذّر جلب قائمة المستخدمين')
  } finally {
    listLoading.value = false
  }
}

// ===== إضافة مستخدم =====
const handleAddUser = async () => {
  if (!newUser.full_name.trim() || !newUser.email.trim()) {
    ElMessage.warning('يرجى إدخال الاسم والبريد الإلكتروني')
    return
  }

  addLoading.value = true
  try {
    await api.post('/users', {
      full_name: newUser.full_name.trim(),
      email:     newUser.email.trim(),
      role:      newUser.role,
    })
    ElMessage.success('تم إضافة المستخدم بنجاح — كلمة المرور الافتراضية: Welcome@123')
    newUser.full_name = ''
    newUser.email     = ''
    newUser.role      = 'agent'
    fetchUsers()
  } catch (err) {
    ElMessage.error(err.response?.data?.detail || 'فشل إضافة المستخدم')
  } finally {
    addLoading.value = false
  }
}

// ===== تفعيل / إيقاف =====
const toggleStatus = async (user) => {
  try {
    const res = await api.patch(`/users/${user.id}/toggle`)
    user.active = res.data.active
    ElMessage.success(`تم ${res.data.active ? 'تفعيل' : 'إيقاف'} الحساب`)
  } catch {
    ElMessage.error('فشل تحديث حالة الحساب')
  }
}

// ===== حذف مستخدم =====
const removeUser = (user) => {
  ElMessageBox.confirm(
    `سيتم حذف حساب "${user.full_name}" نهائياً، هل أنت متأكد؟`,
    'تأكيد الحذف',
    { confirmButtonText: 'حذف', cancelButtonText: 'إلغاء', type: 'error' }
  ).then(async () => {
    try {
      await api.delete(`/users/${user.id}`)
      users.value = users.value.filter(u => u.id !== user.id)
      ElMessage.success('تم حذف المستخدم بنجاح')
    } catch {
      ElMessage.error('فشل حذف المستخدم')
    }
  })
}

// ===== تسجيل الخروج — المفتاح الموحّد =====
const handleLogout = () => {
  localStorage.clear()   // ✅ إصلاح: كان removeItem('userRole') فقط
  router.push('/login')
}

// helpers
const getRoleType = (r) => ({ admin: 'danger', agent: 'primary', user: 'info' }[r] || 'info')
const roleLabel   = (r) => ({ admin: 'مسؤول نظام', agent: 'موظف دعم', user: 'مستخدم عادي' }[r] || r)

onMounted(fetchUsers)
</script>

<style scoped>
.app-layout   { display: flex; height: 100vh; overflow: hidden; }
.sidebar      { width: 280px; display: flex; flex-direction: column; flex-shrink: 0; }
.sidebar-menu { flex: 1; }
.main-content { flex: 1; overflow-y: auto; }

.menu-item {
  display: flex; align-items: center; gap: 15px; padding: 16px 24px;
  color: rgba(255,255,255,0.7); text-decoration: none; border-radius: 20px;
  margin-bottom: 8px; transition: 0.3s; font-size: 0.9rem; font-weight: 600;
}
.menu-item:hover { background: rgba(255,255,255,0.1); color: white; }
.active-link  { background: white !important; color: #b30000 !important; box-shadow: 0 10px 30px rgba(0,0,0,0.1); }

.custom-input :deep(.el-input__wrapper),
.custom-input :deep(.el-select__wrapper) {
  border-radius: 12px; background-color: #f8fafc;
  box-shadow: none !important; border: 1px solid #e2e8f0; padding: 8px 15px;
}

.complaints-table :deep(.el-table__row:hover > td) { background-color: #f1f5f9 !important; }

:deep(.el-form-item__label) {
  font-weight: 800; color: #64748b; font-size: 11px;
  text-transform: uppercase; letter-spacing: 0.05em; padding-bottom: 8px !important;
}
</style>