<template>
  <div class="home">
    <!-- 搜索框 -->
    <section class="search-container">
      <div class="search-box">
        <input 
          type="text" 
          v-model="searchKeyword" 
          placeholder="搜索帖子、话题..." 
          @keyup.enter="handleSearch"
          @input="onSearchInput"
          class="search-input"
        >
        <button @click="handleSearch" class="search-btn" aria-label="搜索">搜索&#128269;</button>
        <button v-if="searchKeyword" @click="clearSearch" class="clear-search-btn">清除</button>
      </div>
      
      <!-- 搜索筛选选项 -->
      <div v-if="searchKeyword" class="search-filters">
        <div class="search-scope">
          <span class="scope-label">搜索范围：</span>
          <span class="scope-value">{{ getCurrentScopeLabel() }}</span>
        </div>
        <div class="search-details">
          <label class="filter-option">
            <input type="checkbox" v-model="searchFilters.title" @change="handleSearch">
            标题
          </label>
          <label class="filter-option">
            <input type="checkbox" v-model="searchFilters.content" @change="handleSearch">
            内容
          </label>
          <label class="filter-option">
            <input type="checkbox" v-model="searchFilters.author_name" @change="handleSearch">
            作者
          </label>
          <label class="filter-option">
            <input type="checkbox" v-model="searchFilters.summary" @change="handleSearch">
            摘要
          </label>
          <label v-if="currentTab === 'post'" class="filter-option">
            <input type="checkbox" v-model="searchFilters.tags" @change="handleSearch">
            标签
          </label>
        </div>
      </div>

      <section v-if="!searchKeyword && hotTags.length > 0">
      <div class="tags-list">
        <span>热门标签：</span>
        <span 
          v-for="tag in hotTags" 
          :key="tag"
          class="tag"
          @click="searchByTag(tag)"
        >
          {{ tag }}
        </span>
      </div>
    </section>
    </section>

    <!-- 顶部标签和排序选项 -->
    <section class="tabs-container">
      <div class="tabs">
        <button
          v-for="t in tabs"
          :key="t.key"
          :class="['tab', currentTab === t.key && 'active']"
          @click="switchTab(t.key)"
        >
          {{ t.label }}
        </button>
      </div>
      <div class="sort-container">
        <div class="composer-actions">
          <button class="action-btn" @click="createNewPost">发帖子</button>
          <button class="action-btn" @click="createNewTopic">发话题</button>
        </div>
        <div v-if="currentTab!='recommend' && currentTab!='follow'" class="sort-options">
          <select v-model="currentSort" @change="fetchFeed">
            <option value="time">按时间排序</option>
            <option value="hot">按热度排序</option>
          </select>
        </div>
      </div>
    </section>

    <!-- 内容区域 -->
    <div v-if="loading" class="loading">加载中...</div>
    
    <div v-else>
      <!-- 搜索结果提示 -->
      <div v-if="searchKeyword" class="search-result-info">
        在{{ getCurrentScopeLabel() }}中找到 {{ feed.length }} 个与 "{{ searchKeyword }}" 相关的结果
      </div>

      <!-- 列表 -->
      <article 
        v-for="item in feed" 
        :key="`${item.type}-${item.id}`" 
        class="feed-item card"
        :class="{'topic-item': item.type === 'topic', 'post-item': item.type === 'post'}"
      >
        <!-- 帖子/话题 -->
        <div class="item-header">
          <!-- 修改标题为可点击 -->
          <h3 class="title" @click="goToDetail(item)">{{ item.title }}</h3>
          <span class="item-type">{{ item.type === 'post' ? '帖子' : '话题' }}</span>
        </div>
        <p class="summary" @click="goToDetail(item)">{{ item.summary }}</p>
        
        <!-- 标签显示 -->
        <div v-if="item.tags && item.tags.length > 0" class="item-tags">
          <span 
            v-for="tag in getTagsArray(item.tags)" 
            :key="tag"
            class="tag"
            @click="searchByTag(tag)"
          >
            {{ tag }}
          </span>
        </div>
        
        <!-- 互动展示 -->
        <div class="actions">
          <span>👁️ {{ item.viewCount || 0 }}</span>
          <span @click="toggleLike(item)">👍 {{ item.likeCount || 0 }}</span>

          <span v-if="item.type === 'post'" @click="toggleCollect(item)">⭐ {{ item.collectCount || 0 }}</span>
          <span v-else>📝 {{ item.postCount || 0 }}</span>

          <!-- 关注/取消关注按钮 -->
          <span v-if="item.type === 'topic'" @click="toggleFollow(item)" class="follow-btn">
            <span v-if="item.isFollowed">👁️ 取消关注</span>
            <span v-else>👁️ 关注</span>
            ({{ item.followCount || 0 }})
          </span>

          <span v-else>💬 {{ item.commentCount || 0 }}</span>
        </div>

        <!-- 创建者信息 -->
        <div class="item-footer">
          <span class="author">{{ item.authorName || '匿名' }}</span>
          <span class="publish-time">{{ formatTime(item.createTime) }}</span>
        </div>
      </article>

      <!-- 分页器 -->
      <div v-if="feed.length > 0 && totalPages > 1" class="pagination-container">
        <div class="pagination">
          <button 
            :disabled="currentPage === 1" 
            @click="changePage(currentPage - 1)"
            class="pagination-btn"
          >
            上一页
          </button>
          
          <span class="page-info">
            第 {{ currentPage }} 页，共 {{ totalPages }} 页
          </span>
          
          <button 
            :disabled="currentPage === totalPages" 
            @click="changePage(currentPage + 1)"
            class="pagination-btn"
          >
            下一页
          </button>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-if="feed.length === 0" class="empty-state">
        <div v-if="searchKeyword" class="empty-search">
          <!-- 搜索错误提示 -->
          <p v-if="searchError" class="search-error">
            搜索失败，请稍后重试
          </p>
          <!-- 搜索无结果提示 -->
          <p v-else>
            在{{ getCurrentScopeLabel() }}中没有找到与 "{{ searchKeyword }}" 相关的内容
          </p>
          <button @click="clearSearch" class="action-btn">查看全部内容</button>
        </div>
        <div v-else class="empty-content">
          <p v-if="currentTab === 'follow'">您还没有关注任何话题</p>
          <p v-else-if="currentTab === 'recommend'">暂无推荐内容</p>
          <p v-else-if="currentTab === 'post'">暂无帖子，快去发布第一个帖子吧！</p>
          <p v-else-if="currentTab === 'topic'">暂无话题，快去创建第一个话题吧！</p>
        </div>
      </div>
    </div>

    <!-- 创建帖子/话题的模态框 -->
    <div v-if="showCreateModal" class="modal">
      <div class="modal-content">
        <h3>{{ modalTitle }}</h3>
        
        <!-- 帖子创建表单 -->
        <div v-if="showPost===1" class="create-form">
          <input v-model="newItem.title" placeholder="请输入帖子标题" class="form-input">
          <textarea v-model="newItem.summary" placeholder="请输入帖子摘要（描述）" rows="3" class="form-textarea"></textarea>
          <textarea v-model="newItem.content" placeholder="请输入帖子内容" rows="5" class="form-textarea"></textarea>
          
          <!-- 标签选择器 -->
          <div class="tags-section">
            <label class="section-label">标签（可选）</label>
            
            <!-- 热门标签推荐 -->
            <div v-if="hotTags.length > 0" class="suggested-tags">
              <span class="suggested-label">推荐标签：</span>
              <span 
                v-for="tag in hotTags" 
                :key="tag"
                :class="['suggested-tag', newItem.tagsArray.includes(tag) && 'selected']"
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
            <div v-if="newItem.tagsArray.length > 0" class="selected-tags">
              <span class="selected-label">已选标签：</span>
              <span 
                v-for="(tag, index) in newItem.tagsArray" 
                :key="index"
                class="selected-tag"
              >
                {{ tag }}
                <span @click="removeTag(index)" class="remove-tag">×</span>
              </span>
            </div>
          </div>
        </div>
        
        <!-- 话题创建表单 -->
        <div v-if="showTopic===1" class="create-form">
          <input v-model="newItem.title" placeholder="请输入话题标题" class="form-input">
          <textarea v-model="newItem.summary" placeholder="请输入话题描述" rows="5" class="form-textarea"></textarea>
        </div>
        
        <!-- 提交按钮 -->
        <div class="modal-actions">
          <button class="submit-btn" @click="submitNewItem" :disabled="!isFormValid">提交</button>
          <button class="cancel-btn" @click="showCreateModal = false">取消</button>
        </div>
      </div>
    </div>

    <!-- 错误弹窗 -->
    <div v-if="showErrorModal" class="error-modal" @click="closeErrorModal">
      <div class="error-modal-content" @click.stop>
        <h3>错误提示</h3>
        <p>{{ errorMessage }}</p>
        <button class="confirm-btn" @click="closeErrorModal">确定</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeMount, reactive, computed } from 'vue'
