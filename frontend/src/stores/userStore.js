// stores/userStore.js
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useUserStore = defineStore('user', () => {
  const user = ref(null)
  const userId = ref(null)
  const token = ref(null)
  
  // 从 localStorage 初始化用户
  function initUserFromStorage() {
    try {
      const loginUserStr = localStorage.getItem('loginUser')
      if (loginUserStr) {
        const loginUser = JSON.parse(loginUserStr)
        user.value = loginUser
        userId.value = loginUser.id
        token.value = loginUser.token
        console.log('从存储初始化用户成功:', {
          id: loginUser.id,
          username: loginUser.username,
          token: loginUser.token ? '存在' : '不存在'
        })
      } else {
        console.log('localStorage中没有loginUser')
      }
    } catch (error) {
      console.error('初始化用户失败:', error)
      clearUser()
    }
  }
  
  // 设置用户（登录成功时调用）
  function setUser(userData) {
    user.value = userData
    userId.value = userData.id
    token.value = userData.token
    localStorage.setItem('loginUser', JSON.stringify(userData))
    console.log('设置用户成功:', userData)
  }
  
  // 清除用户
  function clearUser() {
    user.value = null
    userId.value = null
    token.value = null
    localStorage.removeItem('loginUser')
  }
  
  // 检查登录状态
  const isLoggedIn = computed(() => {
    return !!(userId.value && token.value)
  })
  
  // 初始化
  initUserFromStorage()
  
  return {
    user,
    userId,
    token,
    isLoggedIn,
    initUserFromStorage,
    setUser,
    clearUser
  }
})