<template>
  <div class="admin-chat" dir="rtl">

    <!-- FAB -->
    <button class="admin-fab" @click="toggleChat" :class="{ 'fab-open': isOpen }">
      <svg v-if="!isOpen" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2">
        <rect x="3" y="11" width="18" height="10" rx="2"></rect><circle cx="12" cy="5" r="2"></circle><path d="M12 7v4"></path>
      </svg>
      <svg v-else width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.5">
        <line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line>
      </svg>
      <span v-if="!isOpen && urgentCount > 0" class="urgent-dot">{{ urgentCount }}</span>
    </button>

    <!-- Panel -->
    <transition name="slide-up">
      <div v-if="isOpen" class="admin-panel">

        <!-- Header -->
        <div class="panel-header">
          <div class="flex items-center gap-3">
            <div class="ai-icon" :class="{ pulsing: isLoading }">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2">
                <rect x="3" y="11" width="18" height="10" rx="2"></rect><circle cx="12" cy="5" r="2"></circle><path d="M12 7v4"></path>
              </svg>
            </div>
            <div>
              <p class="header-name">المساعد الإداري الذكي</p>
              <p class="header-status">{{ isLoading ? 'يحلل البيانات...' : 'متصل • بيانات حقيقية' }}</p>
            </div>
          </div>
          <button @click="clearConv" class="clear-btn" title="مسح المحادثة">
            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <polyline points="3 6 5 6 21 6"></polyline><path d="M19 6l-1 14H6L5 6"></path>
            </svg>
          </button>
        </div>

        <!-- Stats Bar -->
        <div v-if="stats" class="stats-bar">
          <div class="scard total">  <span class="snum">{{ stats.total }}</span>  <span class="slbl">إجمالي</span></div>
          <div class="scard pending"><span class="snum">{{ stats.pending }}</span><span class="slbl">انتظار</span></div>
          <div class="scard today">  <span class="snum">{{ stats.today }}</span>  <span class="slbl">اليوم</span></div>
          <div class="scard urgent"> <span class="snum">{{ stats.urgent }}</span> <span class="slbl">عاجلة</span></div>
        </div>

        <!-- Messages -->
        <div class="messages-area" ref="messagesRef">
          <div v-for="(msg, i) in messages" :key="i" :class="['msg-row', msg.role === 'user' ? 'msg-user' : 'msg-bot']">
            <div v-if="msg.role === 'bot'" class="bot-icon">
              <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2">
                <rect x="3" y="11" width="18" height="10" rx="2"></rect><circle cx="12" cy="5" r="2"></circle><path d="M12 7v4"></path>
              </svg>
            </div>
            <div :class="['bubble', msg.role === 'user' ? 'b-user' : 'b-bot']">
              <pre class="msg-txt">{{ msg.text }}</pre>
              <span class="msg-time">{{ msg.time }}</span>
            </div>
          </div>
          <div v-if="isLoading" class="msg-row msg-bot">
            <div class="bot-icon"><svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2"><rect x="3" y="11" width="18" height="10" rx="2"></rect><circle cx="12" cy="5" r="2"></circle><path d="M12 7v4"></path></svg></div>
            <div class="bubble b-bot typing"><span class="dot"></span><span class="dot"></span><span class="dot"></span></div>
          </div>
        </div>

        <!-- Chips -->
        <div v-if="showChips" class="chips-area">
          <p class="chips-label">اقتراحات سريعة</p>
          <div class="chips-grid">
            <button class="qchip" @click="askChip('كام شكوى اتقدمت النهاردة؟')">📅 شكاوى اليوم</button>
            <button class="qchip" @click="askChip('أيه أخطر شكوى مفتوحة دلوقتي؟')">🚨 أخطر شكوى</button>
            <button class="qchip" @click="askChip('إيه آخر شكوى وصلت ومن فين؟')">🆕 آخر شكوى</button>
            <button class="qchip" @click="askChip('أيه أكتر محافظة فيها شكاوى؟')">🗺️ أعلى محافظة</button>
            <button class="qchip" @click="askChip('أيه أكتر قطاع بيشتكي منه الناس؟')">🏛️ أكثر قطاع</button>
            <button class="qchip" @click="askChip('ايه نسبة الإنجاز لكل وزارة؟')">📊 نسب الإنجاز</button>
          </div>
        </div>

        <!-- Input -->
        <div class="input-area">
          <input
            v-model="inputText"
            @keyup.enter="sendMsg"
            placeholder="اسأل عن أي إحصائية..."
            class="msg-input"
            :disabled="isLoading"
            ref="inputRef"
          />
          <button @click="sendMsg" class="send-btn" :disabled="isLoading || !inputText.trim()">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <line x1="22" y1="2" x2="11" y2="13"></line><polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
            </svg>
          </button>
        </div>

      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'

