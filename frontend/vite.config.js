import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue(),
    vueDevTools(),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    },
  },
  server: {
    host: '127.0.0.1',
    port: 5173,
    allowedHosts: [
      'tas.natapp1.cc',
    ],
    proxy: {
      // 捕获所有以 /api 开头的请求
      '/api': {
        target: 'http://localhost:5000', // 1. 修改这里：指向 Flask 的端口
        secure: false,
        changeOrigin: true,
        // 2. 保持这个重写逻辑不变：去除 /api 前缀
        // 这意味着前端 /api/login -> 后端 /login (匹配 Auth 模块)
        // 前端 /api/resource -> 后端 /resource (匹配 Resource 模块)
        rewrite: (path) => path.replace(/^\/api/, ''), 
      }
    }
  }
})