import { 
  getFeedList, getUserFollows, createPost, createTopic, 
  updateLike, updateCollect, updateFollow, searchContent, getHotTags
} from '@/api/feed'
import { useUserStore } from '@/stores/userStore'
import { useRouter } from 'vue-router'

const router = useRouter()
const userStore = useUserStore()

// 获取当前用户信息
const currentUser = computed(() => userStore.user)
const userId = computed(() => userStore.userId)
const userName = computed(() => userStore.user?.name || userStore.user?.username || '匿名用户')

// 顶部标签
const tabs = [
  { key: 'follow', label: '关注' },
  { key: 'recommend', label: '推荐' },
  { key: 'post', label: '帖子' },
  { key: 'topic', label: '话题' }
]

const currentTab = ref('post')
const currentSort = ref('hot')

// 搜索相关
const searchKeyword = ref('')
const searchFilters = reactive({
  title: true,
  content: true,
  author_name: true,
  summary: true,
  tags: true
})

// 信息流数据
const feed = ref([])
const page = ref(1)
const pageSize = ref(5)
const loading = ref(true)
const totalPages = ref(1)
const currentPage = ref(1)

// 热门标签
const hotTags = ref([])

// 创建模态框
const showCreateModal = ref(false)
const modalTitle = ref('')
const newItem = reactive({
  type: '',
  title: '',
  content: '',
  summary: '',
  tags: '',
  tagsArray: [] // 用于前端管理的标签数组
})