const props = defineProps({
  sessionId: { type: String, default: () => `admin-${Date.now()}` }
})

const isOpen      = ref(false)
const isLoading   = ref(false)
const showChips   = ref(true)
const inputText   = ref('')
const messagesRef = ref(null)
const inputRef    = ref(null)
const stats       = ref(null)
const urgentCount = ref(0)

const now = () => new Date().toLocaleTimeString('ar-EG', { hour:'2-digit', minute:'2-digit' })

const messages = ref([
  {
    role: 'bot',
    text: 'مرحباً سيادة المسؤول 👋\nأنا مرتبط مباشرةً بقاعدة البيانات.\n\nيمكنني الإجابة عن:\n• عدد الشكاوى اليوم والأسبوع\n• آخر شكوى وصلت ومن أين\n• أخطر الشكاوى المفتوحة\n• إحصائيات المحافظات والوزارات\n\nاختر من الاقتراحات أو اكتب سؤالك:',
    time: now()
  }
])

// ─── Fallback محلي ───
const localFallback = (query, s) => {
  if (!s) return 'جاري تحميل البيانات، حاول مجدداً بعد لحظة.'
  const q = query.toLowerCase()
  if (q.includes('اليوم') || q.includes('النهارده'))
    return `شكاوى اليوم: ${s.today} شكوى.`
  if (q.includes('أسبوع') || q.includes('الاسبوع'))
    return `شكاوى الأسبوع: ${s.week} شكوى.`
  if (q.includes('عاجل') || q.includes('خطر'))
    return `الشكاوى العاجلة المفتوحة: ${s.urgent}`
  if (q.includes('إجمالي') || q.includes('كام') || q.includes('كم') || q.includes('عدد'))
    return `الإجمالي: ${s.total} | انتظار: ${s.pending} | محلولة: ${s.solved} | عاجلة: ${s.urgent}`
  return `ملخص سريع:\nالإجمالي: ${s.total} | اليوم: ${s.today} | عاجلة: ${s.urgent} | محلولة: ${s.solved}`
}

// ─── استدعاء الباك إند ───
const callBackend = async (query) => {
  try {
    const token = localStorage.getItem('token')
    const headers = { 'Content-Type': 'application/json' }
    if (token) headers['Authorization'] = `Bearer ${token}`

    const res = await fetch(
      `http://localhost:8000/admin/ai-consultant?session_id=${props.sessionId}`,
      {
        method:  'POST',
        headers,
        body:    JSON.stringify({ query })
      }
    )

    if (!res.ok) throw new Error(`HTTP ${res.status}`)
    const data = await res.json()

    if (data.stats) {
      stats.value       = data.stats
      urgentCount.value = data.stats.urgent || 0
    }

    return data.answer

  } catch (err) {
    console.warn('[AdminChat] Backend error:', err.message)
    return localFallback(query, stats.value)
  }
}

// ─── إرسال رسالة ───
const sendMsg = async () => {
  const text = inputText.value.trim()
  if (!text || isLoading.value) return

  showChips.value = false
  messages.value.push({ role: 'user', text, time: now() })
  inputText.value = ''
  isLoading.value  = true
  scrollDown()

  const answer = await callBackend(text)

  isLoading.value = false
  messages.value.push({ role: 'bot', text: answer, time: now() })
  scrollDown()
}

const askChip = (q) => { inputText.value = q; sendMsg() }

