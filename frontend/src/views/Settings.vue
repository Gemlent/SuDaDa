<!-- src/views/Settings.vue -->
<template>
  <div class="container settings">
    <div class="head">
      <h1 class="title">{{ $t('settings.title') }}</h1>
      <div class="actions">
        <button class="btn" @click="goBack">{{ $t('common.back') }}</button>
        <button class="btn" @click="resetToDefaults">{{ $t('common.reset') }}</button>
        <button class="btn primary" @click="saveAll">💾 {{ $t('common.save') }}</button>
      </div>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading">{{ $t('common.loading') }}</div>

    <template v-else>
      <!-- 个人资料 -->
      <section class="card">
        <h2 class="section-title">{{ $t('settings.profile') }}</h2>
        <div class="grid-2">
          <div class="field">
            <label>{{ $t('settings.name') }}</label>
            <input v-model="profileForm.name" class="input" :placeholder="$t('settings.name')" />
          </div>
          <div class="field">
            <label>{{ $t('settings.email') }}</label>
            <input v-model="profileForm.email" class="input" type="email" :placeholder="$t('settings.email')" />
          </div>
        </div>
        <div class="grid-2">
          <div class="field">
            <label>{{ $t('settings.phone') }}</label>
            <input v-model="profileForm.phone" class="input" :placeholder="$t('settings.phone')" />
          </div>
          <div class="field">
            <label>{{ $t('settings.avatar') }}</label>
            <input v-model="profileForm.avatar" class="input" :placeholder="$t('settings.avatar')" />
          </div>
        </div>
        <div class="grid-2">
          <div class="field">
            <label>{{ $t('settings.location') }}</label>
            <input v-model="profileForm.location" class="input" :placeholder="$t('settings.location')" />
          </div>
          <div class="field">
            <label>{{ $t('settings.role') }}</label>
            <input v-model="profileForm.role" class="input" :placeholder="$t('settings.role')" />
          </div>
        </div>
        <div class="grid-2">
          <div class="field">
            <label>{{ $t('settings.company') }}</label>
            <input v-model="profileForm.company" class="input" :placeholder="$t('settings.company')" />
          </div>
          <div class="field">
            <label>{{ $t('settings.education') }}</label>
            <input v-model="profileForm.education" class="input" :placeholder="$t('settings.education')" />
          </div>
        </div>
        <div class="grid-2">
          <div class="field">
            <label>{{ $t('settings.website') }}</label>
            <input v-model="profileForm.website" class="input" :placeholder="$t('settings.website')" />
          </div>
          <div class="field">
            <label>{{ $t('settings.github') }}</label>
            <input v-model="profileForm.github" class="input" :placeholder="$t('settings.github')" />
          </div>
        </div>
        <div class="grid-2">
          <div class="field">
            <label>{{ $t('settings.wechat') }}</label>
            <input v-model="profileForm.wechat" class="input" :placeholder="$t('settings.wechat')" />
          </div>
          <div class="field">
            <label>{{ $t('settings.introduction') }}</label>
            <input v-model="profileForm.introduction" class="input" :placeholder="$t('settings.introduction')" />
          </div>
        </div>
      </section>

      <!-- 外观与偏好 -->
      <section class="card">
        <h2 class="section-title">{{ $t('settings.appearance') }}</h2>
        <div class="grid-2">
          <div class="field">
            <label>{{ $t('settings.theme') }}</label>
            <select v-model="appearance.theme" class="input" @change="applyTheme">
              <option value="system">{{ $t('settings.themeSystem') }}</option>
              <option value="light">{{ $t('settings.themeLight') }}</option>
              <option value="dark">{{ $t('settings.themeDark') }}</option>
            </select>
            <small class="muted">{{ $t('settings.themeHint') }}</small>
          </div>
          <div class="field">
            <label>{{ $t('settings.language') }}</label>
            <select v-model="appearance.locale" class="input">
              <option value="zh-CN">{{ $t('settings.languageZh') }}</option>
              <option value="en">{{ $t('settings.languageEn') }}</option>
            </select>
          </div>
        </div>
      </section>

      <!-- 通知 -->
      <section class="card">
        <h2 class="section-title">{{ $t('settings.notify') }}</h2>
        <div class="grid-3">
          <div class="field">
            <label class="switch">
              <input type="checkbox" v-model="notify.email">
              <span>{{ $t('settings.emailNotify') }}</span>
            </label>
            <small class="muted">{{ $t('settings.emailNotifyHint') }}</small>
          </div>
          <div class="field">
            <label class="switch">
              <input type="checkbox" v-model="notify.inApp">
              <span>{{ $t('settings.inAppNotify') }}</span>
            </label>
            <small class="muted">{{ $t('settings.inAppNotifyHint') }}</small>
          </div>
          <div class="field">
            <label>{{ $t('settings.digestAt') }}</label>
            <input class="input" type="time" v-model="notify.digestAt" />
            <small class="muted">{{ $t('settings.digestAtHint') }}</small>
          </div>
        </div>
      </section>

      <!-- AI 功能 -->
      <section class="card">
        <h2 class="section-title">{{ $t('settings.ai') }}</h2>
        <div class="grid-3">
          <div class="field">
            <label class="switch">
              <input type="checkbox" v-model="ai.autoAnswer">
              <span>{{ $t('settings.autoAnswer') }}</span>
            </label>
            <small class="muted">{{ $t('settings.autoAnswerHint') }}</small>
          </div>
          <div class="field">
            <label class="switch">
              <input type="checkbox" v-model="ai.compareOpinions">
              <span>{{ $t('settings.compareOpinions') }}</span>
            </label>
            <small class="muted">{{ $t('settings.compareOpinionsHint') }}</small>
          </div>
          <div class="field">
            <label class="switch">
              <input type="checkbox" v-model="ai.planGen">
              <span>{{ $t('settings.planGen') }}</span>
            </label>
            <small class="muted">{{ $t('settings.planGenHint') }}</small>
          </div>
        </div>
        <div class="grid-2">
          <div class="field">
            <label>{{ $t('settings.temperature') }}</label>
            <input class="input" type="number" step="0.05" min="0" max="1" v-model.number="ai.temperature" />
          </div>
          <div class="field">
            <label>{{ $t('settings.maxTokens') }}</label>
            <input class="input" type="number" min="64" max="4096" v-model.number="ai.maxTokens" />
          </div>
        </div>
      </section>

      <!-- 账户与安全 -->
      <section class="card">
        <h2 class="section-title">{{ $t('settings.security') }}</h2>
        <div class="grid-2">
          <div class="field">
            <label>{{ $t('settings.enable2FA') }}</label>
            <label class="switch">
              <input type="checkbox" v-model="security.enable2FA">
              <span>{{ $t('settings.enable2FA') }}</span>
            </label>
          </div>
          <div class="field">
            <label>{{ $t('settings.sessionTTL') }}</label>
            <input class="input" type="number" min="1" max="30" v-model.number="security.sessionTTL" />
          </div>
        </div>
        <div class="danger">
          <button class="btn danger-btn" @click="logoutAll">{{ $t('settings.logoutAll') }}</button>
          <small class="muted">{{ $t('settings.logoutAllHint') }}</small>
        </div>
      </section>
    </template>

    <footer class="footer">
      <button class="btn" @click="resetToDefaults">{{ $t('common.reset') }}</button>
      <button class="btn primary" @click="saveAll">{{ $t('common.save') }}</button>
    </footer>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getUserInfo, updateUserInfo } from '@/api/user'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()