// 标签输入
const tagInput = ref('')

// 错误弹窗
const showErrorModal = ref(false)
const errorMessage = ref('')
// 搜索错误
const searchError = ref(false)

// 计算属性：表单验证
const isFormValid = computed(() => {
  if (!newItem.title.trim()) return false
  if (newItem.type === 'post' && !newItem.content.trim()) return false
  return true
})

// 获取当前搜索范围标签
const getCurrentScopeLabel = () => {
  const scopeMap = {
    'follow': '关注的话题',
    'recommend': '推荐内容',
    'post': '帖子',
    'topic': '话题'
  }
  return scopeMap[currentTab.value] || '全部内容'
}

// 在 onMounted 函数中添加路由参数检查
onMounted(async () => {
  console.log('Home.vue onMounted - 开始初始化数据')
  console.log('当前用户ID:', userId.value)
  
  // 检查路由参数
  checkRouteParams()
  
  try {
    await fetchFeed()
    await fetchHotTags()
  } catch (error) {
    console.error('初始化失败:', error)
  }
})

// 检查路由参数
function checkRouteParams() {
  const routeParams = router.currentRoute.value.query
  
  // 处理标签搜索
  if (routeParams.searchKeyword) {
    searchKeyword.value = routeParams.searchKeyword
    
    // 设置搜索范围
    if (routeParams.searchScope === 'tags') {
      // 重置所有筛选器
      Object.keys(searchFilters).forEach(key => {
        searchFilters[key] = false
      })
      // 只启用标签搜索
      searchFilters.tags = true
      searchFilters.title = true
    }
    
    // 如果有筛选器参数
    if (routeParams.searchFilters) {
      try {
        const filters = JSON.parse(routeParams.searchFilters)
        Object.assign(searchFilters, filters)
      } catch (e) {
        console.error('解析筛选器参数失败:', e)
      }
    }
    
    // 自动执行搜索
    setTimeout(() => {
      handleSearch()
    }, 100)
  }
}

