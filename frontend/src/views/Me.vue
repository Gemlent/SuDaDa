<template>
  <div class="me-page">
    <div class="blob blob-1"></div>
    <div class="blob blob-2"></div>

    <section class="hero container">
      <div class="hero-card glass-card fade-in-up">
        <div class="hero-content">
          <div class="avatar-wrapper">
            <img class="avatar" :src="userInfo.avatar || defaultAvatar" alt="avatar" />
            <div class="status-badge" v-if="userInfo.role">✨ {{ userInfo.role }}</div>
          </div>
          <div class="hero-info">
            <h1 class="gradient-text">{{ userInfo.name || userInfo.username }}</h1>
            <p class="subtitle">{{ userInfo.introduction || $t('me.noIntro') }}</p>
            
            <div class="chips">
              <span class="chip" v-if="userInfo.location">📍 {{ userInfo.location }}</span>
              <span class="chip" v-if="userInfo.company">💼 {{ userInfo.company }}</span>
              <span class="chip" v-if="userInfo.education">🎓 {{ userInfo.education }}</span>
            </div>

            <div class="links">
              <a class="btn outline" v-if="userInfo.github" :href="'https://github.com/' + userInfo.github" target="_blank">
                GitHub ↗
              </a>
              <a class="btn outline" v-if="userInfo.website" :href="userInfo.website" target="_blank">
                {{ $t('me.personalHomepage') }} ↗
              </a>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section id="about" class="container scroll-offset">
      <h2 class="section-title">💡 {{ $t('me.about') }}</h2>
      <div class="card glass-card">
        <p class="about-text">
          {{ userInfo.introduction || $t('me.noIntro') }}
        </p>
      </div>
    </section>

    <section id="contact" class="container scroll-offset">
      <h2 class="section-title">📬 {{ $t('me.contact') }}</h2>
      <div class="contact-card glass-card">
        <div class="contact-links">
          <a class="contact-btn email" v-if="userInfo.email">
            📨 {{ $t('me.email') }}: {{ userInfo.email }}
          </a>
          <a class="contact-btn wechat" v-if="userInfo.wechat">
            💬 {{ $t('me.wechat') }}: {{ userInfo.wechat }}
          </a>
          <div class="contact-btn phone" v-if="userInfo.phone">
            📞 {{ $t('me.phone') }}: {{ userInfo.phone }}
          </div>
        </div>
      </div>
    </section>

    <footer class="footer">
      <p>© {{ new Date().getFullYear() }} {{ userInfo.name || userInfo.username }} · {{ $t('me.personalHomepage') }}</p>
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getUserInfo } from '@/api/user'

const defaultAvatar = 'https://api.dicebear.com/7.x/initials/svg?seed=U'
const userInfo = ref({})

onMounted(async () => {
  try {
    const res = await getUserInfo()
    if (res.code === 1) {
      userInfo.value = res.data
      console.log(userInfo.value)
    } else {
      console.error('获取用户信息失败', res.msg)
    }
  } catch (error) {
    console.error('请求用户信息异常', error)
  }
})
</script>

<style scoped>
/* 所有样式限定在 .me-page 下，避免影响全局 */
.me-page {
  --primary: #6366f1;
  --secondary: #a855f7;
  --text-main: #1f2937;
  --text-muted: #6b7280;
  --bg-color: #f8fafc;
  --card-bg: rgba(255, 255, 255, 0.7);
  --nav-height: 64px;
  position: relative;
  min-height: 100vh;
  background-color: var(--bg-color);
  color: var(--text-main);
  line-height: 1.6;
}

