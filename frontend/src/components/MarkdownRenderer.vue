<template>
  <div class="markdown-body" v-html="renderedContent"></div>
</template>

<script setup>
import { computed } from 'vue'
import { marked } from 'marked'
import hljs from 'highlight.js'
import 'highlight.js/styles/github.css' // 代码高亮主题（可换成其他如 atom-one-dark）
import 'github-markdown-css/github-markdown.css'

// 配置 marked 使用 highlight.js
marked.setOptions({
  highlight: function(code, lang) {
    if (lang && hljs.getLanguage(lang)) {
      return hljs.highlight(code, { language: lang }).value
    }
    return hljs.highlightAuto(code).value
  }
})

const props = defineProps({
  content: {
    type: String,
    default: ''
  }
})

const renderedContent = computed(() => {
  return props.content ? marked(props.content) : ''
})
</script>

<style scoped>
/* 增强样式，覆盖 github-markdown-css 的部分规则，提升美观度 */
.markdown-body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
  font-size: 16px;
  line-height: 1.7;
  color: #24292e;
  background-color: #ffffff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

/* 标题样式增强 */
.markdown-body h1,
.markdown-body h2,
.markdown-body h3,
.markdown-body h4,
.markdown-body h5,
.markdown-body h6 {
  margin-top: 24px;
  margin-bottom: 16px;
  font-weight: 600;
  line-height: 1.25;
  border-bottom: 1px solid #eaeef2;
  padding-bottom: 0.3em;
}

.markdown-body h1 {
  font-size: 2em;
  border-bottom: 2px solid #0366d6;
}

.markdown-body h2 {
  font-size: 1.5em;
}

.markdown-body h3 {
  font-size: 1.25em;
}

/* 粗体、斜体强调 */
.markdown-body strong {
  color: #0366d6;
  font-weight: 600;
}

.markdown-body em {
  color: #6f42c1;
  font-style: italic;
  background: linear-gradient(120deg, #f9f0ff 0%, #f9f0ff 100%);
  background-repeat: no-repeat;
  background-size: 100% 0.2em;
  background-position: 0 88%;
  transition: background-size 0.25s ease-in;
}

.markdown-body em:hover {
  background-size: 100% 100%;
}

/* 代码块样式 */
.markdown-body pre {
  background-color: #f6f8fa;
  border-radius: 8px;
  padding: 16px;
  overflow: auto;
  font-size: 14px;
  line-height: 1.45;
  border: 1px solid #e1e4e8;
  box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.04);
}

.markdown-body code {
  font-family: 'SF Mono', Monaco, 'Cascadia Code', 'Roboto Mono', Consolas, 'Courier New', monospace;
  font-size: 14px;
  background-color: rgba(27, 31, 35, 0.05);
  border-radius: 4px;
  padding: 0.2em 0.4em;
  color: #d14;
}

.markdown-body pre code {
  background-color: transparent;
  padding: 0;
  color: inherit;
  font-size: 100%;
  word-break: normal;
  white-space: pre;
}

/* 引用块样式 */
.markdown-body blockquote {
  margin: 16px 0;
  padding: 0 1em;
  color: #6a737d;
  border-left: 4px solid #0366d6;
  background-color: #f8f9fa;
  border-radius: 0 8px 8px 0;
  font-style: italic;
}

/* 列表样式 */
.markdown-body ul,
.markdown-body ol {
  padding-left: 2em;
  margin-top: 0;
  margin-bottom: 16px;
}

.markdown-body ul {
  list-style-type: disc;
}

.markdown-body ul ul {
  list-style-type: circle;
}

.markdown-body li {
  margin: 0.25em 0;
}

/* 链接样式 */
.markdown-body a {
  color: #0366d6;
  text-decoration: none;
  border-bottom: 1px dotted #0366d6;
}

.markdown-body a:hover {
  color: #044289;
  border-bottom: 1px solid #044289;
}

/* 表格样式 */
.markdown-body table {
  border-collapse: collapse;
  width: 100%;
  margin: 16px 0;
  font-size: 14px;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.markdown-body table th {
  background-color: #f1f8ff;
  font-weight: 600;
  padding: 8px 12px;
  border: 1px solid #d1d5da;
  text-align: left;
}

.markdown-body table td {
  padding: 8px 12px;
  border: 1px solid #d1d5da;
}

.markdown-body table tr:nth-child(even) {
  background-color: #fafbfc;
}

/* 图片样式 */
.markdown-body img {
  max-width: 100%;
  border-radius: 6px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

/* 水平分割线 */
.markdown-body hr {
  height: 2px;
  background: linear-gradient(90deg, #ccc, #0366d6, #ccc);
  border: 0;
  margin: 24px 0;
}
</style>