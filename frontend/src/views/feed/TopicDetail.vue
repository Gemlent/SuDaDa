<template>
  <div class="topic-detail">
    <!-- 返回按钮和操作按钮 -->
    <div class="back-nav">
      <div class="nav-left">
        <button class="back-btn" @click="goBack">← 返回话题页面</button>
      </div>
      <div v-if="isCreator" class="nav-right">
        <button class="action-btn edit-btn" @click="openEditModal">✏️ 编辑</button>
        <button class="action-btn delete-btn" @click="confirmDelete">🗑️ 删除</button>
      </div>
    </div>

    <!-- 话题详情卡片 -->
    <div class="topic-card">
      <!-- 话题头部 -->
      <div class="topic-header">
        <div class="topic-title-section">
          <h1 class="topic-title">{{ topic.title }}</h1>
          <div class="topic-type">📌 话题</div>
        </div>
        
        <div class="topic-meta">
          <span class="topic-creator">
            <span class="creator-avatar">👤</span>
            <span class="creator-name">{{ topic.authorName || '匿名用户' }}</span>
          </span>
          <span class="topic-time">创建于 {{ formatTime(topic.createTime) }}</span>
        </div>
      </div>

      <!-- 话题描述 -->
      <div class="topic-description">
        <div class="description-label">话题描述</div>
        <div class="description-content">{{ topic.summary || '暂无描述' }}</div>
      </div>

      <!-- 话题统计 -->
      <div class="topic-stats">
        <div class="stats-grid">
          <div class="stat-box">
            <div class="stat-icon">👁️</div>
            <div class="stat-number">{{ topic.viewCount || 0 }}</div>
            <div class="stat-label">浏览</div>
          </div>
          <div class="stat-box" @click="toggleLike">
            <div class="stat-icon">👍</div>
            <div class="stat-number">{{ topic.likeCount || 0 }}</div>
            <div class="stat-label">点赞</div>
            <div v-if="isLiked" class="stat-hint">已赞</div>
          </div>
          <div class="stat-box" @click="toggleFollow">
            <div class="stat-icon">👥</div>
            <div class="stat-number">{{ topic.followCount || 0 }}</div>
            <div class="stat-label">关注</div>
            <div v-if="isFollowed" class="stat-hint">已关注</div>
          </div>
          <div class="stat-box">
            <div class="stat-icon">📝</div>
            <div class="stat-number">{{ topic.postCount || 0 }}</div>
            <div class="stat-label">帖子</div>
          </div>
        </div>
      </div>

      <!-- 话题操作 -->
      <div class="topic-actions">
        <button 
          class="action-btn primary-btn"
          :class="{ 'active': isFollowed }"
          @click="toggleFollow"
        >
          <span v-if="isFollowed">👥 已关注</span>
          <span v-else>👥 关注话题</span>
        </button>
        <button 
          class="action-btn secondary-btn"
          :class="{ 'active': isLiked }"
          @click="toggleLike"
        >
          <span v-if="isLiked">👍 已点赞</span>
          <span v-else>👍 点赞</span>
        </button>
        <button class="action-btn tertiary-btn" @click="createPostInTopic">
          📝 发布帖子
        </button>
      </div>
    </div>

    <!-- 帖子列表区域 -->
    <div class="posts-section">
      <div class="section-header">
        <h2>相关帖子 ({{ posts.length }})</h2>
        <div class="section-actions">
          <select v-model="postSort" @change="fetchPosts" class="sort-select">
            <option value="time">按时间排序</option>
            <option value="hot">按热度排序</option>
          </select>
        </div>
      </div>

      <!-- 帖子列表 -->
      <div v-if="posts.length > 0" class="posts-list">
        <div v-for="post in posts" :key="post.id" class="post-item" @click="goToPostDetail(post.id)">
          <h3 class="post-item-title">{{ post.title || '暂无标题'}}</h3>
          <p class="post-item-summary">{{ post.summary || '暂无摘要' }}</p>
          
          <!-- 标签 -->
          <div v-if="post.tags && post.tags.length > 0" class="post-item-tags">
            <span 
              v-for="tag in getTagsArray(post.tags)" 
              :key="tag"
              class="tag"
              @click.stop="searchByTag(tag)"
            >
              {{ tag }}
            </span>
          </div>
          
          <!-- 帖子元信息 -->
          <div class="post-item-meta">
            <div class="post-item-meta-one">
              <span class="post-item-author">{{ post.authorName || '匿名用户' }}</span>
              <span class="post-item-time">{{ formatTime(post.createTime) }}</span>              
            </div>
            <div class="post-item-stats">
              <span class="stat">👁️ {{ post.viewCount || 0 }}</span>
              <span class="stat">👍 {{ post.likeCount || 0 }}</span>
              <span class="stat">⭐ {{ post.collectCount || 0 }}</span>
              <span class="stat">💬 {{ post.commentCount || 0 }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-else class="no-posts">
        <div class="empty-state">
          <div class="empty-icon">📝</div>
          <h3>暂无帖子</h3>
          <p>这个话题还没有帖子，快来发布第一个帖子吧！</p>
          <button class="create-post-btn" @click="createPostInTopic">
            创建帖子
          </button>
        </div>
      </div>
    </div>

    <!-- 编辑话题模态框 -->
    <div v-if="showEditModal" class="modal">
      <div class="modal-content">
        <h3>编辑话题</h3>
        
        <!-- 编辑表单 -->
        <div class="edit-form">
          <input v-model="editForm.title" placeholder="请输入话题标题" class="form-input">
          <textarea v-model="editForm.summary" placeholder="请输入话题描述" rows="5" class="form-textarea"></textarea>
        </div>
        
        <!-- 提交按钮 -->
        <div class="modal-actions">
          <button class="submit-btn" @click="submitEdit" :disabled="!isEditFormValid">保存修改</button>
          <button class="cancel-btn" @click="showEditModal = false">取消</button>
        </div>
      </div>
    </div>

    <!-- 删除确认模态框 -->
    <div v-if="showDeleteModal" class="modal">
      <div class="modal-content delete-modal">
        <h3>确认删除</h3>
        <p>确定要删除这个话题吗？此操作将永久删除该话题及其所有相关数据（关注、包含的帖子等）。</p>
        <div class="delete-actions">
          <button class="confirm-delete-btn" @click="handleDelete">确认删除</button>
          <button class="cancel-delete-btn" @click="showDeleteModal = false">取消</button>
        </div>
      </div>
    </div>

    <!-- 发布帖子弹窗 -->
    <div v-if="showCreateModal" class="modal">
    <div class="modal-content">
      <h3>在 {{ topic.title }} 中发布帖子</h3>
      
      <div class="create-form">
        <input v-model="newPost.title" placeholder="请输入帖子标题" class="form-input">
        <textarea v-model="newPost.summary" placeholder="请输入帖子摘要（描述）" rows="3" class="form-textarea"></textarea>
        <textarea v-model="newPost.content" placeholder="请输入帖子内容" rows="5" class="form-textarea"></textarea>
        
        <!-- 标签选择器 -->
        <div class="tags-section">
          <label class="section-label">标签（可选）</label>
          
          <!-- 热门标签推荐 -->
          <div v-if="hotTags.length > 0" class="suggested-tags">
            <span class="suggested-label">推荐标签：</span>
            <span 
              v-for="tag in hotTags" 
              :key="tag"
              :class="['suggested-tag', newPost.tagsArray.includes(tag) && 'selected']"
              @click="toggleSuggestedTag(tag)"
            >
              {{ tag }}
            </span>
          </div>
          
          <!-- 自定义标签输入 -->
          <div class="custom-tags-input">
            <input 
              type="text" 
              v-model="tagInput" 
              @keydown.enter.prevent="addCustomTag"
              @keydown.188.prevent="addCustomTag"
              placeholder="输入标签，按回车或逗号添加" 
              class="tag-input"
            >
            <button @click="addCustomTag" class="add-tag-btn">添加</button>
          </div>
          
          <!-- 已选标签展示 -->
          <div v-if="newPost.tagsArray.length > 0" class="selected-tags">
            <span class="selected-label">已选标签：</span>
            <span 
              v-for="(tag, index) in newPost.tagsArray" 
              :key="index"
              class="selected-tag"
            >
              {{ tag }}
              <span @click="removeTag(index)" class="remove-tag">×</span>
            </span>
          </div>
        </div>
      </div>
      
      <!-- 提交按钮 -->
      <div class="modal-actions">
        <button class="submit-btn" @click="submitNewPost" :disabled="!isFormValid">发布</button>
        <button class="cancel-btn" @click="showCreateModal = false">取消</button>
      </div>
    </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, reactive } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { 
  getTopicDetail, 
  updateLike, 
  updateFollow,
  getTopicPosts,
  getInteractionState,
  createPost,
  getHotTags,
  updateTopic,  // 新增：更新话题
  deleteTopic   // 新增：删除话题
} from '@/api/feed'
import { useUserStore } from '@/stores/userStore'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