const toggleChat = () => {
  isOpen.value = !isOpen.value
  if (isOpen.value) { nextTick(() => inputRef.value?.focus()); scrollDown() }
}

const clearConv = async () => {
  try {
    const token = localStorage.getItem('token')
    await fetch(`http://localhost:8000/admin/ai-session?session_id=${props.sessionId}`, {
      method: 'DELETE',
      headers: token ? { Authorization: `Bearer ${token}` } : {}
    })
  } catch {}
  messages.value = [{ role: 'bot', text: 'تمت مسح المحادثة. كيف يمكنني مساعدتك؟', time: now() }]
  showChips.value = true
}

const scrollDown = async () => {
  await nextTick()
  if (messagesRef.value) messagesRef.value.scrollTop = messagesRef.value.scrollHeight
}

// تحميل الإحصائيات عند الفتح أول مرة
onMounted(async () => {
  try {
    const token = localStorage.getItem('token')
    const headers = { 'Content-Type': 'application/json' }
    if (token) headers['Authorization'] = `Bearer ${token}`

    const res = await fetch(
      `http://localhost:8000/admin/ai-consultant?session_id=${props.sessionId}`,
      { method: 'POST', headers, body: JSON.stringify({ query: 'ملخص سريع للإحصائيات' }) }
    )
    if (res.ok) {
      const data = await res.json()
      if (data.stats) { stats.value = data.stats; urgentCount.value = data.stats.urgent || 0 }
    }
  } catch {}
})
</script>

<style scoped>
.admin-chat { position:fixed; bottom:28px; right:28px; z-index:10000; font-family:'Cairo',sans-serif; direction:rtl; }

