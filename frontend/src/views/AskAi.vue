<template>
  <div class="chat-container">
    <div class="chat-header">
      <h2>AI 助手</h2>
    </div>
    
    <div class="message-list" ref="messageListRef">
      <div
        v-for="(msg, index) in messages"
        :key="index"
        class="message-item"
        :class="msg.role === 'user' ? 'user-message' : 'ai-message'"
      >
        <div class="avatar">
          <el-avatar v-if="msg.role === 'user'" :size="40" icon="UserFilled" />
          <el-avatar v-else :size="40" style="background-color: #87d068;" icon="Monitor" />
        </div>
        <div class="bubble">
          <!-- 如果是AI消息，使用Markdown渲染；如果是用户消息，纯文本显示 -->
          <MarkdownRenderer v-if="msg.role === 'assistant'" :content="msg.content" />
          <div v-else class="user-content">{{ msg.content }}</div>
          <span class="time">{{ formatTime(msg.timestamp) }}</span>
        </div>
      </div>
      
      <!-- 加载指示器（AI正在输入） -->
      <div v-if="loading" class="message-item ai-message">
        <div class="avatar">
          <el-avatar :size="40" style="background-color: #87d068;" icon="Monitor" />
        </div>
        <div class="bubble typing">
          <span class="dot"></span>
          <span class="dot"></span>
          <span class="dot"></span>
        </div>
      </div>
    </div>

    <div class="input-area">
      <el-input
        v-model="currentQuestion"
        type="textarea"
        :rows="2"
        placeholder="输入您的问题..."
        @keydown.enter.prevent="submitQuestion"
        :disabled="loading"
      />
      <el-button type="primary" @click="submitQuestion" :loading="loading">
        发送
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { askQuestion } from '@/api/askAi'
import MarkdownRenderer from '@/components/MarkdownRenderer.vue'
import { useChatStore } from '@/stores/askChatStore'  // 引入 store
import dayjs from 'dayjs'  // 可选，用于格式化时间
import { UserFilled, Monitor} from '@element-plus/icons-vue'

const chatStore = useChatStore()  // 获取 store 实例
const currentQuestion = ref('')
const loading = ref(false)
const messageListRef = ref(null)

// 直接从 store 获取 messages
const messages = chatStore.messages

// 自动滚动到底部
const scrollToBottom = () => {
  nextTick(() => {
    if (messageListRef.value) {
      messageListRef.value.scrollTop = messageListRef.value.scrollHeight
    }
  })
}

// 监听 messages 变化，滚动到底部
watch(messages, scrollToBottom, { deep: true, immediate: true })

const formatTime = (timestamp) => {
  const date = new Date(timestamp)
  return `${date.getHours().toString().padStart(2, '0')}:${date.getMinutes().toString().padStart(2, '0')}`
}

const submitQuestion = async () => {
  if (!currentQuestion.value.trim() || loading.value) return

  const userMessage = {
    role: 'user',
    content: currentQuestion.value,
    timestamp: Date.now()
  }
  // 使用 store 的 action 添加消息
  chatStore.addMessage(userMessage)
  currentQuestion.value = ''
  loading.value = true

  try {
    const history = messages.map(msg => ({
      role: msg.role,
      content: msg.content
    }))

    const res = await askQuestion(history)
    if (res.code === 1) {
      chatStore.addMessage({
        role: 'assistant',
        content: res.data.answer,
        timestamp: Date.now()
      })
    } else {
      throw new Error(res.msg || '未知错误')
    }
  } catch (error) {
    console.error('提问失败:', error)
    ElMessage.error(error.message || '获取回答失败，请稍后重试')
    // 可选：移除最后一条用户消息
    // chatStore.messages.pop()
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.chat-container {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 120px); /* 根据实际布局调整 */
  max-width: 900px;
  margin: 0 auto;
  border: 1px solid #e4e7ed;
  border-radius: 12px;
  overflow: hidden;
  background-color: #f9fafc;
}

.chat-header {
  padding: 1px 20px;
  background-color: #fff;
  border-bottom: 1px solid #e4e7ed;
  font-weight: 600;
}

.message-list {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

.message-item {
  display: flex;
  margin-bottom: 20px;
}

.user-message {
  flex-direction: row-reverse;
}

.avatar {
  margin: 0 12px;
  flex-shrink: 0;
}

.avatar img {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  object-fit: cover;
}

.bubble {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 18px;
  background-color: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  word-wrap: break-word;
  position: relative;
}

.user-message .bubble {
  background-color: #d9f0ff;
  border-bottom-right-radius: 4px;
}

.ai-message .bubble {
  background-color: #fff;
  border-bottom-left-radius: 4px;
}

.user-content {
  white-space: pre-wrap;
}

.time {
  font-size: 12px;
  color: #999;
  margin-top: 4px;
  display: block;
  text-align: right;
}

/* 正在输入动画 */
.typing {
  display: flex;
  align-items: center;
  gap: 4px;
}

.dot {
  width: 8px;
  height: 8px;
  background-color: #aaa;
  border-radius: 50%;
  animation: typing 1.4s infinite;
}

.dot:nth-child(2) {
  animation-delay: 0.2s;
}

.dot:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%, 60%, 100% {
    opacity: 0.3;
    transform: translateY(0);
  }
  30% {
    opacity: 1;
    transform: translateY(-4px);
  }
}

.input-area {
  display: flex;
  padding: 16px 20px;
  background-color: #fff;
  border-top: 1px solid #e4e7ed;
  gap: 12px;
}

.input-area .el-input {
  flex: 1;
}
</style>