// 原有数据保持不变
const topic = ref({})
const posts = ref([])
const postSort = ref('time')
const loading = ref(false)
const errorMessage = ref('')
const showCreateModal = ref(false)
const hotTags = ref([])
const tagInput = ref('')
const newPost = reactive({
  title: '',
  content: '',
  summary: '',
  tags: '',
  tagsArray: []
})

// 新增：编辑和删除相关数据
const showEditModal = ref(false)
const showDeleteModal = ref(false)

// 编辑表单
const editForm = reactive({
  title: '',
  summary: ''
})

// 计算属性
const userId = computed(() => userStore.userId)
const userName = computed(() => userStore.user?.name || userStore.user?.username || '匿名用户')
const isLiked = ref(false)
const isFollowed = ref(false)

// 判断是否是创建者
const isCreator = computed(() => {
  if (!userId.value || !topic.value.userId) return false
  return parseInt(userId.value) === parseInt(topic.value.userId)
})

// 编辑表单验证
const isEditFormValid = computed(() => {
  if (!editForm.title.trim()) return false
  return true
})


  // 计算属性：表单验证
  const isFormValid = computed(() => {
    if (!newPost.title.trim()) return false
    if (!newPost.content.trim()) return false
    return true
  })

// 获取话题详情（修改）
async function fetchTopicDetail() {
  loading.value = true
  try {
    console.log('Fetching topic detail for ID:', route.params.id)
    const response = await getTopicDetail(route.params.id)
    console.log('Topic detail response:', response)
    
    if (response.code === 1) {
      topic.value = response.data
      console.log('Topic data loaded:', topic.value)
      
      // 填充编辑表单（如果用户是创建者）
      if (isCreator.value) {
        editForm.title = topic.value.title || ''
        editForm.summary = topic.value.summary || ''
      }
      
      // 从话题数据中获取互动状态
      isLiked.value = response.data.isLiked || false
      isFollowed.value = response.data.isFollowed || false
      
      console.log('话题互动状态:', {
        isLiked: isLiked.value,
        isFollowed: isFollowed.value
      })
      
      // 获取帖子列表
      await fetchPosts()
    } else {
      errorMessage.value = response.msg || '获取话题详情失败'
      console.error('Failed to fetch topic detail:', errorMessage.value)
    }
  } catch (error) {
    console.error('获取话题详情失败:', error)
    errorMessage.value = '获取话题详情失败，请稍后重试'
  } finally {
    loading.value = false
  }
}

