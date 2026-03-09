<template>
  <div class="resource-detail">
    <!-- 返回按钮 -->
    <div class="back-nav">
      <button class="back-btn" @click="goBack">← 返回资源列表</button>
      <div class="nav-right" v-if="isCreator">
        <button class="action-btn delete-btn" @click="confirmDelete">🗑️ 删除资源</button>
      </div>
    </div>

    <!-- 资源详情卡片 -->
    <div v-if="resource" class="resource-card">
      <!-- 头部 -->
      <div class="resource-header">
        <h1 class="resource-title">{{ resource.title }}</h1>
        <div class="resource-meta">
          <span class="resource-author">
            <span class="author-avatar">👤</span>
            <span class="author-name">{{ resource.authorName || '用户' + resource.userId }}</span>
          </span>
          <span class="resource-time">{{ formatTime(resource.createTime) }}</span>
          <span class="resource-type">{{ getTypeLabel(resource.type) }}</span>
        </div>
      </div>

      <!-- 标签 -->
      <div v-if="resource.tags" class="resource-tags">
        <span
          v-for="tag in getTagsArray(resource.tags)"
          :key="tag"
          class="tag"
          @click="searchByTag(tag)"
        >
          {{ tag }}
        </span>
      </div>

      <!-- 描述 -->
      <div v-if="resource.description" class="resource-description">
        <h3>描述</h3>
        <p>{{ resource.description }}</p>
      </div>

      <!-- 文件/链接展示 -->
      <div class="resource-file">
        <h3>资源</h3>
        <div v-if="resource.type === 'link'" class="link-preview">
          <a :href="resource.url" target="_blank" rel="noopener">{{ resource.url }}</a>
        </div>
        <div v-else class="file-preview">
          <button class="download-btn" @click="downloadResource">📥 下载文件</button>
          <span v-if="resource.size" class="file-size">({{ formatFileSize(resource.size) }})</span>
        </div>
      </div>

      <!-- 互动统计 -->
      <div class="resource-stats">
        <div class="stat-item">
          <span class="stat-icon">👁️</span>
          <span class="stat-count">{{ resource.viewCount || 0 }}</span>
          <span class="stat-label">浏览</span>
        </div>
        <div class="stat-item" @click="toggleLike">
          <span class="stat-icon" :class="{ liked: isLiked }">👍</span>
          <span class="stat-count">{{ resource.likeCount || 0 }}</span>
          <span class="stat-label">点赞</span>
          <span v-if="isLiked" class="stat-hint liked">已赞</span>
        </div>
        <div class="stat-item" @click="toggleFavorite">
          <span class="stat-icon" :class="{ favorited: isFavorited }">⭐</span>
          <span class="stat-count">{{ resource.favoriteCount || 0 }}</span>
          <span class="stat-label">收藏</span>
          <span v-if="isFavorited" class="stat-hint favorited">已收藏</span>
        </div>
      </div>

      <!-- 互动按钮 -->
      <div class="resource-actions">
        <button class="action-btn" :class="{ active: isLiked }" @click="toggleLike">
          {{ isLiked ? '👍 已点赞' : '👍 点赞' }}
        </button>
        <button class="action-btn" :class="{ active: isFavorited }" @click="toggleFavorite">
          {{ isFavorited ? '⭐ 已收藏' : '⭐ 收藏' }}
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

      <!-- 评论列表 -->
      <div v-if="comments.length > 0" class="comments-list">
        <div v-for="comment in comments" :key="comment.id" class="comment-item">
          <div class="comment-header">
            <span class="comment-author">用户{{ comment.userId }}</span>
            <span class="comment-time">{{ formatTime(comment.createTime) }}</span>
          </div>
          <div class="comment-content">{{ comment.content }}</div>
          <div class="comment-actions">
            <!-- 点赞评论 -->
            <span class="action-like" :class="{ liked: comment.liked }" @click="toggleCommentLike(comment)">
              👍 {{ comment.likeCount || 0 }} {{ comment.liked ? "取消点赞" : "" }}
            </span>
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
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  getResourceDetail,
  likeApi,
  unlikeApi,
  favoriteApi,
  unfavoriteApi,
  downloadApi,
  addResourceComment,
  getResourceComments,
  deleteResourceComment,
  deleteResourceApi,
  likeResourceComment,
} from '@/api/resource'
import { useUserStore } from '@/stores/userStore'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const resource = ref(null)
const comments = ref([])
const newComment = ref('')
const isLiked = ref(false)
const isFavorited = ref(false)

const userId = computed(() => userStore.userId)