/* 背景装饰球 */
.blob {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  z-index: -1;
  opacity: 0.6;
}
.blob-1 {
  top: -100px;
  left: -100px;
  width: 500px;
  height: 500px;
  background: radial-gradient(circle, #e0c3fc 0%, #8ec5fc 100%);
}
.blob-2 {
  bottom: 0;
  right: -100px;
  width: 400px;
  height: 400px;
  background: radial-gradient(circle, #ffdee9 0%, #b5fffc 100%);
}

.container {
  max-width: 1024px;
  margin: 0 auto;
  padding: 20px 24px;
}

.glass-card {
  background: var(--card-bg);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.5);
  border-radius: 24px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  padding: 20px 15px;
  margin-bottom: 40px;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}
.glass-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.08);
}

.section-title {
  font-size: 1.5rem;
  font-weight: 700;
  margin-bottom: 24px;
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--text-main);
}

/* Hero Section */
.hero {
  margin-top: 15px;
}
.hero-content {
  display: flex;
  align-items: center;
  gap: 40px;
}
.avatar-wrapper {
  position: relative;
}
.avatar {
  width: 140px;
  height: 140px;
  border-radius: 50%;
  border: 4px solid #fff;
  box-shadow: 0 8px 24px rgba(99, 102, 241, 0.2);
}
.status-badge {
  position: absolute;
  bottom: 5px;
  right: 0;
  background: #fff;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 0.8rem;
  font-weight: 600;
  box-shadow: 0 4px 10px rgba(0,0,0,0.1);
  animation: float 3s ease-in-out infinite;
}
@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-5px); }
}

.gradient-text {
  font-size: 2.5rem;
  font-weight: 800;
  background: linear-gradient(135deg, var(--primary), var(--secondary));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin-bottom: 10px;
  line-height: 1.2;
}
.subtitle {
  font-size: 1.1rem;
  color: var(--text-muted);
  margin-bottom: 20px;
}
.chips {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 24px;
}
.chip {
  background: rgba(99, 102, 241, 0.1);
  color: var(--primary);
  padding: 6px 14px;
  border-radius: 20px;
  font-size: 0.9rem;
  font-weight: 500;
}
.links {
  display: flex;
  gap: 12px;
}

/* 按钮样式 */
.btn {
  padding: 10px 20px;
  border-radius: 12px;
  font-weight: 600;
  text-decoration: none;
  transition: all 0.2s;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: none;
  cursor: pointer;
}
.btn.primary {
  background: var(--primary);
  color: #fff;
  box-shadow: 0 4px 14px rgba(99, 102, 241, 0.4);
}
.btn.primary:hover {
  background: #4f46e5;
  transform: translateY(-2px);
}
.btn.outline {
  background: transparent;
  border: 1px solid #e5e7eb;
  color: var(--text-main);
}
.btn.outline:hover {
  border-color: var(--primary);
  color: var(--primary);
}

/* 联系区域 */
.contact-links {
  display: flex;
  gap: 20px;
  margin-top: 20px;
  flex-wrap: wrap;
}
.contact-btn {
  flex: 1 1 200px;
  padding: 20px;
  border-radius: 16px;
  text-align: center;
  text-decoration: none;
  font-weight: 600;
  transition: all 0.3s;
  border: 1px solid rgba(0,0,0,0.05);
}
.contact-btn.email {
  background: #eff6ff;
  color: #2563eb;
}
.contact-btn.email:hover {
  background: #dbeafe;
}
.contact-btn.wechat {
  background: #f0fdf4;
  color: #16a34a;
}
.contact-btn.wechat:hover {
  background: #dcfce7;
}
.contact-btn.phone {
  background: #f3f4f6;
  color: #4b5563;
}

.contact-btn.phone:hover {
  background: #e2e4ea75;
}

/* 底部 */
.footer {
  text-align: center;
  padding: 40px 0;
  color: var(--text-muted);
  font-size: 0.9rem;
  border-top: 1px solid rgba(0,0,0,0.05);
}

/* 响应式 */
@media (max-width: 768px) {
  .hero-content {
    flex-direction: column;
    text-align: center;
  }
  .links, .chips {
    justify-content: center;
  }
  .gradient-text {
    font-size: 2rem;
  }
  .contact-links {
    flex-direction: column;
  }
}
</style>