// 打开编辑模态框
function openEditModal() {
  if (!isCreator.value) {
    alert('只有创建者可以编辑话题')
    return
  }
  
  // 确保编辑表单数据是最新的
  editForm.title = topic.value.title || ''
  editForm.summary = topic.value.summary || ''
  
  showEditModal.value = true
}

// 提交编辑
async function submitEdit() {
  if (!isEditFormValid.value) return
  
  try {
    const updateData = {
      title: editForm.title.trim(),
      summary: editForm.summary.trim()
    }
    
    console.log('更新话题数据:', updateData)
    
    const response = await updateTopic(topic.value.id, updateData)
    console.log('更新话题响应:', response)
    
    if (response.code === 1) {
      showEditModal.value = false
      alert('话题更新成功！')
      
      // 重新获取话题详情以更新显示
      await fetchTopicDetail()
    } else {
      alert('更新失败：' + (response.msg || '未知错误'))
    }
  } catch (error) {
    console.error('更新失败:', error)
    alert('更新失败：' + (error.message || '未知错误'))
  }
}

// 确认删除
function confirmDelete() {
  if (!isCreator.value) {
    alert('只有创建者可以删除话题')
    return
  }
  
  showDeleteModal.value = true
}

// 处理删除
async function handleDelete() {
  try {
    const response = await deleteTopic(topic.value.id)
    console.log('删除话题响应:', response)
    
    if (response.code === 1) {
      alert('话题删除成功！')
      
      // 返回首页的话题标签页
      router.push({
        path: '/home',
        query: { tab: 'topic' }
      })
    } else {
      alert('删除失败：' + (response.msg || '未知错误'))
    }
  } catch (error) {
    console.error('删除失败:', error)
    alert('删除失败：' + (error.message || '未知错误'))
  } finally {
    showDeleteModal.value = false
  }
}


  // 修改获取帖子列表的方法
  async function fetchPosts() {
    try {
      const response = await getTopicPosts(topic.value.id, {
        page: 1,
        size: 10,
        sort: postSort.value
      })
      
      console.log('话题帖子列表响应:', response)
      
      if (response.code === 1) {
        posts.value = response.data.list || []
        console.log('话题帖子列表:', posts.value)
      }
    } catch (error) {
      console.error('获取帖子列表失败:', error)
    }
  }

  // 获取热门标签
  async function fetchHotTags() {
    try {
      const response = await getHotTags()
      if (response.code === 1) {
        hotTags.value = response.data || []
      }
    } catch (error) {
      console.error('获取热门标签失败:', error)
    }
  }

  // 创建帖子（在话题中）
  function createPostInTopic() {
    if (!userId.value) {
      alert('请先登录')
      return
    }
    
    // 重置表单
    newPost.title = ''
    newPost.content = ''
    newPost.summary = ''
    newPost.tags = ''
    newPost.tagsArray = []
    tagInput.value = ''
    
    showCreateModal.value = true
    
    // 获取热门标签
    fetchHotTags()
  }

  // 添加自定义标签
  function addCustomTag() {
    const tag = tagInput.value.trim()
    if (tag && !newPost.tagsArray.includes(tag)) {
      newPost.tagsArray.push(tag)
      tagInput.value = ''
    }
  }

  // 切换推荐标签
  function toggleSuggestedTag(tag) {
    const index = newPost.tagsArray.indexOf(tag)
    if (index > -1) {
      newPost.tagsArray.splice(index, 1)
    } else {
      newPost.tagsArray.push(tag)
    }
  }

  // 移除标签
  function removeTag(index) {
    newPost.tagsArray.splice(index, 1)
  }

  // 提交新帖子
  async function submitNewPost() {
    if (!isFormValid.value) return
    
    try {
      // 处理标签
      newPost.tags = newPost.tagsArray.join(',')
      
      const requestData = {
        title: newPost.title,
        content: newPost.content,
        summary: newPost.summary.trim() || newPost.title,
        tags: newPost.tags,
        userId: userId.value,
        authorName: userName.value,
        topicId: topic.value.id  // 确保传递话题ID
      }
      
      console.log('提交帖子数据:', requestData)
      console.log('话题ID:', topic.value.id)
      
      const response = await createPost(requestData)
      
      console.log('创建帖子响应:', response)
      
      if (response.code === 1) {
        showCreateModal.value = false
        // 显示成功消息
        alert('帖子发布成功！')
        // 重新获取帖子列表
        await fetchPosts()
        // 更新话题的帖子计数
        topic.value.postCount = (topic.value.postCount || 0) + 1
      } else {
        alert('发布失败：' + (response.msg || '未知错误'))
      }
    } catch (error) {
      console.error('发布失败:', error)
      alert('发布失败：' + (error.message || '未知错误'))
    }
  }