.admin-fab {
  width:64px; height:64px; border-radius:50%;
  background:linear-gradient(135deg,#b30000,#7f1d1d);
  border:none; cursor:pointer;
  display:flex; align-items:center; justify-content:center;
  box-shadow:0 8px 28px rgba(179,0,0,0.45);
  transition:all 0.3s cubic-bezier(0.175,0.885,0.32,1.275);
  position:relative;
}
.admin-fab:hover { transform:scale(1.1); }
.fab-open { background:linear-gradient(135deg,#0f172a,#1e293b) !important; }
.urgent-dot { position:absolute; top:-3px; right:-3px; background:#ef4444; color:white; font-size:10px; font-weight:900; width:20px; height:20px; border-radius:50%; display:flex; align-items:center; justify-content:center; border:2px solid white; }

.admin-panel {
  position:absolute; bottom:78px; right:0;
  width:400px; max-height:600px;
  background:#0f172a; border-radius:26px;
  border-bottom:8px solid #b30000;
  box-shadow:0 25px 70px rgba(0,0,0,0.5);
  display:flex; flex-direction:column; overflow:hidden;
}

.panel-header { padding:18px 20px; border-bottom:1px solid rgba(255,255,255,0.08); display:flex; justify-content:space-between; align-items:center; flex-shrink:0; }
.ai-icon { width:40px; height:40px; background:#b30000; border-radius:12px; display:flex; align-items:center; justify-content:center; flex-shrink:0; transition:box-shadow 0.3s; }
.ai-icon.pulsing { box-shadow:0 0 0 4px rgba(179,0,0,0.3); }
.header-name   { color:white; font-weight:900; font-size:13px; }
.header-status { color:rgba(255,255,255,0.45); font-size:10px; margin-top:2px; }
.clear-btn     { background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.1); color:rgba(255,255,255,0.4); border-radius:10px; width:30px; height:30px; cursor:pointer; display:flex; align-items:center; justify-content:center; transition:all 0.2s; }
.clear-btn:hover { background:rgba(255,255,255,0.12); color:white; }

.stats-bar { display:flex; gap:6px; padding:10px 14px; border-bottom:1px solid rgba(255,255,255,0.05); flex-shrink:0; }
.scard  { flex:1; border-radius:12px; padding:8px 4px; text-align:center; }
.total   { background:rgba(99,102,241,0.15); border:1px solid rgba(99,102,241,0.25); }
.pending { background:rgba(245,158,11,0.15); border:1px solid rgba(245,158,11,0.25); }
.today   { background:rgba(34,197,94,0.15);  border:1px solid rgba(34,197,94,0.25); }
.urgent  { background:rgba(239,68,68,0.15);  border:1px solid rgba(239,68,68,0.25); }
.snum { display:block; font-weight:900; font-size:16px; color:white; }
.slbl { display:block; font-size:9px; color:rgba(255,255,255,0.4); margin-top:2px; font-weight:700; }

.messages-area { flex:1; overflow-y:auto; padding:14px; display:flex; flex-direction:column; gap:10px; min-height:0; }
.messages-area::-webkit-scrollbar { width:3px; }
.messages-area::-webkit-scrollbar-thumb { background:rgba(255,255,255,0.08); border-radius:4px; }

.msg-row  { display:flex; align-items:flex-end; gap:7px; }
.msg-user { flex-direction:row-reverse; }
.bot-icon { width:26px; height:26px; background:#b30000; border-radius:50%; display:flex; align-items:center; justify-content:center; flex-shrink:0; }

.bubble { max-width:86%; border-radius:16px; padding:10px 13px; position:relative; }
.b-bot  { background:rgba(255,255,255,0.07); border:1px solid rgba(255,255,255,0.1); border-bottom-right-radius:4px; }
.b-user { background:#b30000; border-bottom-left-radius:4px; }
.msg-txt  { color:white; font-size:12px; line-height:1.75; font-family:'Cairo',sans-serif; white-space:pre-wrap; margin:0; }
.msg-time { display:block; color:rgba(255,255,255,0.25); font-size:9px; text-align:left; margin-top:4px; }

.typing { padding:13px 16px !important; display:flex; gap:5px; align-items:center; }
.dot { width:6px; height:6px; background:#b30000; border-radius:50%; animation:bounce 1.2s infinite; }
.dot:nth-child(2) { animation-delay:0.2s; }
.dot:nth-child(3) { animation-delay:0.4s; }
@keyframes bounce { 0%,60%,100% { transform:translateY(0); } 30% { transform:translateY(-8px); } }

.chips-area  { padding:10px 14px; border-top:1px solid rgba(255,255,255,0.05); flex-shrink:0; }
.chips-label { color:rgba(255,255,255,0.25); font-size:9px; font-weight:900; letter-spacing:2px; text-transform:uppercase; margin-bottom:7px; }
.chips-grid  { display:flex; flex-wrap:wrap; gap:6px; }
.qchip { background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.1); color:rgba(255,255,255,0.7); border-radius:20px; padding:5px 11px; font-size:11px; font-weight:700; cursor:pointer; font-family:'Cairo',sans-serif; transition:all 0.2s; }
.qchip:hover { background:#b30000; border-color:#b30000; color:white; }

.input-area { display:flex; gap:8px; padding:12px 14px; border-top:1px solid rgba(255,255,255,0.06); flex-shrink:0; }
.msg-input { flex:1; background:rgba(255,255,255,0.07); border:1px solid rgba(255,255,255,0.12); border-radius:13px; padding:10px 14px; color:white; font-family:'Cairo',sans-serif; font-size:12px; outline:none; direction:rtl; }
.msg-input:focus { border-color:#b30000; background:rgba(255,255,255,0.1); }
.msg-input::placeholder { color:rgba(255,255,255,0.25); }
.msg-input:disabled { opacity:0.5; }
.send-btn { width:40px; height:40px; background:#b30000; border:none; border-radius:12px; cursor:pointer; color:white; display:flex; align-items:center; justify-content:center; flex-shrink:0; transition:all 0.2s; }
.send-btn:hover:not(:disabled) { background:#8b0000; }
.send-btn:disabled { opacity:0.35; cursor:not-allowed; }

.slide-up-enter-active,.slide-up-leave-active { transition:all 0.3s cubic-bezier(0.175,0.885,0.32,1); }
.slide-up-enter-from,.slide-up-leave-to { opacity:0; transform:translateY(16px) scale(0.97); }
</style>