const isCreator = computed(() => {
  if (!userId.value || !resource.value?.userId) return false;
  return parseInt(userId.value) === parseInt(resource.value.userId);
});
// 获取资源详情
async function fetchResourceDetail() {
  try {
    const res = await getResourceDetail(route.params.id)
    if (res.code === 1) {
      resource.value = res.data
      isLiked.value = res.data.isLiked || false
      isFavorited.value = res.data.isFavorited || false
    } else {
      console.error('获取资源详情失败', res.msg)
    }
  } catch (error) {
    console.error('获取资源详情失败', error)
  }
}

// 获取评论
async function fetchComments(page = 1) {
  try {
    const res = await getResourceComments(route.params.id, { page, size: 20 });
    if (res.code === 1) {
      comments.value = res.data.list || [];
      // 可以保存 total 用于显示总数
      comments.value = res.data.list.map(c => ({ ...c, liked: c.isLiked || false }));
    }
  } catch (error) {
    console.error('获取评论失败', error);
  }
}

const showDeleteConfirm = ref(false); // 如果需要弹窗，可增加状态；简单起见用 confirm

function confirmDelete() {
  if (!isCreator.value) {
    alert('只有发布者可以删除');
    return;
  }
  if (confirm('确定要删除这个资源吗？此操作不可恢复。')) {
    handleDelete();
  }
}

async function handleDelete() {
  try {
    const res = await deleteResourceApi(resource.value.id);
    if (res.code === 1) {
      alert('删除成功');
      router.push('/resource');
    } else {
      alert(res.msg || '删除失败');
    }
  } catch (error) {
    console.error('删除失败', error);
    alert('删除失败，请稍后重试');
  }
}

// 切换点赞
async function toggleLike() {
  if (!userId.value) {
    alert('请先登录')
    return
  }
  try {
    if (isLiked.value) {
      await unlikeApi(resource.value.id)
      resource.value.likeCount = Math.max(0, (resource.value.likeCount || 0) - 1)
    } else {
      await likeApi(resource.value.id)
      resource.value.likeCount = (resource.value.likeCount || 0) + 1
    }
    isLiked.value = !isLiked.value
  } catch (error) {
    console.error('点赞操作失败', error)
    alert('操作失败')
  }
}

// 切换收藏
async function toggleFavorite() {
  if (!userId.value) {
    alert('请先登录')
    return
  }
  try {
    if (isFavorited.value) {
      await unfavoriteApi(resource.value.id)
      resource.value.favoriteCount = Math.max(0, (resource.value.favoriteCount || 0) - 1)
    } else {
      await favoriteApi(resource.value.id)
      resource.value.favoriteCount = (resource.value.favoriteCount || 0) + 1
    }
    isFavorited.value = !isFavorited.value
  } catch (error) {
    console.error('收藏操作失败', error)
    alert('操作失败')
  }
}

// 下载资源
async function downloadResource() {
  try {
    const res = await downloadApi(resource.value.id)
    if (res.code === 1 && res.data?.url) {
      window.open(res.data.url, '_blank')
    } else {
      alert('下载失败')
    }
  } catch (error) {
    console.error('下载失败', error)
  }
}

// 添加评论
async function handleAddComment() {
  if (!userId.value) {
    alert('请先登录')
    return
  }
  const content = newComment.value.trim()
  if (!content) return
  try {
    const res = await addResourceComment({
      resourceId: resource.value.id,
      content
    })
    if (res.code === 1) {
      newComment.value = ''
      await fetchComments()
      resource.value.commentCount = (resource.value.commentCount || 0) + 1
    } else {
      alert(res.msg || '评论失败')
    }
  } catch (error) {
    console.error('评论失败', error)
    alert('评论失败')
  }
}

// 删除评论
async function handleDeleteComment(commentId) {
  if (!confirm('确定要删除这条评论吗？')) return
  try {
    const res = await deleteResourceComment(commentId)
    if (res.code === 1) {
      comments.value = comments.value.filter(c => c.id !== commentId)
      resource.value.commentCount = Math.max(0, (resource.value.commentCount || 0) - 1)
    } else {
      alert(res.msg || '删除失败')
    }
  } catch (error) {
    console.error('删除评论失败', error)
    alert('删除失败')
  }
}

// 判断是否有权删除评论（评论作者或资源作者）
function canDeleteComment(comment) {
  if (!userId.value) return false
  const currentUserId = parseInt(userId.value)
  return (
    comment.userId === currentUserId ||
    resource.value.userId === currentUserId
  )
}

// 评论点赞
async function toggleCommentLike(comment) {
  if (!userId.value) {
    alert('请先登录');
    return;
  }
  try {
    const res = await likeResourceComment({
      commentId: comment.id
    });
    if (res.code === 1) {
      // 更新本地状态
      comment.liked = res.data.liked;
      comment.likeCount = res.data.likeCount;
    } else {
      alert(res.msg || '操作失败');
    }
  } catch (error) {
    console.error('评论点赞失败', error);
    alert('操作失败');
  }
}