const { locale } = useI18n()
const router = useRouter()
const loading = ref(false)

// 用户资料表单
const profileForm = reactive({
  name: '',
  email: '',
  phone: '',
  avatar: '',
  introduction: '',
  location: '',
  role: '',
  company: '',
  education: '',
  website: '',
  github: '',
  wechat: ''
})

// 应用设置（存储于 localStorage）
const LS_KEY = 'app.settings.v2'

const defaultSettings = {
  appearance: {
    theme: 'system',
    locale: 'zh-CN'
  },
  notify: {
    email: true,
    inApp: true,
    digestAt: '09:00'
  },
  ai: {
    autoAnswer: true,
    compareOpinions: true,
    planGen: true,
    temperature: 0.4,
    maxTokens: 1024
  },
  security: {
    enable2FA: false,
    sessionTTL: 7
  }
}

const appearance = reactive({ ...defaultSettings.appearance })
const notify = reactive({ ...defaultSettings.notify })
const ai = reactive({ ...defaultSettings.ai })
const security = reactive({ ...defaultSettings.security })

// 监听主题变化，自动应用
watch(() => appearance.theme, (newTheme) => {
  applyTheme(newTheme)
})

// 加载用户资料
const loadUserInfo = async () => {
  loading.value = true
  try {
    const res = await getUserInfo()
    if (res.code === 1) {
      const data = res.data
      Object.assign(profileForm, {
        name: data.name || '',
        email: data.email || '',
        phone: data.phone || '',
        avatar: data.avatar || '',
        introduction: data.introduction || '',
        location: data.location || '',
        role: data.role || '',
        company: data.company || '',
        education: data.education || '',
        website: data.website || '',
        github: data.github || '',
        wechat: data.wechat || ''
      })
    } else {
      ElMessage.error('获取用户信息失败')
    }
  } catch (error) {
    console.error(error)
    ElMessage.error('网络错误')
  } finally {
    loading.value = false
  }
}