// 获取热门标签
async function fetchHotTags() {
  try {
    const response = await getHotTags()
    console.log('热门标签响应:', response)
    if (response.code === 1) {
      hotTags.value = response.data || []
    } else {
      console.warn('获取热门标签失败:', response.msg)
      // 设置一些默认标签作为fallback
      hotTags.value = ['Vue3', 'Spring Boot', '前端', '后端', 'Docker', 'Python', 'JavaScript', 'Java']
    }
  } catch (error) {
    console.error('获取热门标签失败:', error)
    // 设置一些默认标签作为fallback
    hotTags.value = ['Vue3', 'Spring Boot', '前端', '后端', 'Docker', 'Python', 'JavaScript', 'Java']
  }
}

// 切换标签
function switchTab(key) {
  currentTab.value = key
  page.value = 1
  currentPage.value = 1
  feed.value = []
  fetchFeed()
}

  // 跳转到详情页面
  function goToDetail(item) {
    if (item.type === 'post') {
      // 检查当前标签页
      let query = {}
      if (currentTab.value === 'topic' || currentTab.value === 'follow') {
        // 从话题相关页面点击帖子，记录来源
        query.from = 'topic'
        // 如果是话题列表页，可以尝试获取话题ID
        if (item.topicId) {
          query.topicId = item.topicId
        }
      }
      
      router.push({
        path: `/post/${item.id}`,
        query: query
      })
    } else if (item.type === 'topic') {
      router.push(`/topic/${item.id}`)
    }
  }

// 获取内容列表
async function fetchFeed() {
  loading.value = true
  searchError.value = false // 重置搜索错误状态
  
  try {
    let response
    
    if (searchKeyword.value) {
      // 搜索模式
      const searchParams = {
        keyword: searchKeyword.value,
        page: page.value,
        size: pageSize.value
      }
      
      // 根据当前tab设置搜索范围
      const filters = []
      
      switch(currentTab.value) {
        case 'follow':
          filters.push('topic')
          break
        case 'post':
          filters.push('post')
          break
        case 'topic':
          filters.push('topic')
          break
        case 'recommend':
        default:
          filters.push('post', 'topic')
          break
      }
      
      // 添加字段筛选
      Object.keys(searchFilters).forEach(key => {
        if (searchFilters[key]) {
          filters.push(key)
        }
      })
      
      if (filters.length > 0) {
        searchParams.filters = filters
      }
      
      console.log('搜索参数:', searchParams)
      response = await searchContent(searchParams)
    } else {
      // 正常模式
      if (currentTab.value === 'follow') {
        response = await getUserFollows(userId.value)
      } else {
        response = await getFeedList({
          tab: currentTab.value,
          sort: currentSort.value,
          page: page.value,
          size: pageSize.value
        })
      }
    }
    
    console.log('获取内容列表:', response)
    
    if (response.code === 1) {
      const data = response.data
      feed.value = data.list || []
      totalPages.value = data.pages || 1
      currentPage.value = data.pageNum || 1
      
      // 搜索无结果时，只记录日志，不显示错误弹窗
      if (searchKeyword.value && feed.value.length === 0) {
        console.log(`搜索 "${searchKeyword.value}" 无结果`)
      }
    } else {
      console.error('获取内容失败:', response.msg)
      feed.value = []
      
      // 搜索失败时，只记录错误，不显示弹窗
      if (searchKeyword.value) {
        console.error('搜索失败:', response.msg)
        searchError.value = true
      } else {
        // 非搜索失败，显示错误弹窗
        errorMessage.value = response.msg || '获取内容失败'
        showErrorModal.value = true
      }
    }
  } catch (error) {
    console.error('获取内容失败:', error)
    
    // 区分搜索失败和其他错误
    if (searchKeyword.value) {
      console.error('搜索请求失败:', error.message)
      searchError.value = true
      feed.value = []
    } else {
      errorMessage.value = '获取内容失败: ' + (error.response?.data?.msg || error.message)
      showErrorModal.value = true
      feed.value = []
    }
  } finally {
    loading.value = false
  }
}

// 搜索处理
function handleSearch() {
  page.value = 1
  currentPage.value = 1
  fetchFeed()
}

