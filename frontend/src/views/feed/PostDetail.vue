<template>
  <div class="post-detail">
    <!-- 返回按钮和操作按钮 -->
    <div class="back-nav">
      <div class="nav-left">
        <button class="back-btn" @click="goBack">{{ backButtonText }}</button>
      </div>
      <div v-if="isCreator" class="nav-right">
        <button class="action-btn edit-btn" @click="openEditModal">✏️ 编辑</button>
        <button class="action-btn delete-btn" @click="confirmDelete">🗑️ 删除</button>
      </div>
    </div>

    <!-- 帖子详情卡片 -->
    <div class="post-card">
      <!-- 帖子头部 -->
      <div class="post-header">
        <h1 class="post-title">{{ post.title }}</h1>
        <div class="post-meta">
          <span class="post-author">
            <span class="author-avatar">👤</span>
            <span class="author-name">{{ post.authorName || '匿名用户' }}</span>
          </span>
          <span class="post-time">{{ formatTime(post.createTime) }}</span>
          <span class="post-type">📝 帖子</span>
        </div>
      </div>

      <!-- 标签区域 -->
      <div v-if="post.tags && post.tags.length > 0" class="post-tags">
        <span 
          v-for="tag in getTagsArray(post.tags)" 
          :key="tag"
          class="tag"
          @click="searchByTag(tag)"
        >
          {{ tag }}
        </span>
      </div>

      <!-- 帖子摘要 -->
      <div v-if="post.summary" class="post-summary">
        <h3>摘要</h3>
        <p>{{ post.summary }}</p>
      </div>

      <!-- 帖子内容 -->
      <div class="post-content">
        <div class="content-body" v-html="formatContent(post.content)"></div>
      </div>

      <!-- 互动统计 -->
      <div class="post-stats">
        <div class="stat-item">
          <span class="stat-icon">👁️</span>
          <span class="stat-count">{{ post.viewCount || 0 }}</span>
          <span class="stat-label">浏览</span>
        </div>
        
        <!-- 点赞 -->
        <div class="stat-item" @click="toggleLike">
          <span class="stat-icon" :class="{ 'liked': isLiked }">👍</span>
          <span class="stat-count">{{ post.likeCount || 0 }}</span>
          <span class="stat-label">点赞</span>
          <span v-if="isLiked" class="stat-hint liked">已赞</span>
        </div>
        
        <!-- 收藏 -->
        <div class="stat-item" @click="toggleCollect">
          <span class="stat-icon" :class="{ 'collected': isCollected }">⭐</span>
          <span class="stat-count">{{ post.collectCount || 0 }}</span>
          <span class="stat-label">收藏</span>
          <span v-if="isCollected" class="stat-hint collected">已收藏</span>
        </div>
        
        <!-- 评论 -->
        <div class="stat-item" @click="scrollToComments">
          <span class="stat-icon">💬</span>
          <span class="stat-count">{{ post.commentCount || 0 }}</span>
          <span class="stat-label">评论</span>
        </div>
      </div>
      
      <!-- 互动操作按钮 -->
      <div class="post-actions">
        <button 
          class="action-btn" 
          :class="{ 'active': isLiked }"
          @click="toggleLike"
        >
          <span v-if="isLiked">👍 已点赞</span>
          <span v-else>👍 点赞</span>
        </button>
        <button 
          class="action-btn" 
          :class="{ 'active': isCollected }"
          @click="toggleCollect"
        >
          <span v-if="isCollected">⭐ 已收藏</span>
          <span v-else>⭐ 收藏</span>
        </button>
        <button class="action-btn" @click="scrollToComments">
          💬 评论
        </button>
      </div>
    </div>

    <!-- 评论区域 -->
    <div class="comments-section">
      <div class="section-header">
        <h2>评论 ({{ comments.length }})</h2>
      </div>

      <!-- 评论输入 -->
      <div class="comment-input">
        <div class="input-wrapper">
          <textarea 
            v-model="newComment"
            placeholder="写下你的评论..."
            rows="3"
            class="comment-textarea"
          ></textarea>
          <div class="input-actions">
            <button 
              class="submit-btn"
              @click="handleAddComment"
              :disabled="!newComment.trim()"
            >
              发表评论
            </button>
          </div>
        </div>
      </div>

      <!-- 评论列表部分 -->
      <div v-if="comments.length > 0" class="comments-list">
        <div v-for="comment in comments" :key="comment.id" class="comment-item">
          <div class="comment-header">
            <span class="comment-author">{{ getCommentAuthor(comment) }}</span>
            <span class="comment-time">{{ formatTime(comment.createTime) }}</span>
          </div>
          <div class="comment-content">{{ comment.content }}</div>
          <div class="comment-actions">
            <span class="action-like" @click="toggleCommentLike(comment)">
              👍 {{ comment.likeCount || 0 }}
            </span>
            <!-- 删除按钮 - 确保条件正确 -->
            <span 
              v-if="canDeleteComment(comment)"
              class="action-delete"
              @click="handleDeleteComment(comment.id)"
            >
              🗑️ 删除
            </span>
          </div>
        </div>
      </div>

      <!-- 空评论状态 -->
      <div v-else class="no-comments">
        <p>还没有评论，快来发表第一条评论吧！</p>
      </div>
    </div>

    <!-- 编辑帖子模态框 -->
    <div v-if="showEditModal" class="modal">
      <div class="modal-content">
        <h3>编辑帖子</h3>
        
        <!-- 编辑表单 -->
        <div class="edit-form">
          <input v-model="editForm.title" placeholder="请输入帖子标题" class="form-input">
          <textarea v-model="editForm.summary" placeholder="请输入帖子摘要（描述）" rows="3" class="form-textarea"></textarea>
          <textarea v-model="editForm.content" placeholder="请输入帖子内容" rows="5" class="form-textarea"></textarea>
          
          <!-- 标签选择器 -->
          <div class="tags-section">
            <label class="section-label">标签（可选）</label>
            
            <!-- 热门标签推荐 -->
            <div v-if="hotTags.length > 0" class="suggested-tags">
              <span class="suggested-label">推荐标签：</span>
              <span 
                v-for="tag in hotTags" 
                :key="tag"
                :class="['suggested-tag', editForm.tagsArray.includes(tag) && 'selected']"
                @click="toggleEditTag(tag)"
              >
                {{ tag }}
              </span>
            </div>
            
            <!-- 自定义标签输入 -->
            <div class="custom-tags-input">
              <input 
                type="text" 
                v-model="tagInput" 
                @keydown.enter.prevent="addEditTag"
                @keydown.188.prevent="addEditTag"
                placeholder="输入标签，按回车或逗号添加" 
                class="tag-input"
              >
              <button @click="addEditTag" class="add-tag-btn">添加</button>
            </div>
            
            <!-- 已选标签展示 -->
            <div v-if="editForm.tagsArray.length > 0" class="selected-tags">
              <span class="selected-label">已选标签：</span>
              <span 
                v-for="(tag, index) in editForm.tagsArray" 
                :key="index"
                class="selected-tag"
              >
                {{ tag }}
                <span @click="removeEditTag(index)" class="remove-tag">×</span>
              </span>
            </div>
          </div>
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
        <p>确定要删除这个帖子吗？此操作将永久删除该帖子及其所有相关数据（点赞、收藏、评论等）。</p>
        <div class="delete-actions">
          <button class="confirm-delete-btn" @click="handleDelete">确认删除</button>
          <button class="cancel-delete-btn" @click="showDeleteModal = false">取消</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
  import { ref, onMounted, computed, reactive } from 'vue'
  import { useRoute, useRouter } from 'vue-router'
  import { 
    getPostDetail, 
    updateLike, 
    updateCollect, 
    addComment as apiAddComment,
    deleteComment as apiDeleteComment,
    getInteractionState,
    getRelatedPosts,
    getComments,
    updateCommentLike,
    updatePost,  // 新增：更新帖子
    deletePost,  // 新增：删除帖子
    getHotTags   // 新增：获取热门标签
  } from '@/api/feed'
  import { useUserStore } from '@/stores/userStore'

  const route = useRoute()
  const router = useRouter()
  const userStore = useUserStore()

  // 原有数据保持不变
  const post = ref({})
  const comments = ref([])
  const newComment = ref('')
  const loading = ref(false)
  const errorMessage = ref('')
  const isLiked = ref(false)
  const isCollected = ref(false)
  const hotTags = ref([])

  // 新增：编辑和删除相关数据
  const showEditModal = ref(false)
  const showDeleteModal = ref(false)
  const tagInput = ref('')

  // 编辑表单
  const editForm = reactive({
    title: '',
    summary: '',
    content: '',
    tags: '',
    tagsArray: []
  })

  // 计算属性
  const userId = computed(() => userStore.userId)

  // 判断是否是创建者
  const isCreator = computed(() => {
    if (!userId.value || !post.value.userId) return false
    return parseInt(userId.value) === parseInt(post.value.userId)
  })

  // 编辑表单验证
  const isEditFormValid = computed(() => {
    if (!editForm.title.trim()) return false
    if (!editForm.content.trim()) return false
    return true
  })

  // 返回按钮文本（原有逻辑保持不变）
  const backButtonText = computed(() => {
    const fromTopic = route.query.from === 'topic'
    const topicId = route.query.topicId
    
    if (fromTopic && topicId) {
      return '← 返回话题'
    } else {
      return '← 返回首页'
    }
  })

  // 获取帖子详情（修改）
  async function fetchPostDetail() {
    loading.value = true
    try {
      const response = await getPostDetail(route.params.id)
      console.log('帖子详情响应:', response)
      
      if (response.code === 1) {
        post.value = response.data
        console.log('帖子数据:', post.value)
        
        // 填充编辑表单（如果用户是创建者）
        if (isCreator.value) {
          editForm.title = post.value.title || ''
          editForm.summary = post.value.summary || ''
          editForm.content = post.value.content || ''
          editForm.tags = post.value.tags || ''
          editForm.tagsArray = post.value.tags ? post.value.tags.split(',').map(tag => tag.trim()).filter(tag => tag) : []
        }
        
        // 从帖子数据中获取互动状态
        if (response.data.is_liked !== undefined) {
          isLiked.value = response.data.is_liked
        } else if (response.data.isLiked !== undefined) {
          isLiked.value = response.data.isLiked
        }
        
        if (response.data.is_collected !== undefined) {
          isCollected.value = response.data.is_collected
        } else if (response.data.isCollected !== undefined) {
          isCollected.value = response.data.isCollected
        }
        
        console.log('互动状态:', {
          isLiked: isLiked.value,
          isCollected: isCollected.value
        })
        
        // 获取评论
        await fetchComments()
      } else {
        errorMessage.value = response.msg || '获取帖子详情失败'
        console.error('获取帖子详情失败:', errorMessage.value)
      }
    } catch (error) {
      console.error('获取帖子详情失败:', error)
      errorMessage.value = '获取帖子详情失败，请稍后重试'
    } finally {
      loading.value = false
    }
  }

  // 打开编辑模态框
  function openEditModal() {
    if (!isCreator.value) {
      alert('只有创建者可以编辑帖子')
      return
    }
    
    // 确保编辑表单数据是最新的
    editForm.title = post.value.title || ''
    editForm.summary = post.value.summary || ''
    editForm.content = post.value.content || ''
    editForm.tags = post.value.tags || ''
    editForm.tagsArray = post.value.tags ? post.value.tags.split(',').map(tag => tag.trim()).filter(tag => tag) : []
    
    // 获取热门标签
    fetchHotTags()
    
    showEditModal.value = true
  }

  // 添加编辑标签
  function addEditTag() {
    const tag = tagInput.value.trim()
    if (tag && !editForm.tagsArray.includes(tag)) {
      editForm.tagsArray.push(tag)
      tagInput.value = ''
    }
  }

  // 切换编辑标签
  function toggleEditTag(tag) {
    const index = editForm.tagsArray.indexOf(tag)
    if (index > -1) {
      editForm.tagsArray.splice(index, 1)
    } else {
      editForm.tagsArray.push(tag)
    }
  }

  // 移除编辑标签
  function removeEditTag(index) {
    editForm.tagsArray.splice(index, 1)
  }

  // 提交编辑
  async function submitEdit() {
    if (!isEditFormValid.value) return
    
    try {
      // 处理标签
      editForm.tags = editForm.tagsArray.join(',')
      
      const updateData = {
        title: editForm.title.trim(),
        summary: editForm.summary.trim(),
        content: editForm.content.trim(),
        tags: editForm.tags
      }
      
      console.log('更新帖子数据:', updateData)
      
      const response = await updatePost(post.value.id, updateData)
      console.log('更新帖子响应:', response)
      
      if (response.code === 1) {
        showEditModal.value = false
        alert('帖子更新成功！')
        
        // 重新获取帖子详情以更新显示
        await fetchPostDetail()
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
      alert('只有创建者可以删除帖子')
      return
    }
    
    showDeleteModal.value = true
  }

  // 处理删除
  async function handleDelete() {
    try {
      const response = await deletePost(post.value.id)
      console.log('删除帖子响应:', response)
      
      if (response.code === 1) {
        alert('帖子删除成功！')
        
        // 根据来源返回相应的页面
        const fromTopic = route.query.from === 'topic'
        const topicId = route.query.topicId
        
        if (fromTopic && topicId) {
          router.push(`/topic/${topicId}`)
        } else {
          router.push('/home')
        }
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


  // 获取评论列表
  async function fetchComments() {
    // 等待帖子详情加载完成
    if (!post.value.id) {
      console.log('帖子ID未加载，等待...')
      setTimeout(() => {
        if (post.value.id) {
          fetchComments()
        }
      }, 100)
      return
    }
    
    try {
      console.log('获取帖子评论，帖子ID:', post.value.id)
      const response = await getComments(1, post.value.id)
      console.log('评论列表响应:', response)
      
      if (response.code === 1) {
        comments.value = response.data || []
        console.log('评论列表:', comments.value)
      }
    } catch (error) {
      console.error('获取评论失败:', error)
    }
  }
  
  // 获取互动状态
  async function fetchInteractionState() {
    if (!userId.value) {
      console.log('用户未登录，不获取互动状态')
      return
    }
    
    try {
      const response = await getInteractionState(1, post.value.id)
      console.log('互动状态响应:', response)
      
      if (response.code === 1) {
        isLiked.value = response.data.is_liked || response.data.isLiked || false
        isCollected.value = response.data.is_collected || response.data.isCollected || false
        console.log('从互动状态接口获取的状态:', {
          isLiked: isLiked.value,
          isCollected: isCollected.value
        })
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
    
    console.log('当前点赞状态:', isLiked.value)
    
    try {
      const response = await updateLike({
        userId: userId.value,
        entityType: 1,
        entityId: post.value.id
      })
      
      console.log('点赞响应:', response)
      
      if (response.code === 1) {
        isLiked.value = !isLiked.value
        // 更新点赞计数
        if (isLiked.value) {
          post.value.likeCount = (post.value.likeCount || 0) + 1
        } else {
          post.value.likeCount = Math.max(0, (post.value.likeCount || 0) - 1)
        }
        console.log('点赞状态已更新:', isLiked.value)
      } else {
        alert('操作失败: ' + (response.msg || '未知错误'))
      }
    } catch (error) {
      console.error('点赞操作失败:', error)
      alert('操作失败: ' + (error.message || '未知错误'))
    }
  }

  
  // 收藏/取消收藏
  async function toggleCollect() {
    if (!userId.value) {
      alert('请先登录')
      return
    }
    
    console.log('当前收藏状态:', isCollected.value)
    
    try {
      const response = await updateCollect({
        userId: userId.value,
        entityId: post.value.id
      })
      
      console.log('收藏响应:', response)
      
      if (response.code === 1) {
        isCollected.value = !isCollected.value
        // 更新收藏计数
        if (isCollected.value) {
          post.value.collectCount = (post.value.collectCount || 0) + 1
        } else {
          post.value.collectCount = Math.max(0, (post.value.collectCount || 0) - 1)
        }
        console.log('收藏状态已更新:', isCollected.value)
      } else {
        alert('操作失败: ' + (response.msg || '未知错误'))
      }
    } catch (error) {
      console.error('收藏操作失败:', error)
      alert('操作失败: ' + (error.message || '未知错误'))
    }
  }
  
  // 添加评论（重命名为handleAddComment以避免冲突）
  async function handleAddComment() {
    if (!userId.value) {
      alert('请先登录')
      return
    }
    
    if (!newComment.value.trim()) {
      return
    }
    
    try {
      const response = await apiAddComment({
        userId: userId.value,
        entityType: 1,
        entityId: post.value.id,
        content: newComment.value.trim()
      })
      
      if (response.code === 1) {
        // 清空输入框
        newComment.value = ''
        // 重新获取评论列表
        await fetchComments()
        // 更新帖子评论数
        post.value.commentCount = (post.value.commentCount || 0) + 1
      }
    } catch (error) {
      console.error('发表评论失败:', error)
    }
  }
  
  // 评论点赞（需要额外的接口支持）
  async function toggleCommentLike(comment) {
    if (!userId.value) {
      alert('请先登录')
      return
    }
    
    try {
      const response = await updateCommentLike({
        userId: userId.value,
        commentId: comment.id
      })
      
      if (response.code === 1) {
        // 更新本地评论的点赞数
        comment.likeCount = response.data.like_count || 
                          (comment.likeCount || 0) + (comment.isLiked ? -1 : 1)
        
        // 切换点赞状态
        comment.isLiked = !comment.isLiked
      } else {
        alert('操作失败: ' + (response.msg || '未知错误'))
      }
    } catch (error) {
      console.error('评论点赞失败:', error)
      alert('操作失败: ' + (error.message || '未知错误'))
    }
  }

  // 添加获取评论作者的函数
  function getCommentAuthor(comment) {
    // 优先使用 authorName，其次使用 userId
    return comment.authorName || `用户${comment.userId}` || '匿名用户'
  }

  // 修改 canDeleteComment 函数
  function canDeleteComment(comment) {
    if (!userId.value) {
      console.log('用户未登录，不能删除评论')
      return false
    }
    
    const currentUserId = parseInt(userId.value)
    const commentUserId = comment.userId ? parseInt(comment.userId) : null
    const postUserId = post.value.userId ? parseInt(post.value.userId) : null
    
    console.log('检查评论删除权限:', {
      currentUserId,
      commentUserId,
      postUserId,
      comment: comment
    })
    
    // 评论作者可以删除
    if (commentUserId && commentUserId === currentUserId) {
      console.log('权限检查通过：评论作者')
      return true
    }
    
    // 帖子作者可以删除自己帖子下的评论
    if (postUserId && postUserId === currentUserId) {
      console.log('权限检查通过：帖子作者')
      return true
    }
    
    console.log('权限检查失败：无权删除')
    return false
  }

  // 修改 handleDeleteComment 函数，添加调试信息
  async function handleDeleteComment(commentId) {
    if (!confirm('确定要删除这条评论吗？')) {
      return
    }
    
    console.log('开始删除评论，评论ID:', commentId)
    
    try {
      const response = await apiDeleteComment(commentId)
      console.log('删除评论响应:', response)
      
      if (response.code === 1) {
        // 移除本地评论
        comments.value = comments.value.filter(c => c.id !== commentId)
        // 更新帖子评论数
        post.value.commentCount = Math.max(0, (post.value.commentCount || 0) - 1)
        console.log('评论删除成功，更新后的评论数:', post.value.commentCount)
        
        // 显示成功消息
        alert('评论删除成功')
      } else {
        alert('删除失败: ' + (response.msg || '未知错误'))
      }
    } catch (error) {
      console.error('删除评论失败:', error)
      alert('删除失败: ' + (error.message || '未知错误'))
    }
  }

  // 格式化时间
  function formatTime(time) {
    if (!time) return '刚刚'
    try {
      const now = new Date()
      const publishTime = new Date(time)
      
      // 检查日期是否有效
      if (isNaN(publishTime.getTime())) {
        return '刚刚'
      }
      
      const diff = now - publishTime
      const seconds = Math.floor(diff / 1000)
      const minutes = Math.floor(seconds / 60)
      const hours = Math.floor(minutes / 60)
      const days = Math.floor(hours / 24)
      
      if (seconds < 60) return '刚刚'
      if (minutes < 60) return `${minutes}分钟前`
      if (hours < 24) return `${hours}小时前`
      if (days < 7) return `${days}天前`
      
      return publishTime.toLocaleDateString('zh-CN', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      })
    } catch (error) {
      console.error('时间格式化错误:', error)
      return '刚刚'
    }
  }
  
  // 格式化内容（处理换行）
  function formatContent(content) {
    if (!content) return ''
    return content.replace(/\n/g, '<br>')
  }
  
  // 处理标签字符串
  function getTagsArray(tagsString) {
    if (!tagsString) return []
    return tagsString.split(',').map(tag => tag.trim()).filter(tag => tag)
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
  
  // 滚动到评论区域
  function scrollToComments() {
    const commentsSection = document.querySelector('.comments-section')
    if (commentsSection) {
      commentsSection.scrollIntoView({ behavior: 'smooth' })
    }
  }
  
  // 返回按钮逻辑
  function goBack() {
    const fromTopic = route.query.from === 'topic'
    const topicId = route.query.topicId
    
    if (fromTopic && topicId) {
      // 从话题页面来的，返回话题详情页
      router.push(`/topic/${topicId}`)
    } else {
      // 从其他页面来的，返回首页
      router.push('/home')
    }
  }
  
  onMounted(() => {
    fetchPostDetail()
  })
  </script>

<style scoped>

/* 导航栏样式 */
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

/* 删除确认模态框样式 */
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

/* 编辑表单样式（与Home.vue中的创建表单类似） */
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

.post-detail {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

/* 返回导航 */
.back-nav {
  margin-bottom: 20px;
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

/* 帖子卡片 */
.post-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  padding: 32px;
  margin-bottom: 30px;
}

/* 帖子头部 */
.post-header {
  margin-bottom: 24px;
}

.post-title {
  font-size: 28px;
  font-weight: 700;
  color: #1a1a1a;
  margin: 0 0 16px 0;
  line-height: 1.4;
}

.post-meta {
  display: flex;
  align-items: center;
  gap: 20px;
  font-size: 14px;
  color: #666;
}

.post-author {
  display: flex;
  align-items: center;
  gap: 8px;
}

.author-avatar {
  font-size: 16px;
}

.author-name {
  font-weight: 500;
  color: #1a1a1a;
}

.post-type {
  background: #e3f2fd;
  color: #1976d2;
  padding: 4px 12px;
  border-radius: 16px;
  font-size: 12px;
  font-weight: 500;
}

/* 标签区域 */
.post-tags {
  margin-bottom: 24px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.tag {
  display: inline-block;
  padding: 4px 12px;
  background: #f1f8ff;
  color: #1e80ff;
  border-radius: 16px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid #d0e3ff;
}

.tag:hover {
  background: #1e80ff;
  color: white;
}

/* 帖子摘要 */
.post-summary {
  background: #f8f9fa;
  border-left: 4px solid #1e80ff;
  padding: 16px 20px;
  margin-bottom: 24px;
  border-radius: 4px;
}

.post-summary h3 {
  font-size: 16px;
  color: #1a1a1a;
  margin: 0 0 8px 0;
}

.post-summary p {
  font-size: 14px;
  line-height: 1.6;
  color: #666;
  margin: 0;
}

/* 帖子内容 */
.post-content {
  margin-bottom: 32px;
}

.content-body {
  font-size: 16px;
  line-height: 1.8;
  color: #333;
}

.content-body :deep(p) {
  margin-bottom: 1.5em;
}

.content-body :deep(br) {
  margin-bottom: 0.5em;
}

/* 统计信息 */
.post-stats {
  display: flex;
  justify-content: space-around;
  padding: 20px 0;
  border-top: 1px solid #eee;
  border-bottom: 1px solid #eee;
  margin-bottom: 24px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  cursor: pointer;
  transition: transform 0.2s ease;
}

.stat-item:hover {
  transform: translateY(-2px);
}

.stat-icon {
  font-size: 24px;
  margin-bottom: 4px;
}

.stat-count {
  font-size: 18px;
  font-weight: 600;
  color: #1a1a1a;
}

.stat-label {
  font-size: 12px;
  color: #666;
}

.stat-hint {
  font-size: 11px;
  color: #1e80ff;
}

/* 为已点赞/已收藏状态添加样式 */
.stat-icon.active {
  color: #1e80ff;
  font-weight: bold;
}

.stat-hint.active {
  color: #1e80ff;
  font-weight: bold;
}

.action-btn.active {
  background: #1e80ff;
  border-color: #1e80ff;
  color: white;
}

/* 为已点赞/已收藏添加特殊样式 */
.stat-icon.liked {
  color: #1e80ff;
  transform: scale(1.2);
}

.stat-icon.collected {
  color: #ffa116;
  transform: scale(1.2);
}

.stat-hint.liked {
  color: #1e80ff;
  font-weight: bold;
}

.stat-hint.collected {
  color: #ffa116;
  font-weight: bold;
}

.action-btn.active {
  background: #1e80ff;
  border-color: #1e80ff;
  color: white;
}

/* 为统计项添加悬停效果 */
.stat-item {
  cursor: pointer;
  transition: all 0.3s ease;
}

.stat-item:hover {
  transform: translateY(-2px);
}

/* 为已互动状态添加特殊样式 */
.action-btn.active:hover {
  background: #0d6efd;
  border-color: #0d6efd;
}

/* 互动按钮 */
.post-actions {
  display: flex;
  gap: 12px;
}

.action-btn {
  flex: 1;
  padding: 12px;
  border: 2px solid #e9ecef;
  border-radius: 8px;
  background: white;
  color: #666;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.action-btn:hover {
  background: #f8f9fa;
  border-color: #dee2e6;
}

.action-btn.active {
  background: #1e80ff;
  border-color: #1e80ff;
  color: white;
}

/* 评论区域 */
.comments-section {
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  padding: 24px;
}

.section-header {
  margin-bottom: 24px;
}

.section-header h2 {
  font-size: 20px;
  font-weight: 600;
  color: #1a1a1a;
  margin: 0;
}

/* 评论输入 */
.comment-input {
  margin-bottom: 32px;
}

.input-wrapper {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.comment-textarea {
  width: 100%;
  padding: 8px;
  border: 2px solid #e9ecef;
  border-radius: 8px;
  font-size: 14px;
  line-height: 1.5;
  resize: vertical;
  min-height: 80px;
  transition: border-color 0.3s ease;
}

.comment-textarea:focus {
  outline: none;
  border-color: #1e80ff;
}

.input-actions {
  display: flex;
  justify-content: flex-end;
}

.submit-btn {
  padding: 10px 24px;
  background: #1e80ff;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.3s ease;
}

.submit-btn:hover:not(:disabled) {
  background: #0d6efd;
}

.submit-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* 评论列表 */
.comments-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.comment-item {
  padding: 20px;
  border: 1px solid #eee;
  border-radius: 8px;
  background: #f8f9fa;
}

.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.comment-author {
  font-size: 14px;
  font-weight: 500;
  color: #1a1a1a;
}

.comment-time {
  font-size: 12px;
  color: #666;
}

.comment-content {
  font-size: 14px;
  line-height: 1.6;
  color: #333;
  margin-bottom: 12px;
}

.comment-actions {
  display: flex;
  gap: 16px;
}

.comment-actions span {
  font-size: 12px;
  color: #666;
  cursor: pointer;
  transition: color 0.2s ease;
}

.comment-actions .action-like:hover {
  color: #1e80ff;
}

.comment-actions .action-delete:hover {
  color: #dc3545;
}
/* 为删除按钮添加更明显的样式 */
.action-delete {
  color: #dc3545;
  cursor: pointer;
  font-size: 12px;
  padding: 2px 6px;
  border-radius: 3px;
  background: #f8d7da;
  transition: all 0.3s ease;
}

.action-delete:hover {
  background: #dc3545;
  color: white;
}

/* 评论作者样式 */
.comment-author {
  font-weight: 500;
  color: #1a1a1a;
}
/* 空评论状态 */
.no-comments {
  text-align: center;
  padding: 40px 20px;
  color: #666;
}

.no-comments p {
  font-size: 16px;
  margin: 0;
}

/* 加载状态 */
.loading {
  text-align: center;
  padding: 40px;
  color: #666;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .post-detail {
    padding: 12px;
  }
  
  .post-card {
    padding: 20px;
  }
  
  .post-title {
    font-size: 24px;
  }
  
  .post-stats {
    padding: 16px 0;
  }
  
  .stat-item {
    min-width: 80px;
  }
  
  .post-actions {
    flex-direction: column;
  }
}
</style>