<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import {
  listApi, previewApi, downloadApi,
  likeApi, unlikeApi, favoriteApi, unfavoriteApi,
  createFileApi, createLinkApi, tagListApi
} from '@/api/resource'
import dayjs from "dayjs"
import { useUserStore } from '@/stores/userStore'
import { ElMessage } from 'element-plus';

const router = useRouter()
const userStore = useUserStore()
const userName = userStore.userName || '用户'

/** ====== 状态与数据 ====== */
const q = ref('')
const type = ref('all')
const sortBy = ref('latest')
const selectedTagsFilter = ref([])   // 筛选用的标签
const openTagFilter = ref(false)
const list = ref([])
const page = ref(1)
const pageSize = 12
const total = ref(0)
const totalPages = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))

// 上传模态框
const uploader = ref({
  open: false,
  form: {
    title: '',
    type: 'doc',
    desc: '',
    cover: '',
    file: null,
    url: '',
    tags: ''          // 最终提交的标签字符串
  }
})
// 标签选择相关
const tagInput = ref('')
const selectedTags = ref([])       // 上传表单的标签数组
const allTags = ref([])            // 所有可用标签（用于推荐）
const fileInput = ref(null);

// AI 模态框
const ai = ref({ open: false, loading: false, text: '', item: null })

// 筛选常量
const TYPES = [
  { label: '全部', value: 'all' },
  { label: '文档', value: 'doc/docx' },
  { label: 'PPT', value: 'ppt/pptx' },
  { label: 'PDF', value: 'pdf' },
  { label: '压缩包', value: 'zip' },
  { label: '链接', value: 'link' },
  { label: '其他', value: 'other' }   // 新增其他类型
]
const ALL_TAGS = ref([])

/** ====== 初始化 ====== */
onMounted(async () => {
  await loadTags()
  refresh()
})

/** ====== 核心业务逻辑 ====== */
async function loadTags() {
  try {
    const res = await tagListApi({});
    console.log('标签接口返回:', res); // 调试
    if (res.code === 1 && res.data?.items) {
      ALL_TAGS.value = res.data.items.items;
    } else {
      // 如果返回格式不对，使用默认标签
      ALL_TAGS.value = ['Vue3', 'Spring Boot', '前端', '后端', 'Docker', 'Python', 'JavaScript', 'Java', '数据库', '算法'];
    }
  } catch (e) { 
    console.warn('Tags load failed', e);
    ALL_TAGS.value = ['Vue3', 'Spring Boot', '前端', '后端', 'Docker', 'Python', 'JavaScript', 'Java', '数据库', '算法'];
  }
}

async function fetchList() {
  try {
    const types = type.value === 'all' ? [] : type.value.split('/')
    const { data } = await listApi({
      q: q.value,
      types,
      tags: selectedTagsFilter.value,
      sortBy: sortBy.value,
      page: page.value,
      pageSize
    })
    
    list.value = (data?.rows || []).map(item => ({
      ...item,
      favorited: item.isFavorited || false,
      liked: item.isLiked || false
    }))
    console.log(list.value)
    total.value = data?.total || 0
  } catch (e) {
    console.error(e)
    list.value = []
  }
}

function refresh() { 
  page.value = 1;
  fetchList();
}
function doSearch() { refresh() }
function prevPage() { if (page.value > 1) { page.value--; fetchList() } }
function nextPage() { if (page.value < totalPages.value) { page.value++; fetchList() } }

function toggleTagFilter(t) {
  const i = selectedTagsFilter.value.indexOf(t)
  i === -1 ? selectedTagsFilter.value.push(t) : selectedTagsFilter.value.splice(i, 1)
  refresh()
}

/** ====== 上传逻辑（含标签选择）====== */
// 文件大小格式化
function formatFileSize(size) {
  if (size < 1024) return size + ' B';
  if (size < 1024 * 1024) return (size / 1024).toFixed(1) + ' KB';
  if (size < 1024 * 1024 * 1024) return (size / (1024 * 1024)).toFixed(1) + ' MB';
  return (size / (1024 * 1024 * 1024)).toFixed(1) + ' GB';
}

function onPickFile(e) {
  // 保存为文件数组
  uploader.value.form.files = Array.from(e.target.files) || [];
}