// 按标签搜索（跳转到资源列表并带标签参数）
function searchByTag(tag) {
  router.push({
    path: '/resource',
    query: { tags: [tag] }
  })
}

// 格式化时间
function formatTime(time) {
  if (!time) return '未知'
  const now = new Date()
  const publishTime = new Date(time)
  const diff = now - publishTime
  const seconds = Math.floor(diff / 1000)
  const minutes = Math.floor(seconds / 60)
  const hours = Math.floor(minutes / 60)
  const days = Math.floor(hours / 24)
  if (seconds < 60) return '刚刚'
  if (minutes < 60) return minutes + '分钟前'
  if (hours < 24) return hours + '小时前'
  if (days < 7) return days + '天前'
  return publishTime.toLocaleDateString()
}

// 格式化文件大小
function formatFileSize(size) {
  if (size < 1024) return size + ' B'
  if (size < 1024 * 1024) return (size / 1024).toFixed(1) + ' KB'
  if (size < 1024 * 1024 * 1024) return (size / (1024 * 1024)).toFixed(1) + ' MB'
  return (size / (1024 * 1024 * 1024)).toFixed(1) + ' GB'
}

// 获取类型显示标签
function getTypeLabel(type) {
  const map = {
    pdf: 'PDF',
    doc: '文档',
    docx: '文档',
    ppt: 'PPT',
    pptx: 'PPT',
    zip: '压缩包',
    link: '链接',
    other: '其他'
  }
  return map[type] || type
}

// 处理标签字符串
function getTagsArray(tagsString) {
  if (!tagsString) return []
  return tagsString.split(',').map(t => t.trim()).filter(t => t)
}

// 返回上一页
function goBack() {
  router.push('/resource')
}

onMounted(() => {
  fetchResourceDetail()
  fetchComments()
})
</script>

<style scoped>
.resource-detail {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.back-nav {
  margin-bottom: 20px;
  display: flex;
  justify-content: space-between;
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

.delete-btn {
  color: #dc3545;
  border-color: #dc3545;
}
.delete-btn:hover {
  background: #dc3545;
  color: white;
}

/* 资源卡片 */
.resource-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  padding: 32px;
  margin-bottom: 30px;
}

.resource-header {
  margin-bottom: 24px;
}

.resource-title {
  font-size: 28px;
  font-weight: 700;
  color: #1a1a1a;
  margin: 0 0 16px 0;
  line-height: 1.4;
}

.resource-meta {
  display: flex;
  align-items: center;
  gap: 20px;
  font-size: 14px;
  color: #666;
}

.resource-author {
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

.resource-type {
  background: #e3f2fd;
  color: #1976d2;
  padding: 4px 12px;
  border-radius: 16px;
  font-size: 12px;
  font-weight: 500;
}

/* 标签 */
.resource-tags {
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

/* 描述 */
.resource-description {
  background: #f8f9fa;
  border-left: 4px solid #1e80ff;
  padding: 16px 20px;
  margin-bottom: 24px;
  border-radius: 4px;
}

.resource-description h3 {
  font-size: 16px;
  color: #1a1a1a;
  margin: 0 0 8px 0;
}

.resource-description p {
  font-size: 14px;
  line-height: 1.6;
  color: #666;
  margin: 0;
}

/* 文件展示 */
.resource-file {
  margin-bottom: 32px;
}

.resource-file h3 {
  font-size: 18px;
  margin-bottom: 12px;
}

.download-btn {
  padding: 10px 20px;
  background: #1e80ff;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: background 0.3s ease;
}

.download-btn:hover {
  background: #0d6efd;
}

.file-size {
  margin-left: 10px;
  color: #666;
  font-size: 14px;
}

.link-preview a {
  color: #1e80ff;
  text-decoration: none;
  word-break: break-all;
}

.link-preview a:hover {
  text-decoration: underline;
}

/* 互动统计 */
.resource-stats {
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

.stat-icon.liked {
  color: #1e80ff;
  transform: scale(1.2);
}

.stat-icon.favorited {
  color: #ffa116;
  transform: scale(1.2);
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
}

.stat-hint.liked {
  color: #1e80ff;
}

.stat-hint.favorited {
  color: #ffa116;
}

/* 互动按钮 */
.resource-actions {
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

.action-like.liked {
  color: #1e80ff;
  font-weight: bold;
}

.comment-actions .action-like:hover {
  color: #1e80ff;
}

.comment-actions .action-delete:hover {
  color: #dc3545;
}

/* 空评论 */
.no-comments {
  text-align: center;
  padding: 40px 20px;
  color: #666;
}

.no-comments p {
  font-size: 16px;
  margin: 0;
}
</style>