// 新增：获取互动状态
async function fetchInteractionState() {
  if (!userId.value) return
  
  try {
    const response = await getInteractionState(2, topic.value.id)  // entity_type = 2 表示话题
    if (response.code === 1) {
      isLiked.value = response.data.is_liked || false
      isFollowed.value = response.data.is_followed || false
    }
  } catch (error) {
    console.error('获取互动状态失败:', error)
  }
}


// 点赞/取消点赞
async function toggleLike() {
  if (!userId.value) {
    alert('请先登录')
    return
  }
  
  try {
    const response = await updateLike({
      userId: userId.value,
      entityType: 2, // 话题
      entityId: topic.value.id
    })
    
    if (response.code === 1) {
      isLiked.value = !isLiked.value
      topic.value.likeCount = isLiked.value 
        ? (topic.value.likeCount || 0) + 1
        : Math.max(0, (topic.value.likeCount || 0) - 1)
    }
  } catch (error) {
    console.error('点赞操作失败:', error)
  }
}

// 关注/取消关注
async function toggleFollow() {
  if (!userId.value) {
    alert('请先登录')
    return
  }
  
  try {
    const response = await updateFollow({
      userId: userId.value,
      entityId: topic.value.id
    })
    
    if (response.code === 1) {
      isFollowed.value = !isFollowed.value
      topic.value.followCount = isFollowed.value
        ? (topic.value.followCount || 0) + 1
        : Math.max(0, (topic.value.followCount || 0) - 1)
    }
  } catch (error) {
    console.error('关注操作失败:', error)
  }
}

