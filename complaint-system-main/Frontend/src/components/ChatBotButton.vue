<template>
  <div class="chatbot-wrapper" dir="rtl">

    <!-- FAB -->
    <button class="chat-fab" @click="toggleChat" :class="{ 'fab-open': isChatOpen }">
      <svg v-if="!isChatOpen" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2">
        <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
      </svg>
      <svg v-else width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.5">
        <line x1="18" y1="6" x2="6" y2="18"></line>
        <line x1="6" y1="6" x2="18" y2="18"></line>
      </svg>
      <span v-if="!isChatOpen && unread > 0" class="unread-badge">{{ unread }}</span>
    </button>

    <!-- Panel -->
    <transition name="slide-up">
      <div v-if="isChatOpen" class="chat-panel">

        <!-- Header -->
        <div class="chat-header">
          <div class="flex items-center gap-3">
            <div class="bot-avatar"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2"><rect x="3" y="11" width="18" height="10" rx="2"></rect><circle cx="12" cy="5" r="2"></circle><path d="M12 7v4"></path></svg></div>
            <div>
              <p class="header-title">مساعد شكاوى الذكي</p>
              <p class="header-sub">{{ isLoading ? 'يفكر...' : 'متصل • جاهز' }}</p>
            </div>
          </div>
          <button @click="toggleChat" class="close-btn">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
          </button>
        </div>

        <!-- Messages -->
        <div class="messages-area" ref="messagesRef">
          <div v-for="(msg, i) in messages" :key="i" :class="['msg-row', msg.role === 'user' ? 'msg-user' : 'msg-bot']">
            <div v-if="msg.role === 'bot'" class="bot-icon">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2"><rect x="3" y="11" width="18" height="10" rx="2"></rect><circle cx="12" cy="5" r="2"></circle><path d="M12 7v4"></path></svg>
            </div>
            <div :class="['bubble', msg.role === 'user' ? 'bubble-user' : 'bubble-bot']">
              <span v-html="renderMsg(msg.text)"></span>
            </div>
          </div>
          <div v-if="isLoading" class="msg-row msg-bot">
            <div class="bot-icon"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2"><rect x="3" y="11" width="18" height="10" rx="2"></rect><circle cx="12" cy="5" r="2"></circle><path d="M12 7v4"></path></svg></div>
            <div class="bubble bubble-bot typing"><span class="dot"></span><span class="dot"></span><span class="dot"></span></div>
          </div>
        </div>

        <!-- Chips -->
        <div v-if="showChips" class="chips-area">
          <button class="chip" @click="sendChip('كيف أقدم شكوى؟')">📝 تقديم شكوى</button>
          <button class="chip" @click="sendChip('كيف أتابع شكواي؟')">🔍 متابعة</button>
          <button class="chip" @click="sendChip('كيف أقدم مقترحاً؟')">💡 مقترح</button>
        </div>

        <!-- Input -->
        <div class="input-area">
          <input
            v-model="input"
            @keyup.enter="sendMsg"
            placeholder="اكتب سؤالك..."
            class="chat-input"
            :disabled="isLoading"
            ref="inputRef"
          />
          <button @click="sendMsg" class="send-btn" :disabled="isLoading || !input.trim()">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="22" y1="2" x2="11" y2="13"></line><polygon points="22 2 15 22 11 13 2 9 22 2"></polygon></svg>
          </button>
        </div>

      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router      = useRouter()
const isChatOpen  = ref(false)
const isLoading   = ref(false)
const showChips   = ref(true)
const unread      = ref(1)
const input       = ref('')
const messagesRef = ref(null)
const inputRef    = ref(null)

const userName = localStorage.getItem('user_name') || 'سيدي المواطن'

const messages = ref([
  {
    role: 'bot',
    text: `أهلاً بك يا ${userName}! 👋\nأنا مساعدك الذكي — يمكنني مساعدتك في:\n• **تقديم شكوى** جديدة\n• **متابعة** شكواك الحالية\n• **تقديم مقترح**\n\nاختر من الأزرار أو اكتب سؤالك:`
  }
])