// 清除搜索
function clearSearch() {
  searchKeyword.value = ''
  searchError.value = false
  page.value = 1
  currentPage.value = 1
  fetchFeed()
}

// 按标签搜索
function searchByTag(tag) {
  searchKeyword.value = tag
  searchFilters.tags = true
  searchFilters.title = true
  searchFilters.content = false
  handleSearch()
}

// 在变量声明部分添加
const searchTimeout = ref(null)
// 搜索输入处理
function onSearchInput() {
  // 清除之前的定时器
  if (searchTimeout.value) {
    clearTimeout(searchTimeout.value)
  }
  
  // 如果搜索词为空，立即清除搜索
  if (!searchKeyword.value.trim()) {
    clearSearch()
    return
  }
  
  // 设置新的定时器，延迟搜索
  searchTimeout.value = setTimeout(() => {
    handleSearch()
  }, 1)
}

// 确保在组件销毁时清理
import { onUnmounted } from 'vue'

onUnmounted(() => {
  if (searchTimeout.value) {
    clearTimeout(searchTimeout.value)
  }
})

// 分页
function changePage(newPage) {
  if (newPage >= 1 && newPage <= totalPages.value) {
    page.value = newPage
    currentPage.value = newPage
    fetchFeed()
  }
}

// 格式化时间
function formatTime(time) {
  if (!time) return '未知时间'
  const now = new Date()
  const publishTime = new Date(time)
  const diff = now - publishTime
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  if (days === 0) return '今天发布'
  if (days === 1) return '昨天发布'
  if (days < 7) return `${days}天前发布`
  return publishTime.toLocaleDateString()
}

// 处理标签字符串为数组
function getTagsArray(tagsString) {
  if (!tagsString) return []
  return tagsString.split(',').map(tag => tag.trim()).filter(tag => tag)
}

// 点赞
async function toggleLike(item) {
  if (!userId.value) {
    errorMessage.value = '请先登录'
    showErrorModal.value = true
    return
  }
  
  try {
    const response = await updateLike({
      userId: userId.value,
      entityType: item.type === 'post' ? 1 : 2,
      entityId: item.id
    })
    console.log('点赞:', response)
    if (response.code === 1) {
      fetchFeed();
    }
  } catch (error) {
    errorMessage.value = '点赞失败: ' + (error.response?.data?.msg || error.message)
    showErrorModal.value = true
  }
}

// 收藏
async function toggleCollect(item) {
  if (!userId.value) {
    errorMessage.value = '请先登录'
    showErrorModal.value = true
    return
  }
  
  try {
    const response = await updateCollect({
      userId: userId.value,
      entityId: item.id
    })
    console.log('收藏:', response)
    if (response.code === 1) {
      fetchFeed();
    }
  } catch (error) {
    errorMessage.value = '收藏失败: ' + (error.response?.data?.msg || error.message)
    showErrorModal.value = true
  }
}

// 关注/取消关注
async function toggleFollow(item) {
  if (!userId.value) {
    errorMessage.value = '请先登录'
    showErrorModal.value = true
    return
  }
  
  console.log('点击关注前状态:', {
    id: item.id,
    title: item.title,
    isFollowed: item.isFollowed,
    followCount: item.followCount
  })
  
  // 立即更新UI - 乐观更新
  const originalIsFollowed = item.isFollowed || false
  const originalFollowCount = item.followCount || 0
  
  // 切换关注状态
  item.isFollowed = !originalIsFollowed
  
  // 更新计数
  if (item.isFollowed) {
    item.followCount = originalFollowCount + 1
  } else {
    item.followCount = Math.max(0, originalFollowCount - 1)
  }
  
  console.log('点击关注后状态:', {
    id: item.id,
    title: item.title,
    isFollowed: item.isFollowed,
    followCount: item.followCount
  })
  
  try {
    const response = await updateFollow({
      userId: userId.value,
      entityId: item.id
    })
    
    console.log('关注响应:', response)
    
    if (response.code === 1) {
      // 请求成功
      const result = response.data
      
      // 更新关注状态和计数（确保与后端一致）
      if (result.isFollowing !== undefined) {
        item.isFollowed = result.isFollowing
      }
      if (result.newFollowCount !== undefined) {
        item.followCount = result.newFollowCount
      }
      
      console.log('更新后状态:', {
        id: item.id,
        title: item.title,
        isFollowed: item.isFollowed,
        followCount: item.followCount
      })
      
      // 如果在关注页面，且取消了关注，需要重新获取数据
      if (currentTab.value === 'follow' && !item.isFollowed) {
        // 延迟一点重新获取，给用户看到移除效果
        setTimeout(() => {
          fetchFeed()
        }, 500)
      }
    } else {
      // 请求失败，恢复原始状态
      throw new Error(response.msg || '操作失败')
    }
  } catch (error) {
    console.error('关注失败:', error)
    
    // 恢复UI状态
    item.isFollowed = originalIsFollowed
    item.followCount = originalFollowCount
    
    errorMessage.value = '操作失败，请稍后重试'
    showErrorModal.value = true
  }
}