// 跳转到帖子详情
function goToPostDetail(postId) {
  router.push({
    path: `/post/${postId}`,
    query: { 
      from: 'topic',  // 标记来源是话题页面
      topicId: topic.value.id  // 传递话题ID
    }
  })
}

// 按标签搜索
function searchByTag(tag) {
    // 跳转到首页并传递搜索参数
    router.push({
      path: '/home',
      query: {
        searchKeyword: tag,
        searchScope: 'tags',
        searchFilters: JSON.stringify({ tags: true, title: true })
      }
    })
  }

// 格式化时间
function formatTime(time) {
  if (!time) return '未知时间'
  const now = new Date()
  const publishTime = new Date(time)
  const diff = now - publishTime
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  if (days === 0) return '今天'
  if (days === 1) return '昨天'
  if (days < 7) return `${days}天前`
  return publishTime.toLocaleDateString()
}

// 处理标签字符串
function getTagsArray(tagsString) {
  if (!tagsString) return []
  return tagsString.split(',').map(tag => tag.trim()).filter(tag => tag)
}

// 返回首页
function goBack() {
  router.push({
    path: '/home'
  })  
}

onMounted(() => {
  console.log('TopicDetail mounted, topic ID:', route.params.id)
  fetchTopicDetail()
})
</script>

<style scoped>
.topic-detail {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

/* 返回导航 */
/* 导航栏样式（与PostDetail.vue相同） */
.back-nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.nav-left, .nav-right {
  display: flex;
  gap: 10px;
}

.action-btn {
  padding: 8px 16px;
  border: 1px solid #ddd;
  border-radius: 4px;
  background: white;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s ease;
}

.edit-btn {
  color: #1e80ff;
  border-color: #1e80ff;
}

.edit-btn:hover {
  background: #1e80ff;
  color: white;
}

.delete-btn {
  color: #dc3545;
  border-color: #dc3545;
}

.delete-btn:hover {
  background: #dc3545;
  color: white;
}

/* 编辑表单样式 */
.edit-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.form-input, .form-textarea {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
  box-sizing: border-box;
}

.form-input:focus, .form-textarea:focus {
  outline: none;
  border-color: #1e80ff;
  box-shadow: 0 0 0 2px rgba(30, 128, 255, 0.2);
}

/* 删除确认模态框样式（与PostDetail.vue相同） */
.delete-modal {
  text-align: center;
}

.delete-modal p {
  margin: 20px 0;
  color: #666;
  line-height: 1.5;
}

.delete-actions {
  display: flex;
  justify-content: center;
  gap: 15px;
  margin-top: 20px;
}

.confirm-delete-btn {
  padding: 10px 20px;
  background: #dc3545;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: background 0.3s ease;
}

.confirm-delete-btn:hover {
  background: #c82333;
}

.cancel-delete-btn {
  padding: 10px 20px;
  background: #6c757d;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: background 0.3s ease;
}

.cancel-delete-btn:hover {
  background: #5a6268;
}

/* 模态框样式（与原有一致） */
.modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background: #fff;
  padding: 24px;
  border-radius: 12px;
  width: 600px;
  max-width: 90%;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-content h3 {
  margin-top: 0;
  margin-bottom: 20px;
  text-align: center;
  color: #333;
}

.modal-actions {
  display: flex;
  justify-content: center;
  gap: 15px;
  margin-top: 20px;
}

.submit-btn, .cancel-btn {
  padding: 10px 20px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s ease;
}

.submit-btn {
  background: linear-gradient(135deg, #1e80ff, #667eea);
  color: white;
  box-shadow: 0 2px 5px rgba(30, 128, 255, 0.3);
}

.submit-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 10px rgba(30, 128, 255, 0.4);
}

.submit-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.cancel-btn {
  background: #f5f5f5;
  color: #666;
  border: 1px solid #ddd;
}

.cancel-btn:hover {
  background: #e0e0e0;
  transform: translateY(-2px);
}

.back-btn {
  padding: 8px 16px;
  background: #f5f5f5;
  border: 1px solid #ddd;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s ease;
}

.back-btn:hover {
  background: #e9ecef;
}

/* 话题卡片 */
.topic-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  padding: 32px;
  margin-bottom: 30px;
}