// 加载应用设置（localStorage）
// 在 loadSettings 中，加载后同步 locale
const loadSettings = () => {
  try {
    const raw = localStorage.getItem(LS_KEY)
    if (raw) {
      const parsed = JSON.parse(raw)
      if (parsed.appearance) Object.assign(appearance, parsed.appearance)
      if (parsed.notify) Object.assign(notify, parsed.notify)
      if (parsed.ai) Object.assign(ai, parsed.ai)
      if (parsed.security) Object.assign(security, parsed.security)
    }
  } catch (e) {
    console.warn('加载设置失败', e)
  }
  applyTheme(appearance.theme)
  locale.value = appearance.locale  // 同步语言
}

// 保存所有设置
const saveAll = async () => {
  // 1. 保存个人资料到后端
  try {
    const profileRes = await updateUserInfo(profileForm)
    if (profileRes.code === 1) {
      ElMessage.success('个人资料保存成功')
      // 更新本地存储的登录用户信息（可选）
      const loginUser = JSON.parse(localStorage.getItem('loginUser') || '{}')
      loginUser.name = profileForm.name
      loginUser.avatar = profileForm.avatar
      localStorage.setItem('loginUser', JSON.stringify(loginUser))
      window.dispatchEvent(new Event('auth:changed'))
    } else {
      ElMessage.error(profileRes.msg || '资料保存失败')
    }
  } catch (error) {
    console.error(error)
    ElMessage.error('资料保存失败')
    return
  }

  // 2. 保存应用设置到 localStorage
  // 保存应用设置
  const settings = {
    appearance: { ...appearance },
    notify: { ...notify },
    ai: { ...ai },
    security: { ...security }
  }
  localStorage.setItem(LS_KEY, JSON.stringify(settings))

  // 应用语言
  locale.value = appearance.locale

  ElMessage.success($t('settings.saveSuccess'))

}

// 重置为默认设置（仅应用设置，不重置个人资料）
const resetToDefaults = () => {
  Object.assign(appearance, defaultSettings.appearance)
  Object.assign(notify, defaultSettings.notify)
  Object.assign(ai, defaultSettings.ai)
  Object.assign(security, defaultSettings.security)
  applyTheme(appearance.theme)
  ElMessage.success('已重置为默认设置')
}

