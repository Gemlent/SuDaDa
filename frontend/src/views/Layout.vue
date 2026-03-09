<template>
  <div class="zh-layout">
    <template v-if="route.path !== '/login'">
      <header class="zh-header">
        <div class="zh-container header-inner">
          <div class="left">
            <router-link to="/home" class="logo" aria-label="首页">
              <span class="logo-dot" />
              <span class="logo-text">SUDADA</span>
            </router-link>

            <nav class="top-nav" role="navigation" aria-label="主导航">
              <router-link v-for="item in navs" :key="item.path" :to="item.path" class="nav-link"
                active-class="nav-active">
                {{ item.label }}
              </router-link>
            </nav>
          </div>

          <div class="middle">
            <form class="search" @submit.prevent="onSearch">
              <input v-model.trim="keyword" type="search" placeholder="搜索内容、话题或用户" aria-label="搜索" />
              <button type="submit" class="search-btn" aria-label="搜索">&#128269;</button>
            </form>
          </div>

          <div class="right">
            <template v-if="!isAuthed">
              <router-link class="text-link" :to="loginLink">{{ $t('nav.login') }}</router-link>
              <span class="divider-vert" aria-hidden="true">|</span>
              <router-link class="text-link" to="/register">{{ $t('nav.register') }}</router-link>
            </template>

            <template v-else>

              <button class="icon-btn" :title="$t('nav.notifications')" aria-label="通知" @click="goNotice">
                🔔
                <span v-if="unreadCount > 0" class="badge">
                  {{ unreadCount > 99 ? '99+' : unreadCount }}
                </span>
              </button>

              <div class="avatar-wrap" @click.stop="toggleMenu" role="button" aria-label="用户菜单" :aria-expanded="menuOpen">
                <div class="avatar">
                  <img :src="avatarUrl" alt="avatar" />
                </div>
                <ul v-show="menuOpen" class="dropdown" @click.stop>
                  <li><router-link to="/me">{{ $t('nav.profile') }}</router-link></li>
                  <li><router-link to="/settings">{{ $t('nav.settings') }}</router-link></li>
                  
                  <li><a href="javascript:void(0)" @click="openPwdDialog">{{ $t('nav.changePassword') }}</a></li>
                  
                  <li class="divider"></li>
                  <li><a href="javascript:void(0)" @click="logout">{{ $t('nav.logout') }}</a></li>
                </ul>
              </div>
            </template>
          </div>
        </div>
      </header>
    </template>

    <main class="zh-main" :class="{ 'full-page': route.path === '/login' }">
      <div class="zh-container" :class="{ 'full-page': route.path === '/login' }">
        <router-view v-slot="{ Component }">
          <transition name="page" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </div>
    </main>

    <el-dialog
      v-model="pwdDialogVisible"
      :title="$t('reset.title')"
      width="400px"
      append-to-body
      :close-on-click-modal="false"
    >
      <el-form :model="pwdForm" label-width="80px" label-position="top">
        <el-form-item :label="$t('reset.username')">
          <el-input :model-value="loginUser?.username || loginUser?.name" disabled />
        </el-form-item>
        
        <el-form-item :lable="$t('reset.oldPassword')" required>
          <el-input 
            v-model="pwdForm.oldPassword" 
            type="password" 
            show-password 
            placeholder="请输入旧密码"
          />
        </el-form-item>
        
        <el-form-item :lable="$t('reset.newPassword')" required>
          <el-input 
            v-model="pwdForm.newPassword" 
            type="password" 
            show-password 
            placeholder="请输入新密码 (6-32位)"
          />
        </el-form-item>

        <el-form-item :lable="$t('reset.confirmPassword')" required>
          <el-input 
            v-model="pwdForm.confirmPassword" 
            type="password" 
            show-password 
            placeholder="请再次输入新密码"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="pwdDialogVisible = false">{{ $t('reset.backBtn') }}</el-button>
          <el-button type="primary" :loading="pwdLoading" @click="handlePwdUpdate">
            {{ $t('reset.submitBtn') }}
          </el-button>
        </span>
      </template>
    </el-dialog>

  </div>
</template>