/* 话题头部 */
.topic-header {
  margin-bottom: 24px;
}

.topic-title-section {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 16px;
}

.topic-title {
  font-size: 28px;
  font-weight: 700;
  color: #1a1a1a;
  margin: 0;
  flex: 1;
  line-height: 1.3;
}

.topic-type {
  background: linear-gradient(135deg, #ffa116, #ff7a00);
  color: white;
  padding: 6px 16px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
  margin-left: 16px;
}

.topic-meta {
  display: flex;
  align-items: center;
  gap: 24px;
  font-size: 14px;
  color: #666;
}

.topic-creator {
  display: flex;
  align-items: center;
  gap: 8px;
}

.creator-avatar {
  font-size: 16px;
}

.creator-name {
  font-weight: 500;
  color: #1a1a1a;
}

/* 话题描述 */
.topic-description {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 32px;
  border-left: 4px solid #ffa116;
}

.description-label {
  font-size: 14px;
  font-weight: 600;
  color: #666;
  margin-bottom: 12px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.description-content {
  font-size: 16px;
  line-height: 1.8;
  color: #333;
}

/* 话题统计 */
.topic-stats {
  margin-bottom: 32px;
  padding: 24px 0;
  border-top: 1px solid #eee;
  border-bottom: 1px solid #eee;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.stat-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
}

.stat-box:hover {
  background: #e9ecef;
  transform: translateY(-2px);
}

.stat-icon {
  font-size: 24px;
  margin-bottom: 8px;
}

.stat-number {
  font-size: 24px;
  font-weight: 700;
  color: #1a1a1a;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 12px;
  color: #666;
}

.stat-hint {
  position: absolute;
  top: 8px;
  right: 8px;
  font-size: 10px;
  color: #1e80ff;
  font-weight: 600;
}

/* 话题操作按钮 */
.topic-actions {
  display: flex;
  gap: 12px;
}

.action-btn {
  flex: 1;
  padding: 14px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.primary-btn {
  background: linear-gradient(135deg, #ffa116, #ff7a00);
  color: white;
}

.primary-btn:hover {
  background: linear-gradient(135deg, #ff8c00, #ff6a00);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(255, 122, 0, 0.3);
}

.primary-btn.active {
  background: linear-gradient(135deg, #666, #444);
}

.secondary-btn {
  background: #f8f9fa;
  color: #666;
  border: 2px solid #e9ecef;
}

.secondary-btn:hover {
  background: #e9ecef;
  border-color: #dee2e6;
}

.secondary-btn.active {
  background: #1e80ff;
  border-color: #1e80ff;
  color: white;
}

.tertiary-btn {
  background: #1e80ff;
  color: white;
}

.tertiary-btn:hover {
  background: #0d6efd;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(30, 128, 255, 0.3);
}

/* 帖子列表区域 */
.posts-section {
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  padding: 24px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.section-header h2 {
  font-size: 20px;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0;
}

.sort-select {
  padding: 8px 16px;
  border: 2px solid #e9ecef;
  border-radius: 6px;
  background: white;
  color: #666;
  font-size: 14px;
  cursor: pointer;
  transition: border-color 0.3s ease;
}

.sort-select:focus {
  outline: none;
  border-color: #1e80ff;
}

/* 帖子列表 */
.posts-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.post-item {
  background: #f8f9fa;
  border-radius: 8px;
  overflow: hidden;
  transition: all 0.3s ease;
  border: 1px solid #eee;
  padding: 10px;
}

.post-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.1);
  cursor: pointer;
}

.post-content {
  padding: 20px;
}

.post-item-title {
  font-size: 18px;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0 0 12px 0;
  line-height: 1.4;
}

.post-item-summary {
  font-size: 14px;
  line-height: 1.6;
  color: #666;
  margin-bottom: 16px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp:2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.post-item-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 16px;
}

.post-item-tags .tag {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 16px;
  background-color: #e9edef;
}

.post-item-tags .tag:hover{
  background: #1e80ff;
  /* 圆角 */
  border-radius: 16px;
}

.post-item-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: #666;
}

.post-item-meta-one{
  display: flex;
  gap: 10px;
}

.post-item-author {
  font-weight: 500;
  color: #1a1a1a;
}

.post-item-time {
  font-size: 11px;
}

.post-item-stats {
  display: flex;
  gap: 12px;
}

.post-item-stats .stat {
  display: flex;
  align-items: center;
  gap: 4px;
}

/* 空状态 */
.no-posts {
  padding: 60px 20px;
  text-align: center;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 8px;
}

.empty-state h3 {
  font-size: 20px;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0;
}

.empty-state p {
  font-size: 14px;
  color: #666;
  margin: 0;
  max-width: 400px;
  line-height: 1.6;
}

.create-post-btn {
  margin-top: 16px;
  padding: 12px 32px;
  background: linear-gradient(135deg, #1e80ff, #667eea);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.create-post-btn:hover {
  background: linear-gradient(135deg, #0d6efd, #5a67d8);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(30, 128, 255, 0.3);
}

/* 加载状态 */
.loading {
  text-align: center;
  padding: 40px;
  color: #666;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .topic-detail {
    padding: 12px;
  }
  
  .topic-card {
    padding: 20px;
  }
  
  .topic-title-section {
    flex-direction: column;
    gap: 12px;
  }
  
  .topic-type {
    align-self: flex-start;
    margin-left: 0;
  }
  
  .topic-meta {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .topic-actions {
    flex-direction: column;
  }
  
  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
  
  .post-item-meta {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }
  
  .post-item-stats {
    width: 100%;
    justify-content: space-between;
  }
}

/* 添加模态框样式（与Home.vue中的相同） */
.modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background: #fff;
  padding: 24px;
  border-radius: 12px;
  width: 600px;
  max-width: 90%;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-content h3 {
  margin-top: 0;
  margin-bottom: 20px;
  text-align: center;
  color: #333;
}

/* 表单样式 */
.create-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.form-input, .form-textarea {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
  box-sizing: border-box;
}

.form-input:focus, .form-textarea:focus {
  outline: none;
  border-color: #1e80ff;
  box-shadow: 0 0 0 2px rgba(30, 128, 255, 0.2);
}

/* 标签部分样式 */
.tags-section {
  border: 1px solid #eee;
  border-radius: 6px;
  padding: 16px;
  background: #fafafa;
}

.section-label {
  display: block;
  margin-bottom: 12px;
  font-weight: 500;
  color: #333;
}

.suggested-tags {
  margin-bottom: 12px;
}

.suggested-label {
  font-size: 12px;
  color: #666;
  margin-right: 8px;
}

.suggested-tag {
  display: inline-block;
  padding: 4px 8px;
  margin: 2px 4px 2px 0;
  background: #e9ecef;
  color: #495057;
  border-radius: 12px;
  font-size: 11px;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid transparent;
}

.suggested-tag:hover, .suggested-tag.selected {
  background: #1e80ff;
  color: white;
}

.custom-tags-input {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}

.tag-input {
  flex: 1;
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 12px;
}

.add-tag-btn {
  padding: 8px 16px;
  background: #28a745;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
}

.add-tag-btn:hover {
  background: #218838;
}

.selected-tags {
  margin-top: 8px;
}

.selected-label {
  font-size: 12px;
  color: #666;
  margin-right: 8px;
}

.selected-tag {
  display: inline-block;
  padding: 4px 8px;
  margin: 2px 4px 2px 0;
  background: #1e80ff;
  color: white;
  border-radius: 12px;
  font-size: 11px;
  position: relative;
}

.remove-tag {
  margin-left: 4px;
  cursor: pointer;
  font-weight: bold;
}

.remove-tag:hover {
  color: #ff6b6b;
}

.modal-actions {
  display: flex;
  justify-content: center;
  gap: 15px;
  margin-top: 20px;
}

.submit-btn, .cancel-btn {
  padding: 10px 20px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s ease;
}

.submit-btn {
  background: linear-gradient(135deg, #1e80ff, #667eea);
  color: white;
  box-shadow: 0 2px 5px rgba(30, 128, 255, 0.3);
}

.submit-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 10px rgba(30, 128, 255, 0.4);
}

.submit-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.cancel-btn {
  background: #f5f5f5;
  color: #666;
  border: 1px solid #ddd;
}

.cancel-btn:hover {
  background: #e0e0e0;
  transform: translateY(-2px);
}
</style>