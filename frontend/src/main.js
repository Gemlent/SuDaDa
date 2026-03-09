import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import VueECharts from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import '@fortawesome/fontawesome-free/css/all.css'
import { useUserStore } from '@/stores/userStore'
import { LineChart,BarChart,PieChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
} from 'echarts/components'
import '@/assets/css/main.css'

import { createI18n } from 'vue-i18n'
// 导入语言文件
import zh from './locales/zh.json'
import en from './locales/en.json'

// 获取保存的语言设置
const savedSettings = (() => {
  try {
    return JSON.parse(localStorage.getItem('app.settings.v2')) || {}
  } catch {
    return {}
  }
})()
const savedLocale = savedSettings?.appearance?.locale || 'zh-CN'

const i18n = createI18n({
  legacy: false,          // 使用 composition API 模式
  locale: savedLocale,    // 初始语言
  fallbackLocale: 'zh-CN', // 回退语言
  messages: { 'zh-CN': zh, 'en': en }
})

// 注册必须的组件
use([
  CanvasRenderer,
  LineChart,
  BarChart,
  PieChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
])

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(router)
app.use(ElementPlus)
app.use(i18n)
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}
const userStore = useUserStore()
userStore.clearUser()   // 每次启动项目先清掉缓存

app.component('vue-echarts', VueECharts)

app.mount('#app')
