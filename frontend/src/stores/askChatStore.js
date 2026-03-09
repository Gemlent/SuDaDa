import { defineStore } from 'pinia'

export const useChatStore = defineStore('askChat', {
  state: () => ({
    messages: [
      {
        role: 'assistant',
        content: '你好！我是AI助手，有什么可以帮你的吗？',
        timestamp: Date.now()
      }
    ]
  }),
  actions: {
    addMessage(message) {
      this.messages.push(message)
    },
    clearMessages() {
      this.messages = []
    },
    // 如果需要登录后清空，可以调用此方法
    resetForNewUser() {
      this.messages = [
        {
          role: 'assistant',
          content: '你好！我是AI助手，有什么可以帮你的吗？',
          timestamp: Date.now()
        }
      ]
    }
  },
  // 持久化配置：将 messages 存入 localStorage
  persist: {
    key: 'chat-history',
    storage: localStorage,
    paths: ['messages'] // 只持久化 messages 字段
  }
})