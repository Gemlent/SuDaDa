import { createRouter, createWebHistory } from 'vue-router'
import { ElMessage } from 'element-plus'
import component from 'element-plus/es/components/tree-select/src/tree-select-option.mjs'

// 在routes数组中添加详情页面的路由
const routes = [
  {
    path: '/',
    component: () => import('@/views/Layout.vue'),
    redirect: '/home',
    children: [
      { path: 'login', name: 'Login', component: () => import('@/views/Login.vue') },
      { path: 'register', name: 'Register', component: () => import('@/views/Register.vue') },
      { path: 'reset', name: 'Reset', component: () => import('@/views/Reset.vue')},

      { path: 'home', name: 'Home', component: () => import('@/views/Home.vue') },
      { path: 'resource', name: 'Resource', component: () => import('@/views/Resource.vue') },
      { path: 'ask', name: 'AskAi', component: () => import('@/views/AskAi.vue')},
      
      { path: 'me', name: 'Me', component: () => import('@/views/Me.vue') },
      { path: 'settings', name: 'Settings', component: () => import('@/views/Settings.vue') },
      // 添加详情页面路由
      { 
        path: 'post/:id', 
        name: 'PostDetail', 
        component: () => import('@/views/feed/PostDetail.vue')
      },
      { 
        path: 'topic/:id', 
        name: 'TopicDetail', 
        component: () => import('@/views/feed/TopicDetail.vue')
      },
      { 
        path: 'resource/:id',
        name: 'ResourceDetail',
        component: () => import('@/views/resource/ResourceDetail.vue') 
      },
    ]
  },
  { path: '/:pathMatch(.*)*', name: 'NotFound', component: () => import('@/views/NotFound.vue') },
  {
    path: '/forgot-password',
    name: 'ForgotPassword',
    component: () => import('@/views/ForgotPassword.vue')
  }
]

const router = createRouter({
  history: createWebHistory(), // 若后端未配置SPA回退，先用 createWebHashHistory()
  routes
})

// 路由拦截
router.beforeEach((to, from, next) => {
  const token = JSON.parse(localStorage.getItem('loginUser') || '{}')?.token

  if (to.meta.requiresAuth && !token) {
    ElMessage.warning('请先登录后再访问该功能')
    return next({ path: '/login', query: { redirect: to.fullPath } })
  }

  if (token && (to.path === '/login')) {
    return next('/home')
  }

  next()
})

export default router