<script setup>
// ... 你的原有 script 保持不变
import { ref, reactive, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { updatePassword } from '@/api/user.js'
import { ElMessage } from 'element-plus'
import { useI18n } from 'vue-i18n'
const { t } = useI18n()

const router = useRouter()
const route = useRoute()

// --- 顶部导航配置 ---
const navs = computed(() => [
  { label: t('nav.home'), path: '/home' },
  { label: t('nav.resource'), path: '/resource' },
  { label: t('nav.ask'), path: '/ask' },
])

const keyword = ref('')
const menuOpen = ref(false)

// --- 认证态管理 ---
const loginUser = ref(readLoginUser())
const isAuthed = computed(() => !!loginUser.value?.token)
const avatarUrl = computed(
  () => loginUser.value?.avatar || 'https://api.dicebear.com/7.x/initials/svg?seed=U'
)
const unreadCount = ref(0)

function readLoginUser() {
  try { return JSON.parse(localStorage.getItem('loginUser') || '{}') } catch { return {} }
}

const onStorage = (e) => {
  if (e.key === 'loginUser') {
    loginUser.value = readLoginUser()
  }
}
const onAuthChanged = () => { loginUser.value = readLoginUser() }

onMounted(() => {
  window.addEventListener('storage', onStorage)
  window.addEventListener('click', onWindowClick)
  window.addEventListener('auth:changed', onAuthChanged)
})
onBeforeUnmount(() => {
  window.removeEventListener('storage', onStorage)
  window.removeEventListener('click', onWindowClick)
  window.removeEventListener('auth:changed', onAuthChanged)
})
const onWindowClick = () => (menuOpen.value = false)

// --- 导航操作 ---
const onSearch = () => {
  if (!keyword.value) return
  router.push({ path: '/search', query: { q: keyword.value } })
}
const goNotice = () => router.push('/notifications')

// 头像菜单控制
const toggleMenu = (e) => {
  e.stopPropagation()
  menuOpen.value = !menuOpen.value
}

const logout = () => {
  localStorage.removeItem('loginUser')
  loginUser.value = {}
  router.replace('/home')
}

const loginLink = computed(() => ({
  path: '/login',
  query: { redirect: route.fullPath }
}))

// --- 修改密码逻辑 ---
const pwdDialogVisible = ref(false)
const pwdLoading = ref(false)
const pwdForm = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const openPwdDialog = () => {
  menuOpen.value = false
  pwdForm.oldPassword = ''
  pwdForm.newPassword = ''
  pwdForm.confirmPassword = ''
  pwdDialogVisible.value = true
}

const handlePwdUpdate = async () => {
  if (!pwdForm.oldPassword || !pwdForm.newPassword) {
    ElMessage.warning('请填写完整')
    return
  }
  if (pwdForm.newPassword !== pwdForm.confirmPassword) {
    ElMessage.warning('两次新密码输入不一致')
    return
  }
  if (pwdForm.newPassword.length < 6) {
    ElMessage.warning('新密码长度不能少于6位')
    return
  }

  pwdLoading.value = true
  try {
    const res = await updatePassword({
      oldPassword: pwdForm.oldPassword,
      newPassword: pwdForm.newPassword
    })

    if (res.code === 1) {
      ElMessage.success('密码修改成功，请重新登录')
      pwdDialogVisible.value = false
      setTimeout(() => {
        logout()
        router.push('/login')
      }, 1000)
    } else {
      ElMessage.error(res.msg || '修改失败，请检查旧密码')
    }
  } catch (error) {
    console.error(error)
    ElMessage.error('网络请求失败')
  } finally {
    pwdLoading.value = false
  }
}
</script>

<style scoped>
/* 使用 CSS 变量，移除了所有固定颜色值 */
.zh-layout {
  min-height: 100vh;
  background: var(--bg-color);
  color: var(--text-color);
}

.zh-container {
  width: min(1100px, 92vw);
  margin: 0 auto;
}

/* 登录页全屏样式 */
.zh-container.full-page {
  width: 100%;
  max-width: none;
  margin: 0;
  padding: 0;
}

.zh-main.full-page {
  padding: 0;
}

/* 顶部栏 */
.zh-header {
  position: sticky;
  top: 0;
  z-index: 1000;
  height: 60px;
  background: var(--header-bg);
  backdrop-filter: blur(8px);
  border-bottom: 1px solid var(--border-color);
}

.header-inner {
  height: 100%;
  display: grid;
  grid-template-columns: 1fr 1.2fr auto;
  align-items: center;
  gap: 16px;
}

/* 左侧：Logo + 导航 */
.left {
  display: flex;
  align-items: center;
  gap: 18px;
  margin-left: 30px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 8px;
  text-decoration: none;
  color: var(--text-color);
}

.logo-dot {
  width: 22px;
  height: 22px;
  border-radius: 6px;
  background: var(--primary-color);
  display: inline-block;
}

.logo-text {
  margin-right: 30px;
  font-weight: 700;
  letter-spacing: .2px;
}

.top-nav {
  display: flex;
  gap: 12px;
}

.nav-link {
  padding: 6px 20px;
  border-radius: 8px;
  color: var(--muted-color);
  text-decoration: none;
}

.nav-link:hover {
  background: rgba(var(--border-rgb), 0.2);
  color: var(--text-color);
}

.nav-active {
  background: rgba(var(--primary-rgb), 0.1);
  color: var(--primary-color);
}

/* 中间：搜索 */
.middle {
  display: flex;
}

.search {
  width: 100%;
  display: flex;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  overflow: hidden;
  background: rgba(var(--border-rgb), 0.05);
}

.search input {
  flex: 1;
  height: 36px;
  padding: 0 12px;
  border: none;
  outline: none;
  background: transparent;
  color: var(--text-color);
}

.search-btn {
  padding: 0 12px;
  border: none;
  border-left: 1px solid var(--border-color);
  background: var(--primary-color);
  color: #fff;
  cursor: pointer;
}

.search-btn:hover {
  background: var(--primary-hover);
}

/* 右侧：动作区 */
.right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.text-link {
  color: var(--primary-color);
  text-decoration: none;
  line-height: 36px;
  padding: 0 2px;
}

.text-link:hover {
  text-decoration: underline;
}

.divider-vert {
  color: var(--muted-color);
  padding: 0 4px;
}

.ask-btn {
  height: 36px;
  padding: 0 14px;
  border-radius: 10px;
  border: none;
  background: var(--primary-color);
  color: #fff;
  cursor: pointer;
}

.ask-btn:hover {
  background: var(--primary-hover);
}

.icon-btn {
  position: relative;
  height: 36px;
  padding: 0 10px;
  border-radius: 10px;
  border: 1px solid var(--border-color);
  background: var(--bg-color);
  cursor: pointer;
  color: var(--text-color);
}

.icon-btn:hover {
  background: rgba(var(--border-rgb), 0.1);
}

.badge {
  position: absolute;
  top: -6px;
  right: -6px;
  min-width: 18px;
  height: 18px;
  padding: 0 4px;
  border-radius: 9px;
  background: #ff4d4f;
  color: #fff;
  font-size: 12px;
  line-height: 18px;
  text-align: center;
}

/* 头像 + 下拉 */
.avatar-wrap { position: relative; }

.avatar {
  width: 36px; height: 36px;
  border-radius: 12px;
  overflow: hidden;                  
  border: 1px solid var(--border-color);
  background: var(--bg-color);
  cursor: pointer;
}
.avatar img {
  width: 100%; height: 100%; object-fit: cover;
}

.dropdown {
  position: absolute; right: 0; top: calc(100% + 8px);
  z-index: 1001;
  right: 0;
  top: calc(100% + 8px);
  width: 160px;
  background: var(--bg-color);
  border: 1px solid var(--border-color);
  border-radius: 10px;
  box-shadow: 0 12px 30px var(--shadow-color);
  list-style: none;
  padding: 6px 0;
}

.dropdown li {
  line-height: 36px;
}

.dropdown a,
.dropdown :deep(a) {
  display: block;
  padding: 0 12px;
  color: var(--text-color);
  text-decoration: none;
}

.dropdown a:hover {
  background: rgba(var(--border-rgb), 0.2);
}

.dropdown .divider {
  height: 1px;
  background: var(--border-color);
  margin: 6px 0;
}

/* 主体区 */
.zh-main {
  padding: 18px 0 42px 0;
}

.page-enter-active,
.page-leave-active {
  transition: opacity .2s ease
}

.page-enter-from,
.page-leave-to {
  opacity: 0
}

/* 响应式 */
@media (max-width: 960px) {
  .header-inner {
    grid-template-columns: 1fr auto auto;
    gap: 10px;
  }
  .top-nav {
    display: none;
  }
  .middle {
    display: none;
  }
}
</style>