let showPost = 0, showTopic = 0;

// 打开创建模态框
function openCreateModal(type) {
  // 检查用户是否登录
  if (!userId.value) {
    errorMessage.value = '请先登录再发布内容'
    showErrorModal.value = true
    return
  }
  
  modalTitle.value = type === 'post' ? '帖子' : '话题'
  if (type === 'post') {
    showPost = 1;
    showTopic = 0;
  } else {
    showTopic = 1;
    showPost = 0;
  }
  newItem.type = type
  newItem.title = ''
  newItem.summary = ''
  newItem.content = ''
  newItem.tags = ''
  newItem.tagsArray = []
  tagInput.value = ''
  showCreateModal.value = true
}

// 添加自定义标签
function addCustomTag() {
  const tag = tagInput.value.trim()
  if (tag && !newItem.tagsArray.includes(tag)) {
    newItem.tagsArray.push(tag)
    tagInput.value = ''
  }
}

// 切换推荐标签
function toggleSuggestedTag(tag) {
  const index = newItem.tagsArray.indexOf(tag)
  if (index > -1) {
    newItem.tagsArray.splice(index, 1)
  } else {
    newItem.tagsArray.push(tag)
  }
}

// 移除标签
function removeTag(index) {
  newItem.tagsArray.splice(index, 1)
}

// 提交新帖子/话题
async function submitNewItem() {
  if (!isFormValid.value) return
  
  try {
    // 处理标签：将数组转换为逗号分隔的字符串
    if (newItem.type === 'post') {
      newItem.tags = newItem.tagsArray.join(',')
    }
    
    const requestData = {
      title: newItem.title,
      content: newItem.content,
      summary: newItem.summary.trim() || newItem.title, // 如果没有摘要，使用标题
      tags: newItem.tags,
      userId: userId.value,
      authorName: userName.value
    }
    
    console.log('提交数据:', requestData)
    
    const api = newItem.type === 'post' ? createPost : createTopic
    const response = await api(requestData)
    
    console.log('创建响应:', response)
    
    if (response.code === 1) {
      showCreateModal.value = false
      fetchFeed()
      // 刷新热门标签
      fetchHotTags()
    } else {
      errorMessage.value = response.msg || '创建失败'
      showErrorModal.value = true
    }
  } catch (error) {
    console.error('创建失败:', error)
    errorMessage.value = '创建失败: ' + (error.response?.data?.msg || error.message)
    showErrorModal.value = true
  }
}

// 发布功能
const createNewPost = () => openCreateModal('post')
const createNewTopic = () => openCreateModal('topic')

// 关闭错误弹窗
function closeErrorModal() {
  showErrorModal.value = false
  errorMessage.value = ''
}

// 添加 onBeforeMount
onBeforeMount(() => {
  console.log('Home.vue onBeforeMount - 检查用户状态')
  
  // 确保用户已从存储初始化
  if (!userStore.user || !userStore.userId) {
    console.log('用户未初始化，从存储初始化...')
    userStore.initUserFromStorage()
  }
  
  console.log('用户状态:', {
    userId: userStore.userId,
    user: userStore.user,
    token: userStore.token ? '存在' : '不存在'
  })
  
  // 检查 localStorage
  const loginUserStr = localStorage.getItem('loginUser')
  console.log('localStorage loginUser:', loginUserStr)
})