function onPickCover(e) {
  uploader.value.form.coverFile = e.target.files?.[0] || null;
}

// 打开上传模态框
function openUploadModal() {
  // 重置表单
  uploader.value.form = {
    title: '',
    type: 'doc',
    desc: '',
    cover: '',
    file: null,
    url: '',
    tags: ''
  }
  selectedTags.value = []
  tagInput.value = ''
  uploader.value.open = true
  // 加载所有标签用于推荐
  loadTags()
}

// 添加自定义标签
function addCustomTag() {
  const tag = tagInput.value.trim()
  if (tag && !selectedTags.value.includes(tag)) {
    selectedTags.value.push(tag)
    tagInput.value = ''
  }
}

// 切换推荐标签
function toggleSuggestedTag(tag) {
  const index = selectedTags.value.indexOf(tag)
  if (index > -1) {
    selectedTags.value.splice(index, 1)
  } else {
    selectedTags.value.push(tag)
  }
}

// 移除标签
function removeTag(index) {
  selectedTags.value.splice(index, 1)
}

async function submitUpload() {
  const f = uploader.value.form;
  if (!f.title) return ElMessage.warning('请输入标题');
  
  // 将标签数组转换为逗号分隔字符串
  f.tags = selectedTags.value.join(',');
  
  try {
    if (f.type === 'link') {
      // 链接类型：直接调用 createLinkApi
      await createLinkApi({
        title: f.title,
        desc: f.desc,
        type: f.type,
        url: f.url,
        tags: selectedTags.value, // 传递数组
        cover: f.coverFile.name // 封面 URL（可选）
      });
    } else {
      // 文件类型：需要上传文件
      if (!f.file || f.file.length === 0) return ElMessage.warning('请选择文件');
      
      // 循环上传每个文件
      for (let file of f.file) {
        const fd = new FormData();
        fd.append('title', f.title);
        fd.append('type', f.type);
        fd.append('desc', f.desc);
        fd.append('tags', f.tags); // 字符串形式
        if (f.cover) fd.append('cover', f.cover); // 封面 URL（可选）
        if (f.coverFile) fd.append('cover_file', f.coverFile); // 封面文件（可选）
        fd.append('file', file);
        await createFileApi(fd);
      }
    }
    uploader.value.open = false;
    ElMessage.success('上传成功');
    refresh();
  } catch (e) {
    console.error('上传失败', e);
    ElMessage.error('上传失败：' + (e.message || '未知错误'));
  }
}

/** ====== 交互操作 ====== */
function typeLabel(t) {
  const map = { doc: '文档', docx: '文档', ppt: 'PPT', pptx: 'PPT', pdf: 'PDF', zip: '包', link: '链', other: '其他' }
  return map[t] || 'FILE'
}

async function preview(item) {
  if (item.type === 'zip') return ElMessage.warning('压缩包不支持预览')
  if (item.type === 'link') return window.open(item.url, '_blank')
  
  try {
    const { data } = await previewApi(item.id)
    if (data?.previewUrl) {
       let url = data.previewUrl
       if (/^doc|ppt|xls/.test(item.type)) {
         url = 'https://view.officeapps.live.com/op/embed.aspx?src=' + encodeURIComponent(url)
       }
       window.open(url, '_blank')
    } else {
        ElMessage.warning('暂无预览资源')
    }
  } catch (e) { ElMessage.error('预览失败') }
}

async function download(item) {
    if (item.type === 'link') {
        window.open(item.url, '_blank');
        return;
    }
    try {
        const res = await downloadApi(item.id);
        if (res.code === 1 && res.data?.url) {
            let url = res.data.url;
            // 如果是相对路径，加上基础地址
            if (!url.startsWith('http')) {
                // 假设后端基础地址是 http://localhost:5000
                url = 'http://localhost:5000' + url;
            }
            window.open(url, '_blank');
        } else {
            alert('下载失败：' + (res.msg || '无下载链接'));
        }
    } catch(e) {
        console.error(e);
        alert('下载失败，请稍后重试');
    }
}

async function toggleLike(item) {
    item.liked = !item.liked
    item.likeCount = item.liked ? (item.likeCount + 1) : (item.likeCount - 1)
    try {
        item.liked ? await likeApi(item.id) : await unlikeApi(item.id)
    } catch(e) { item.liked = !item.liked }
}

