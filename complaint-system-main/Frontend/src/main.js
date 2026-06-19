import './assets/main.css'
import { createApp } from 'vue'
import App from './App.vue'
import router from './router'

// 1. استيراد المكتبات
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import VueApexCharts from "vue3-apexcharts"
// 2. إنشاء التطبيق أولاً (ده أهم سطر)
const app = createApp(App)

// 3. تسجيل المكتبات في التطبيق بعد إنشاؤه
app.use(router)
app.use(ElementPlus)
app.use(VueApexCharts) // تسجيل ApexCharts هنا صح

// 4. التشغيل
app.mount('#app')