// ─── Fallback محلي كامل ───
const localFallback = (text) => {
  const t = text.toLowerCase()
  if (t.includes('كيف') && (t.includes('شكو') || t.includes('قدم') || t.includes('اشتك'))) {
    return 'لتقديم شكوى:\n1️⃣ اضغط زر "تقديم شكوى"\n2️⃣ أدخل بياناتك والمحافظة\n3️⃣ اكتب تفاصيل المشكلة\n4️⃣ اضغط إرسال\nستحصل على رقم بلاغ للمتابعة.\n[زر:تقديم شكوى:/add-complaint]'
  }
  if (t.includes('متابعة') || t.includes('تابع') || t.includes('حالة') || t.includes('رقم') || t.includes('استعلام') || t.includes('وين شكوات') || t.includes('فين')) {
    return 'لمتابعة شكواك:\n1️⃣ اضغط "متابعة شكواي"\n2️⃣ أدخل رقم البلاغ الذي وصلك\n3️⃣ ستجد الحالة الحالية وآخر تحديث\n[زر:متابعة شكواي:/list]'
  }
  if (t.includes('مقترح') || t.includes('اقتراح') || t.includes('فكرة') || t.includes('تطوير')) {
    return 'لتقديم مقترح:\n1️⃣ اضغط "تقديم مقترح"\n2️⃣ اكتب فكرتك بالتفصيل\n3️⃣ سيتم مراجعتها خلال 48 ساعة\n[زر:تقديم مقترح:/add-suggestion]'
  }
  if (t.includes('مرحب') || t.includes('أهل') || t.includes('هاي') || t.includes('hello')) {
    return `أهلاً وسهلاً! 😊\nكيف يمكنني مساعدتك اليوم؟\nيمكنني مساعدتك في تقديم شكوى، متابعة شكوى، أو تقديم مقترح.`
  }
  return 'يمكنني مساعدتك في:\n• **تقديم شكوى** — اضغط الزر أدناه\n• **متابعة شكوى** — تحقق من حالة بلاغك\n• **تقديم مقترح** — شارك أفكارك\n\nماذا تحتاج؟'
}

// ─── إرسال للباك إند ───
const callBackend = async (text) => {
  try {
    const token = localStorage.getItem('token')
    const headers = { 'Content-Type': 'application/json' }
    if (token) headers['Authorization'] = `Bearer ${token}`

    const res = await fetch('http://localhost:8000/citizen/chat', {
      method:  'POST',
      headers,
      body: JSON.stringify({
        message: text,
        history: messages.value.slice(-6).map(m => ({
          role:    m.role === 'user' ? 'user' : 'assistant',
          content: m.text
        }))
      })
    })

    if (!res.ok) throw new Error(`HTTP ${res.status}`)
    const data = await res.json()
    return data.answer

  } catch (err) {
    console.warn('[ChatBot] Backend error, using fallback:', err.message)
    return localFallback(text)
  }
}

// ─── إرسال رسالة ───
const sendMsg = async () => {
  const text = input.value.trim()
  if (!text || isLoading.value) return

  showChips.value = false
  messages.value.push({ role: 'user', text })
  input.value    = ''
  isLoading.value = true
  scrollDown()

  const answer = await callBackend(text)

  isLoading.value = false
  messages.value.push({ role: 'bot', text: answer })
  scrollDown()
}

const sendChip = (text) => { input.value = text; sendMsg() }

const toggleChat = () => {
  isChatOpen.value = !isChatOpen.value
  if (isChatOpen.value) { unread.value = 0; nextTick(() => inputRef.value?.focus()); scrollDown() }
}

const scrollDown = async () => {
  await nextTick()
  if (messagesRef.value) messagesRef.value.scrollTop = messagesRef.value.scrollHeight
}

// ─── رندر الرسائل مع أزرار ───
const renderMsg = (text) => {
  let t = text
    .replace(/\[زر:([^:]+):([^\]]+)\]/g, (_, label, path) =>
      `<button class="inline-btn" onclick="window.__chatNav('${path}')">${label} ←</button>`
    )
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/\n/g, '<br>')
  return t
}

onMounted(() => {
  window.__chatNav = (path) => { router.push(path); isChatOpen.value = false }
  scrollDown()
})
</script>

<style scoped>
.chatbot-wrapper { position:fixed; bottom:28px; left:28px; z-index:10000; font-family:'Cairo',sans-serif; direction:rtl; }