async function toggleFavorite(item) {
    item.favorited = !item.favorited
    item.favoriteCount = item.favorited ? (item.favoriteCount + 1) : (item.favoriteCount - 1)
    try {
        item.favorited ? await favoriteApi(item.id) : await unfavoriteApi(item.id)
    } catch(e) { item.favorited = !item.favorited }
}

function openAiSummary(item) {
    ai.value = { open: true, loading: true, text: '', item }
    setTimeout(() => {
        ai.value.loading = false
        ai.value.text = `
            <h3>📄 ${item.title} - 智能摘要</h3>
            <p>这是一份关于 <strong>${item.type}</strong> 的资源。</p>
            <ul>
                <li>核心知识点：Vue3, 组合式 API, 性能优化。</li>
                <li>建议阅读时间：15 分钟。</li>
                <li>适合人群：中高级前端开发者。</li>
            </ul>
        `
    }, 800)
}

// 跳转到详情页
function goToDetail(id) {
  router.push(`/resource/${id}`);
}
</script>

<template>
  <div class="page-container">
    
    <header class="toolbar">
      <div class="toolbar-top">
        <div class="search-box">
           <i class="icon-search">🔍</i>
           <input v-model="q" placeholder="搜索资源标题、标签..." @keyup.enter="doSearch" />
           <button class="btn-search" @click="doSearch">搜索</button>
        </div>
        <div class="toolbar-actions">
           <button class="btn-ghost" @click="openTagFilter = !openTagFilter">
             {{ openTagFilter ? '收起标签' : '筛选标签' }}
           </button>
           <button class="btn-primary btn-upload" @click="openUploadModal">
             <span>+ 上传资源</span>
           </button>
        </div>
      </div>

      <div class="toolbar-bottom">
        <div class="filter-group">
           <div class="label">类型：</div>
           <div class="chips">
              <span v-for="t in TYPES" :key="t.value" 
                    :class="['chip', type === t.value && 'active']"
                    @click="type = t.value; refresh()">
                 {{ t.label }}
              </span>
           </div>
        </div>
        <div class="filter-group right">
            <span class="label">排序：</span>
            <select v-model="sortBy" @change="refresh()" class="sort-select">
                <option value="latest">最新发布</option>
                <option value="popular">最多点赞</option>
                <option value="downloads">最多下载</option>
            </select>
        </div>
      </div>

      <transition name="fade">
        <div v-show="openTagFilter" class="tags-panel">
            <span v-for="t in ALL_TAGS" :key="t" 
                  :class="['tag-capsule', selectedTagsFilter.includes(t) && 'active']"
                  @click="toggleTagFilter(t)">
              # {{ t }}
            </span>
        </div>
      </transition>
    </header>

    <main class="resource-grid">
       <div v-for="item in list" :key="item.id" class="feed-card" @click="goToDetail(item.id)">
          
          <div class="card-cover" @click.stop="preview(item)">
              <img v-if="item.cover" :src="item.cover" alt="cover" loading="lazy" />
              <div v-else class="cover-placeholder" :data-type="item.type">
                  <span class="ph-text">{{ typeLabel(item.type) }}</span>
              </div>
              <div class="cover-mask">
                  <button class="btn-mask" @click.stop="preview(item)">👀 预览</button>
              </div>
              <span class="badge-type">{{ item.type.toUpperCase() }}</span>
          </div>

          <div class="card-body">
              <h3 class="title" :title="item.title">{{ item.title }}</h3>
              <p class="desc">{{ item.description || '暂无描述' }}</p>
              
              <div class="meta-row">
                 <span class="author">👤 {{ item.userName }}</span>
                 <span class="date">{{ dayjs(item.updateTime).format('MM-DD') }}</span>
              </div>
          </div>

          <footer class="card-footer">
              <div class="main-actions">
                  <button class="action-btn download" @click.stop="download(item)">
                      {{ item.type === 'link' ? '跳转' : '下载' }}
                  </button>
                  
                  <button v-if="item.type !== 'zip' && item.type !== 'link'" 
                          class="action-btn ai" @click.stop="openAiSummary(item)">
                      AI 摘要
                  </button>
              </div>
              
              <div class="social-actions">
                  <span class="view-stat">👁️ {{ item.viewCount || 0 }}</span>
                  <button :class="['icon-btn', item.liked && 'active']" @click.stop="toggleLike(item)">
                      {{ item.liked ? '❤️' : '🤍' }} <small>{{ item.likeCount }}</small>
                  </button>
                  <button :class="['icon-btn', item.favorited && 'active']" @click.stop="toggleFavorite(item)">
                      {{ item.favorited ? '★' : '☆' }}
                  </button>
              </div>
          </footer>
       </div>
    </main>

    <div v-if="list.length === 0" class="empty-state">
        <div class="empty-icon">📂</div>
        <p>暂无相关资源，快去上传一个吧！</p>
    </div>

    <div class="pagination" v-if="total > 0">
        <button class="page-btn" :disabled="page === 1" @click="prevPage">上一页</button>
        <span class="page-info">{{ page }} / {{ totalPages }}</span>
        <button class="page-btn" :disabled="page === totalPages" @click="nextPage">下一页</button>
    </div>

    <!-- 上传模态框（改造后） -->
    <div v-if="uploader.open" class="modal-overlay" @click.self="uploader.open=false">
        <div class="modal-box scale-up">
            <h3 class="modal-title">📤 上传资源</h3>
            <div class="form-group">
                <input v-model="uploader.form.title" placeholder="资源标题" class="input-line" />
                <select v-model="uploader.form.type" class="input-line">
                    <option v-for="t in TYPES.slice(1)" :key="t.value" :value="t.value.split('/')[0]">
                        {{ t.label }}
                    </option>
                </select>
            </div>
            <textarea v-model="uploader.form.desc" placeholder="资源描述..." rows="3" class="input-area"></textarea>
            
            <!-- 标签选择区域 -->
            <div class="tags-section">
              <label class="section-label">标签（可选）</label>
              
              <!-- 推荐标签（从所有标签中取前10个） -->
              <div v-if="ALL_TAGS.length > 0" class="suggested-tags">
                <span class="suggested-label">推荐：</span>
                <span 
                  v-for="tag in ALL_TAGS.slice(0, 10)" 
                  :key="tag"
                  :class="['suggested-tag', selectedTags.includes(tag) && 'selected']"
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
              <div v-if="selectedTags.length > 0" class="selected-tags">
                <span class="selected-label">已选：</span>
                <span 
                  v-for="(tag, index) in selectedTags" 
                  :key="index"
                  class="selected-tag"
                >
                  {{ tag }}
                  <span @click="removeTag(index)" class="remove-tag">×</span>
                </span>
              </div>
            </div>
            
            <!-- 封面图片上传（可选） -->
            <div class="cover-upload">
            <label class="cover-label">封面图片（可选）：</label>
            <input  type="file" accept="image/*" @change="onPickCover" />
            <div v-if="uploader.form.coverFile" class="cover-preview">
                已选封面：{{ uploader.form.coverFile.name }}
            </div>
            </div>
            <!-- 链接或文件上传 -->
            <div v-if="uploader.form.type === 'link'">
              <input v-model="uploader.form.url" placeholder="https://..." class="input-line" />
            </div>
            <div v-else class="file-input-wrapper">
              <div style="display: flex;">
                <p>上传文件：</p>
                <div>
                  <button type="button" class="custom-file-btn" @click="fileInput.click()">
                      📎 选择文件
                  </button>
                  <input 
                      ref="fileInput"
                      type="file" 
                      multiple 
                      @change="onPickFile" 
                      style="display: none;" 
                  />                
                </div>                
              </div>


              <!-- 显示已选文件列表 -->
              <div v-if="uploader.form.files && uploader.form.files.length" class="file-list">
                  <span v-for="(file, idx) in uploader.form.files" :key="idx" class="file-item">
                      {{ file.name }} ({{ formatFileSize(file.size) }})
                  </span>
              </div>
          </div>
            
            <div class="modal-actions">
                <button class="btn-ghost" @click="uploader.open=false">取消</button>
                <button class="btn-primary" @click="submitUpload">确认提交</button>
            </div>
        </div>
    </div>

    <div v-if="ai.open" class="modal-overlay" @click.self="ai.open=false">
        <div class="modal-box ai-box scale-up">
            <div v-if="ai.loading" class="loading-state">
               <div class="spinner"></div>
               <p>AI 正在阅读文档...</p>
            </div>
            <div v-else>
               <h3 class="ai-title">🤖 AI 智能摘要</h3> 
               <div v-html="ai.text" class="ai-content"></div>
               <button class="btn-primary full" @click="ai.open=false">关闭</button>
            </div>
        </div>
    </div>

  </div>