// 修改 onMounted
onMounted(async () => {
  console.log('Home.vue onMounted - 开始初始化数据')
  console.log('当前用户ID:', userId.value)
  
  try {
    await fetchFeed()
    await fetchHotTags()
  } catch (error) {
    console.error('初始化失败:', error)
  }
})

</script>

<style scoped>
/* 样式保持不变，与之前相同 */
.home {
  padding: 16px 0 40px;
}

.card {
  background: #fff;
  border: 1px solid #eee;
  border-radius: 8px;
  padding: 12px;
  margin-bottom: 16px;
}

/* 搜索框样式 */
.search-container {
  margin-bottom: 20px;
  padding: 16px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.search-box {
  display: flex;
  gap: 10px;
  align-items: center;
  margin-bottom: 12px;
}

.search-input {
  flex: 1;
  padding: 10px 16px;
  border: 2px solid #e1e5e9;
  border-radius: 24px;
  font-size: 14px;
  outline: none;
  transition: border-color 0.3s ease;
}

.search-input:focus {
  border-color: #1e80ff;
}

.search-btn, .clear-search-btn {
  padding: 10px 20px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s ease;
}

.search-btn {
  background: #BFECFF;
  color: #393E46;
  font-weight: 900;
}

.search-btn:hover {
  background: #CDC1FF;
}

.clear-search-btn {
  background: #6c757d;
  color: white;
}

.clear-search-btn:hover {
  background: #5a6268;
}

/* 搜索筛选器 */
.search-filters {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.filter-option {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  color: #666;
  cursor: pointer;
}

/* 热门标签 */
.tags-list {
  padding-left: 10px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.tags-list span:first-child{
  font-weight: 900;
  color: #333;
  font-size: 18px;
}

.tag {
  display: inline-block;
  padding: 4px 12px;
  background: #f1f8ff;
  color: #1e80ff;
  border-radius: 16px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid #d0e3ff;
}

.tag:hover {
  background: #1e80ff;
  color: white;
}

/* 帖子内的标签 */
.item-tags {
  margin: 8px 0;
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.item-tags .tag {
  font-size: 11px;
  padding: 2px 8px;
}

/* 搜索结果信息 */
.search-result-info {
  padding: 12px 16px;
  background: #e3f2fd;
  border-radius: 6px;
  margin-bottom: 16px;
  color: #1976d2;
  font-weight: 500;
}

/* 空状态 */
.empty-state {
  text-align: center;
  padding: 40px 20px;
  color: #666;
}

.empty-state p {
  margin-bottom: 16px;
  font-size: 16px;
}

/* 创建表单样式 */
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

/* 原有的其他样式保持不变 */
.composer-input {
  width: 100%;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 6px;
  margin-bottom: 8px;
  cursor: text;
}

.sort-container{
  display: flex;
}

.composer-actions {
  margin-right: 10px;
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.action-btn {
  padding: 8px 16px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  background: linear-gradient(135deg, #80D8C3 0%, #4DA8DA 100%);
  color: white;
  font-weight: bold;
  box-shadow: 0 2px 5px rgba(0,0,0,0.2);
  transition: all 0.3s ease;
}

.action-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0,0,0,0.3);
  background: linear-gradient(135deg, #6FE6FC 0%, #4ED7F1 100%);
}

.action-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none;
}

.tabs-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.tabs {
  display: flex;
  gap: 12px;
}

.tab {
  padding: 8px 16px;
  border: none;
  background: #f0f0f0;
  border-radius: 20px;
  cursor: pointer;
  color: #666;
  transition: all 0.3s ease;
}

.tab.active {
  background: #1e80ff;
  color: white;
  font-weight: bold;
}

.sort-options select {
  padding: 8px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  background: linear-gradient(135deg, #59AC77 0%, #3A6F43 100%);
  cursor: pointer;
  color: white;
}

.sort-options select option {
  background: #59AC77;
}

.sort-options select option:hover {
  background: #3A6F43;
}

.feed-item {
  position: relative;
}

.feed-item.topic-item {
  border-left: 4px solid #ffa116;
}

.feed-item.topic-item:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
  border-color: #ffa116;
}

.feed-item.post-item {
  border-left: 4px solid #1e80ff;
}

.feed-item.post-item:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
  border-color: #1e80ff;
}

.item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.item-type {
  font-size: 12px;
  color: #8590a6;
  background: #f6f6f6;
  padding: 2px 6px;
  border-radius: 3px;
}

.title {
  margin: 0;
  font-size: 16px;
}

.summary {
  margin: 8px 0;
  color: #262626;
  line-height: 1.6;
}

.actions {
  display: flex;
  gap: 12px;
  font-size: 14px;
  color: #8590a6;
  margin-bottom: 8px;
}

.actions span {
  cursor: pointer;
}

.actions span:hover {
  color: #1e80ff;
}

.item-footer {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #8590a6;
}

.author {
  font-weight: bold;
}

.comments-section {
  margin-top: 16px;
  border-top: 1px solid #eee;
  padding-top: 16px;
}

.comment-input {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
}

.comment-input input {
  flex: 1;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
}

.comment {
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
}

.comment:last-child {
  border-bottom: none;
}

.comment-author {
  font-weight: bold;
  font-size: 14px;
  margin-bottom: 4px;
}

.comment-content {
  font-size: 14px;
  margin-bottom: 4px;
}

.comment-time {
  font-size: 12px;
  color: #8590a6;
}

.load-more {
  text-align: center;
  margin-top: 16px;
}

.muted {
  color: #999;
}

.loading {
  text-align: center;
  padding: 20px;
  color: #8590a6;
}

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
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
}

.modal-content h3 {
  margin-top: 0;
  margin-bottom: 20px;
  text-align: center;
  color: #333;
  font-size: 20px;
  font-weight: 600;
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

/* 分页器样式 */
.pagination-container {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}

.pagination {
  display: flex;
  align-items: center;
  gap: 15px;
}

.pagination-btn {
  padding: 8px 16px;
  border: 1px solid #ddd;
  border-radius: 4px;
  background: white;
  cursor: pointer;
  transition: all 0.3s ease;
}

.pagination-btn:hover:not(:disabled) {
  background: #1e80ff;
  color: white;
}

.pagination-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-info {
  font-size: 14px;
  color: #666;
}

/* 错误弹窗样式 */
.error-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 2000;
}

.error-modal-content {
  background: #fff;
  padding: 20px;
  border-radius: 8px;
  width: 400px;
  max-width: 90%;
  text-align: center;
}

.error-modal-content h3 {
  margin-top: 0;
  color: #e74c3c;
}

.confirm-btn {
  padding: 8px 16px;
  border: none;
  border-radius: 4px;
  background: #e74c3c;
  color: white;
  cursor: pointer;
  margin-top: 15px;
}
/* 搜索范围显示 */
.search-scope {
  margin-bottom: 12px;
  padding: 8px 12px;
  background: #e3f2fd;
  border-radius: 4px;
  font-size: 14px;
}

.scope-label {
  font-weight: bold;
  color: #1976d2;
}

.scope-value {
  color: #0d47a1;
  font-weight: 500;
}

.search-details {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.filter-option {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  color: #666;
  cursor: pointer;
}
.follow-btn {
  cursor: pointer;
  color: #1e80ff;
  font-weight: 500;
  transition: color 0.3s ease;
}

.follow-btn:hover {
  color: #0d6efd;
  text-decoration: underline;
}

/* 为帖子/话题项添加悬停效果 */
.feed-item {
  cursor: pointer;
  transition: all 0.3s ease;
  border: 1px solid #eee;
}

/* 标题悬停效果 */
.title {
  cursor: pointer;
  transition: color 0.3s ease;
}

.title:hover {
  color: #1e80ff;
}

.summary:hover{
  color: #506178;
}

/* 操作按钮悬停效果 */
.actions span {
  cursor: pointer;
  transition: color 0.3s ease;
}

.actions span:hover {
  color: #1e80ff;
}

/* 关注按钮悬停效果 */
.follow-btn {
  cursor: pointer;
  transition: color 0.3s ease;
}

.follow-btn:hover {
  color: #0d6efd;
  text-decoration: underline;
}

/* 标签悬停效果 */
.tag {
  cursor: pointer;
  transition: all 0.3s ease;
}

.tag:hover {
  background: #1e80ff;
  color: white;
}
</style>