.chat-fab {
  width:62px; height:62px; border-radius:50%;
  background:linear-gradient(135deg,#b30000,#8b0000);
  border:none; cursor:pointer;
  display:flex; align-items:center; justify-content:center;
  box-shadow:0 8px 28px rgba(179,0,0,0.45);
  transition:all 0.3s cubic-bezier(0.175,0.885,0.32,1.275);
  position:relative;
}
.chat-fab:hover { transform:scale(1.1); }
.fab-open { background:linear-gradient(135deg,#1e293b,#0f172a) !important; }
.unread-badge { position:absolute; top:-3px; right:-3px; background:#ef4444; color:white; font-size:10px; font-weight:900; width:20px; height:20px; border-radius:50%; display:flex; align-items:center; justify-content:center; border:2px solid white; }

.chat-panel {
  position:absolute; bottom:76px; left:0;
  width:360px; max-height:560px;
  background:white; border-radius:24px;
  box-shadow:0 20px 60px rgba(0,0,0,0.18);
  display:flex; flex-direction:column; overflow:hidden;
  border:1px solid #f0f0f0;
}

.chat-header { background:linear-gradient(135deg,#b30000,#8b0000); color:white; padding:16px 20px; display:flex; justify-content:space-between; align-items:center; flex-shrink:0; }
.bot-avatar { width:36px; height:36px; background:rgba(255,255,255,0.2); border-radius:50%; display:flex; align-items:center; justify-content:center; flex-shrink:0; }
.header-title { font-weight:900; font-size:13px; }
.header-sub   { font-size:10px; opacity:0.7; margin-top:2px; }
.close-btn    { background:rgba(255,255,255,0.15); border:none; cursor:pointer; color:white; width:30px; height:30px; border-radius:50%; display:flex; align-items:center; justify-content:center; }

.messages-area { flex:1; overflow-y:auto; padding:14px; display:flex; flex-direction:column; gap:10px; background:#f8fafc; min-height:0; }
.messages-area::-webkit-scrollbar { width:3px; }
.messages-area::-webkit-scrollbar-thumb { background:#e2e8f0; border-radius:4px; }

.msg-row  { display:flex; align-items:flex-end; gap:8px; }
.msg-user { flex-direction:row-reverse; }
.bot-icon { width:26px; height:26px; background:#b30000; border-radius:50%; display:flex; align-items:center; justify-content:center; flex-shrink:0; }

.bubble { max-width:84%; border-radius:18px; padding:10px 14px; font-size:13px; line-height:1.7; }
.bubble-bot  { background:white; color:#1e293b; border-radius:4px 18px 18px 18px; border:1px solid #e2e8f0; }
.bubble-user { background:#b30000; color:white; border-radius:18px 4px 18px 18px; }

.typing { display:flex; gap:5px; align-items:center; padding:14px 18px !important; }
.dot { width:7px; height:7px; background:#b30000; border-radius:50%; animation:bounce 1.2s infinite; }
.dot:nth-child(2) { animation-delay:0.2s; }
.dot:nth-child(3) { animation-delay:0.4s; }
@keyframes bounce { 0%,60%,100% { transform:translateY(0); } 30% { transform:translateY(-8px); } }

.chips-area { display:flex; gap:7px; padding:10px 14px; flex-wrap:wrap; border-top:1px solid #f1f5f9; flex-shrink:0; }
.chip { background:#fff5f5; border:1px solid #fca5a5; color:#b30000; border-radius:20px; padding:6px 12px; font-size:11px; font-weight:700; cursor:pointer; font-family:'Cairo',sans-serif; transition:all 0.2s; }
.chip:hover { background:#b30000; color:white; border-color:#b30000; }

.input-area { display:flex; gap:8px; padding:12px 14px; border-top:1px solid #f1f5f9; flex-shrink:0; }
.chat-input { flex:1; border:1.5px solid #e2e8f0; border-radius:12px; padding:10px 14px; font-family:'Cairo',sans-serif; font-size:13px; outline:none; direction:rtl; background:#f8fafc; }
.chat-input:focus { border-color:#b30000; background:white; }
.send-btn { width:40px; height:40px; background:#b30000; border:none; border-radius:12px; cursor:pointer; color:white; display:flex; align-items:center; justify-content:center; flex-shrink:0; transition:all 0.2s; }
.send-btn:hover:not(:disabled) { background:#8b0000; }
.send-btn:disabled { opacity:0.4; cursor:not-allowed; }

.slide-up-enter-active, .slide-up-leave-active { transition:all 0.3s cubic-bezier(0.175,0.885,0.32,1); }
.slide-up-enter-from, .slide-up-leave-to { opacity:0; transform:translateY(16px) scale(0.97); }

:deep(.inline-btn) { display:inline-block; margin-top:8px; background:#b30000; color:white; border:none; border-radius:10px; padding:7px 16px; font-size:12px; font-weight:800; cursor:pointer; font-family:'Cairo',sans-serif; transition:all 0.2s; }
:deep(.inline-btn):hover { background:#8b0000; }
</style>