</template>

<style scoped>
/* ====== 设计系统变量 ====== */
.page-container {
    --primary: #1e80ff; /* 掘金蓝/科技蓝 */
    --primary-hover: #0d6efd;
    --bg-page: #f4f5f5;
    --bg-card: #ffffff;
    --text-main: #252933;
    --text-sub: #8a919f;
    --border: #e4e6eb;
    --radius-sm: 4px;
    --radius-md: 8px;
    --radius-lg: 16px;
    --shadow-card: 0 4px 10px rgba(0,0,0,0.05);
    --shadow-hover: 0 8px 20px rgba(0,0,0,0.12);
    
    background-color: var(--bg-page);
    min-height: 100vh;
    padding: 24px 40px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    color: var(--text-main);
}

/* ====== 1. 工具栏 (Modern Toolbar) ====== */
.toolbar {
    background: var(--bg-card);
    border-radius: var(--radius-md);
    padding: 20px;
    margin-bottom: 24px;
    box-shadow: var(--shadow-card);
    border: 1px solid rgba(255,255,255,0.5);
}

.toolbar-top {
    display: flex;
    gap: 20px;
    margin-bottom: 20px;
}

.search-box {
    flex: 1;
    display: flex;
    align-items: center;
    background: #f2f3f5; /* 浅灰背景输入框 */
    border-radius: 4px;
    padding: 4px 4px 4px 16px;
    transition: all 0.3s ease;
    border: 1px solid transparent;
}
.search-box:focus-within {
    background: #fff;
    border-color: var(--primary);
    box-shadow: 0 0 0 2px rgba(30, 128, 255, 0.2);
}
.search-box input {
    flex: 1;
    background: transparent;
    border: none;
    outline: none;
    font-size: 14px;
    color: var(--text-main);
}
.btn-search {
    background: #eaf2ff;
    color: var(--primary);
    border: none;
    padding: 6px 16px;
    border-radius: 4px;
    font-weight: 600;
    cursor: pointer;
    transition: 0.2s;
}
.btn-search:hover { background: var(--primary); color: #fff; }

.toolbar-actions { display: flex; gap: 12px; }

/* 筛选与排序 */
.toolbar-bottom {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-top: 1px solid var(--border);
    padding-top: 16px; /* 增加垂直对齐 */
}

.filter-group { display: flex; align-items: center; gap: 10px; }
.label {  font-size: 14px; font-weight: bold; color: var(--text-main); }

.chips { display: flex; gap: 8px; }
.chip {
    padding: 5px 14px;
    background: transparent;
    color: var(--text-sub);
    border-radius: 16px; /* 胶囊形状 */
    font-size: 14px;
    cursor: pointer;
    transition: all 0.2s;
}
.chip:hover { color: var(--primary); background: #eaf2ff; }
.chip.active {
    background: var(--primary);
    color: #fff;
    font-weight: 500;
    box-shadow: 0 2px 8px rgba(30, 128, 255, 0.3);
}

.sort-select {
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 4px 8px;
    color: var(--text-sub);
    outline: none;
    cursor: pointer;
}

/* 标签面板 */
.tags-panel {
    margin-top: 16px;
    padding-top: 12px;
    border-top: 1px dashed var(--border);
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
}
.tag-capsule {
    font-size: 13px;
    color: var(--primary);
    background: #f1f8ff;
    border: 1px solid #d0e3ff;
    padding: 4px 12px;
    border-radius: 16px;
    cursor: pointer;
    transition: 0.2s;
}
.tag-capsule:hover, .tag-capsule.active {
    background: var(--primary);
    color: #fff;
    border-color: var(--primary);
}

/* ====== 2. 卡片网格 (The Grid) ====== */
.resource-grid {
    display: grid;
    /* 智能响应式：最小宽度280px */
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 20px;
}

.feed-card {
    background: var(--bg-card);
    border-radius: var(--radius-md);
    border: 1px solid var(--border);
    overflow: hidden;
    display: flex;
    flex-direction: column;
    transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
    height: 100%;
    cursor: pointer;
}

/* 悬停时的“上浮”效果 */
.feed-card:hover {
    transform: translateY(-4px);
    box-shadow: var(--shadow-hover);
    border-color: #b3d1ff;
}

/* 封面设计 */
.card-cover {
    height: 150px;
    position: relative;
    background: #f7f8fa;
    cursor: pointer;
    overflow: hidden;
}
.card-cover img { width: 100%; height: 100%; object-fit: cover; transition: transform 0.5s; }
.feed-card:hover .card-cover img { transform: scale(1.05); }

/* 缺省封面 - 颜色编码 */
.cover-placeholder {
    width: 100%; height: 100%;
    display: flex; align-items: center; justify-content: center;
    font-weight: 800; font-size: 24px; letter-spacing: 1px;
    opacity: 0.9;
}
.cover-placeholder[data-type^="ppt"] { background: #fff2e8; color: #ff7d00; }
.cover-placeholder[data-type^="doc"] { background: #eaf2ff; color: #1e80ff; }
.cover-placeholder[data-type^="pdf"] { background: #fff1f0; color: #f5222d; }
.cover-placeholder[data-type^="zip"] { background: #f9f0ff; color: #722ed1; }
.cover-placeholder[data-type="other"] { background: #e0e0e0; color: #666; }

.cover-mask {
    position: absolute; inset: 0;
    background: rgba(0,0,0,0.4);
    backdrop-filter: blur(2px);
    opacity: 0;
    display: flex; align-items: center; justify-content: center;
    transition: 0.3s;
}
.card-cover:hover .cover-mask { opacity: 1; }
.btn-mask {
    background: rgba(255,255,255,0.95);
    border: none; padding: 8px 20px; border-radius: 20px;
    font-weight: 600; color: #333; cursor: pointer;
    transform: translateY(10px); transition: 0.3s;
}
.card-cover:hover .btn-mask { transform: translateY(0); }

.badge-type {
    position: absolute; top: 10px; right: 10px;
    background: rgba(0,0,0,0.6); color: #fff;
    font-size: 10px; padding: 3px 8px; border-radius: 4px;
    font-weight: bold;
}

/* 内容体 */
.card-body {
    flex: 1;
    padding: 16px;
    display: flex; flex-direction: column;
}
.title {
    font-size: 16px; color: var(--text-main); font-weight: 600;
    margin: 0 0 8px 0;
    display: -webkit-box; -webkit-box-orient: vertical; overflow: hidden;
}
.desc {
    font-size: 13px; color: var(--text-sub);
    margin: 0 0 12px 0; height: 38px;
    display: -webkit-box;  -webkit-box-orient: vertical; overflow: hidden;
}
.meta-row {
    margin-top: auto;
    font-size: 12px; color: #c2c8d1;
    display: flex; justify-content: space-between;
}

/* 底部操作 - 文字按钮样式 */
.card-footer {
    padding: 10px 16px;
    border-top: 1px solid #f2f3f5;
    background: #fafafa;
    display: flex; justify-content: space-between; align-items: center;
}
.main-actions, .social-actions { display: flex; gap: 8px; }

.view-stat {
  margin-right: 8px;
  color: var(--text-sub);
  font-size: 14px;
  display: flex;
  align-items: center;
  gap: 4px;
}

/* 文字按钮 */
.action-btn {
    height: 28px;
    padding: 0 12px;
    border-radius: 4px;
    border: none;
    cursor: pointer;
    font-size: 12px;
    display: flex; align-items: center; justify-content: center;
    transition: 0.2s;
    white-space: nowrap;
}
.action-btn.download {
    background: #eaf2ff;
    color: var(--primary);
    font-weight: 500;
}
.action-btn.download:hover {
    background: var(--primary);
    color: white;
}
.action-btn.ai {
    background: #f4f0ff;
    color: #722ed1;
    border: 1px solid #d3adf7;
}
.action-btn.ai:hover {
    background: #722ed1;
    color: white;
    border-color: #722ed1;
}

/* 社交图标按钮 */
.icon-btn {
    background: transparent; border: none; cursor: pointer;
    color: var(--text-sub); font-size: 14px; padding: 4px 8px;
    display: flex; align-items: center; gap: 4px; border-radius: 4px;
}
.icon-btn:hover { background: #e5e6eb; color: var(--text-main); }
.icon-btn.active { color: #f5222d; }

/* ====== 通用按钮 ====== */
.btn-primary {
    background: var(--primary); color: white; border: none;
    padding: 8px 20px; border-radius: 4px; cursor: pointer;
    font-weight: 500; transition: 0.2s;
}
.btn-primary:hover { background: var(--primary-hover); transform: translateY(-1px); }
.btn-ghost {
    background: transparent; color: var(--text-sub); border: 1px solid var(--border);
    padding: 7px 16px; border-radius: 4px; cursor: pointer; transition: 0.2s;
}
.btn-ghost:hover { border-color: var(--primary); color: var(--primary); }

/* ====== 弹窗与分页 (简约风) ====== */
.modal-overlay {
    position: fixed; inset: 0; background: rgba(0,0,0,0.6); backdrop-filter: blur(2px);
    display: flex; align-items: center; justify-content: center; z-index: 1000;
}
.modal-box {
    background: #fff; width: 520px; padding: 24px; border-radius: 12px;
    box-shadow: 0 20px 40px rgba(0,0,0,0.2);
    max-height: 90vh;
    overflow-y: auto;
}
.scale-up { animation: scaleUp 0.3s cubic-bezier(0.165, 0.84, 0.44, 1); }

@keyframes scaleUp { from { transform: scale(0.8); opacity: 0; } to { transform: scale(1); opacity: 1; } }

.form-group { display: flex; gap: 10px; margin-bottom: 12px; }
.input-line, .input-area {
    width: 100%; padding: 10px; border: 1px solid var(--border); border-radius: 4px;
    font-size: 14px; margin-bottom: 12px; box-sizing: border-box;
}
.input-line:focus, .input-area:focus { border-color: var(--primary); outline: none; }

/* 标签区域样式（仿Home.vue） */
.tags-section {
    border: 1px solid #eee;
    border-radius: 6px;
    padding: 16px;
    background: #fafafa;
    margin-bottom: 12px;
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

.file-input-wrapper {
    margin-top: 8px;
}
.file-input-wrapper input[type="file"] {
    width: 100%;
    padding: 8px;
    border: 1px dashed var(--border);
    border-radius: 4px;
    background: #f9f9f9;
}

.file-list {
  margin-top: 8px;
  max-height: 120px;
  overflow-y: auto;
  border: 1px solid #eee;
  border-radius: 4px;
  padding: 8px;
  background: #f9f9f9;
}
.file-item {
  display: block;
  font-size: 12px;
  color: #666;
  padding: 4px 0;
  border-bottom: 1px dashed #ddd;
}
.file-item:last-child {
  border-bottom: none;
}

.modal-actions { display: flex; justify-content: flex-end; gap: 12px; margin-top: 20px; }

/* 分页 */
.pagination { display: flex; justify-content: center; margin-top: 40px; gap: 12px; align-items: center; }
.page-btn {
    border: 1px solid var(--border); background: #fff; padding: 6px 16px; border-radius: 4px;
    cursor: pointer; color: var(--text-sub); transition: 0.2s;
}
.page-btn:hover:not(:disabled) { border-color: var(--primary); color: var(--primary); }
.page-btn:disabled { opacity: 0.5; cursor: not-allowed; }

/* AI 内容 */
.ai-content { background: #f7f9fc; padding: 16px; border-radius: 8px; margin: 16px 0; line-height: 1.6; color: #333; }
.loading-state { text-align: center; padding: 30px; color: var(--text-sub); }
.full { width: 100%; }

/* 空状态 */
.empty-state { text-align: center; padding: 60px 0; color: var(--text-sub); }
.empty-icon { font-size: 48px; margin-bottom: 16px; opacity: 0.5; }

.custom-file-btn {
    background: var(--primary);
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 4px;
    cursor: pointer;
    font-size: 14px;
    transition: background 0.3s ease;
    margin-bottom: 8px;
}
.custom-file-btn:hover {
    background: var(--primary-hover);
}
</style>