// 主题应用
const applyTheme = (theme) => {
  const root = document.documentElement
  root.classList.remove('light', 'dark')
  
  if (theme === 'system') {
    const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches
    root.classList.add(prefersDark ? 'dark' : 'light')
  } else {
    root.classList.add(theme)
  }
}

// 语言应用（需要 i18n 支持，这里仅做示例）
const applyLocale = (locale) => {
  // 如果有 i18n 实例，可以切换
  // i18n.global.locale = locale
  // 这里只是保存，实际应用需要全局 i18n 配置
  localStorage.setItem('locale', locale)
  ElMessage.success(`语言切换为 ${locale === 'zh-CN' ? '简体中文' : 'English'}`)
}

// 返回
const goBack = () => {
  router.back()
}

// 退出所有设备（演示）
const logoutAll = () => {
  if (confirm('确定要退出所有设备吗？')) {
    // 调用后端接口 /api/account/logout-all
    ElMessage.success('已退出所有设备（演示）')
  }
}

let mediaHandler // 用于保存监听函数

onMounted(() => {
  loadUserInfo()
  loadSettings()
  
  const media = window.matchMedia('(prefers-color-scheme: dark)')
  mediaHandler = () => {
    if (appearance.theme === 'system') applyTheme('system')
  }
  media.addEventListener('change', mediaHandler)
})

onUnmounted(() => {
  const media = window.matchMedia('(prefers-color-scheme: dark)')
  media.removeEventListener('change', mediaHandler)
})

// 监听系统主题变化
const media = window.matchMedia('(prefers-color-scheme: dark)')
media.addEventListener?.('change', () => {
  if (appearance.theme === 'system') applyTheme('system')
})
</script>

<style scoped>
/* 复用你原有的 Settings.vue 样式，稍作调整 */
.settings { padding-top: 24px; padding-bottom: 40px; }
.head { display:flex; align-items:center; gap:14px; margin-bottom:14px; }
.head .actions { margin-left:auto; display:flex; gap:10px; flex-wrap: wrap; }
.title { font-size:24px; margin:0; }
.loading { text-align: center; padding: 40px; color: #999; }
.card {
  margin: 16px 0;
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 16px;
  padding: 18px;
}
.section-title { margin:0 0 12px; font-size:18px; }
.grid-2 { display:grid; grid-template-columns: 1fr 1fr; gap:14px; }
.grid-3 { display:grid; grid-template-columns: 1fr 1fr 1fr; gap:14px; }
.field { display:flex; flex-direction:column; gap:8px; }
label { font-weight:600; }
.input {
  border:1px solid #e5e7eb;
  background:#fff;
  color:#111; padding:10px 12px; border-radius:12px; outline:none;
}
.input:focus { box-shadow: 0 0 0 3px rgba(30,128,255,0.25); }
.switch { display:flex; align-items:center; gap:10px; }
.btn{
  border:1px solid #e5e7eb; background:#fff; color:#111;
  padding:8px 14px; border-radius:12px; display:inline-flex; align-items:center; gap:8px; cursor:pointer; transition:.2s;
}
.btn:hover{ transform: translateY(-1px); background:#f5f7fa; }
.btn.primary{ background: #1e80ff; color:#fff; border-color:#1e80ff; }
.danger{ margin-top:12px; display:flex; align-items:center; gap:10px; }
.danger-btn{ border-color:#ff5959; color:#ff5959; }
.footer{ display:flex; justify-content:flex-end; gap:10px; padding-top:10px; }

@media (max-width: 860px){
  .grid-2, .grid-3 { grid-template-columns: 1fr; }
  .head { flex-direction: column; align-items: flex-start; gap:8px; }
  .head .actions { margin-left:0; }
}
</style>