<script setup>
  import { ref, reactive, onMounted, onUnmounted } from 'vue'
  import { useRouter } from 'vue-router'
  import { ElMessage } from 'element-plus'
  import { loginApi } from '@/api/public'
  import { useUserStore } from '@/stores/userStore.js'
  import { useChatStore } from '@/stores/askChatStore'  // 引入 store

  const router = useRouter()
  const userStore = useUserStore()
  
  // 登录表单数据
  const loginForm = reactive({
    username: '11',
    password: '11'
  })
  
  // 动画相关变量
  const canvasRef = ref(null)
  let animationId = null
  let animateHeader = true
  let width = 0
  let height = 0
  let points = []
  let target = { x: 0, y: 0 }
  let ctx = null
  
  // 登录处理
  const login = async () => {
    if (!loginForm.username || !loginForm.password) {
      ElMessage.warning('请输入账户和密码')
      return
    }
  
    try {
      const result = await loginApi({
        username: loginForm.username,
        password: loginForm.password,
      })
  
      if (result.code === 1) {
        // 保存用户信息到 Pinia 和 localStorage
        userStore.setUser(result.data)
        // 通知同页的 Layout 立刻刷新认证态
        window.dispatchEvent(new Event('auth:changed'))
        // 跳转
        router.replace('/home')
  
        // 记录用户登录日志（直接调用后端接口）
        try {
          console.log('用户登录成功')
        } catch (error) {
          console.error('记录用户登录日志失败:', error)
        }
  
        // 跳转至对应角色页面
        router.push(`/home`)
        const chatStore = useChatStore()
        chatStore.resetForNewUser() // 重置为新用户的欢迎消息
      } else {
        ElMessage.error('用户或密码不正确')
      }
    } catch (error) {
      console.error('登录失败:', error)
      ElMessage.error('登录失败，请稍后重试')
    }
  }
  
  // 返回入口界面
  const back = () => {
    loginForm.username = ''
    loginForm.password = ''
    router.push(`/home`)
  }
  
  // 动画相关函数
  class Circle {
    constructor(pos, rad) {
      this.pos = pos || null
      this.radius = rad || null
      this.active = 0
    }
  
    draw() {
      if (!this.active || !ctx) return
      ctx.beginPath()
      ctx.arc(this.pos.x, this.pos.y, this.radius, 0, 2 * Math.PI, false)
      ctx.fillStyle = `rgba(156, 217, 249, ${this.active})`
      ctx.fill()
    }
  }
  
  const getDistance = (p1, p2) => {
    return Math.pow(p1.x - p2.x, 2) + Math.pow(p1.y - p2.y, 2)
  }
  
  const initHeader = () => {
    const canvas = canvasRef.value
    if (!canvas) return
    
    width = window.innerWidth
    height = window.innerHeight
    target = { x: width / 2, y: height / 2 }
  
    canvas.width = width
    canvas.height = height
    ctx = canvas.getContext('2d')
  
    // 创建粒子点
    points = []
    for (let x = 0; x < width; x += width / 30) {
      for (let y = 0; y < height; y += height / 30) {
        const px = x + Math.random() * width / 30
        const py = y + Math.random() * height / 30
        const p = { 
          x: px, 
          originX: px, 
          y: py, 
          originY: py,
          vx: 0,
          vy: 0
        }
        points.push(p)
      }
    }
  
    // 为每个点找到最近的5个点
    for (let i = 0; i < points.length; i++) {
      const closest = []
      const p1 = points[i]
      for (let j = 0; j < points.length; j++) {
        const p2 = points[j]
        if (!(p1 === p2)) {
          let placed = false
          for (let k = 0; k < 5; k++) {
            if (!placed) {
              if (closest[k] === undefined) {
                closest[k] = p2
                placed = true
              }
            }
          }
  
          for (let k = 0; k < 5; k++) {
            if (!placed) {
              if (getDistance(p1, p2) < getDistance(p1, closest[k])) {
                closest[k] = p2
                placed = true
              }
            }
          }
        }
      }
      p1.closest = closest
    }
  
    // 为每个点分配一个圆
    for (let i in points) {
      const c = new Circle(points[i], 1.5 + Math.random() * 1.5)
      points[i].circle = c
    }
  }
  
  const drawLines = (p) => {
    if (!p.active || !ctx) return
    for (let i in p.closest) {
      const p2 = p.closest[i]
      if (!p2) continue
      
      // 计算距离和透明度
      const distance = getDistance(p, p2)
      const maxDistance = 10000
      const alpha = Math.max(0, 0.5 * (1 - distance / maxDistance))
      
      if (alpha > 0) {
        ctx.beginPath()
        ctx.moveTo(p.x, p.y)
        ctx.lineTo(p2.x, p2.y)
        ctx.strokeStyle = `rgba(156, 217, 249, ${alpha * p.active})`
        ctx.lineWidth = 0.8
        ctx.stroke()
      }
    }
  }
  
  const updatePoint = (p, deltaTime) => {
    if (!p) return
    
    // 平滑回弹到原点
    const spring = 0.01
    const friction = 0.9
    
    p.vx += (p.originX - p.x) * spring
    p.vy += (p.originY - p.y) * spring
    
    // 鼠标引力
    const mouseDist = getDistance(p, target)
    const maxMouseDist = 40000
    const mouseStrength = 0.0005
    
    if (mouseDist < maxMouseDist) {
      const force = (1 - mouseDist / maxMouseDist) * mouseStrength
      p.vx += (target.x - p.x) * force
      p.vy += (target.y - p.y) * force
    }
    
    // 应用速度和摩擦力
    p.vx *= friction
    p.vy *= friction
    p.x += p.vx * deltaTime * 60
    p.y += p.vy * deltaTime * 60
    
    // 保持粒子在屏幕内
    const margin = 50
    if (p.x < -margin) p.x = width + margin
    if (p.x > width + margin) p.x = -margin
    if (p.y < -margin) p.y = height + margin
    if (p.y > height + margin) p.y = -margin
    
    // 更新粒子活跃度
    const maxActiveDist = 30000
    if (mouseDist < 5000) {
      p.active = 0.5
      p.circle.active = 0.8
    } else if (mouseDist < 15000) {
      p.active = 0.2
      p.circle.active = 0.4
    } else if (mouseDist < maxActiveDist) {
      p.active = 0.05
      p.circle.active = 0.1
    } else {
      p.active = 0
      p.circle.active = 0
    }
  }
  
  let lastTime = 0
  const animate = (currentTime) => {
    if (!lastTime) lastTime = currentTime
    const deltaTime = (currentTime - lastTime) / 1000
    lastTime = currentTime
    
    if (animateHeader && ctx) {
      // 清空画布，但保持透明，这样背景图片就能显示出来
      ctx.clearRect(0, 0, width, height)
      
      // 更新和绘制所有粒子
      for (let i in points) {
        updatePoint(points[i], deltaTime)
        drawLines(points[i])
        points[i].circle.draw()
      }
    }
    
    animationId = requestAnimationFrame(animate)
  }
  
  const mouseMove = (e) => {
    let posx = 0, posy = 0
    if (e.pageX || e.pageY) {
      posx = e.pageX
      posy = e.pageY
    } else if (e.clientX || e.clientY) {
      posx = e.clientX + document.body.scrollLeft + document.documentElement.scrollLeft
      posy = e.clientY + document.body.scrollTop + document.documentElement.scrollTop
    }
    target.x = posx
    target.y = posy
  }
  
  const resize = () => {
    width = window.innerWidth
    height = window.innerHeight
    if (canvasRef.value) {
      canvasRef.value.width = width
      canvasRef.value.height = height
    }
  }
  
  // 组件生命周期
  onMounted(() => {
    initHeader()
    animationId = requestAnimationFrame(animate)
    window.addEventListener('mousemove', mouseMove)
    window.addEventListener('resize', resize)
    
    // 添加随机粒子运动
    setInterval(() => {
      if (points.length > 0) {
        const randomPoint = points[Math.floor(Math.random() * points.length)]
        if (randomPoint) {
          randomPoint.vx += (Math.random() - 0.5) * 10
          randomPoint.vy += (Math.random() - 0.5) * 10
        }
      }
    }, 3000)
  })
  
  onUnmounted(() => {
    if (animationId) {
      cancelAnimationFrame(animationId)
    }
    window.removeEventListener('mousemove', mouseMove)
    window.removeEventListener('resize', resize)
  })
  </script>
  
  <template>
    <div class="container">
      <div class="background-animation">
        <canvas ref="canvasRef" class="canvas"></canvas>
      </div>
      
      <div class="login-container">
        <div class="logo_box">
          <h3>{{ $t('login.title') }}</h3>
          <div class="logon_inof">
            <div class="input_outer">
              <span class="u_user"></span>
              <input 
                v-model="loginForm.username" 
                class="text" 
                type="text"
                placeholder="请输入账户">
            </div>
            <div class="input_outer">
              <span class="us_uer"></span>
              <input 
                v-model="loginForm.password" 
                class="text" 
                type="password" 
                placeholder="请输入密码">
            </div>
            <div class="mb2">
              <a class="act-but submit login-btn" href="javascript:;" @click="login">
                登录
              </a>
            </div>
            <div class="mb2">
              <a class="act-but submit back-btn" href="javascript:;" @click="back">
                返回
              </a>
            </div>
            <div class="register-link">
              <span style="color: aqua;">还没有账号？</span>
              <router-link to="/register" class="link">立即注册</router-link>
              <br>
              <router-link to="/forgot-password" class="forgotLink">忘记密码？</router-link>
            </div>
          </div>
        </div>
      </div>
    </div>
  </template>
  
  <style scoped>
  .container {
    position: fixed;
    top: 0;
    left: 0;
    width: 100vw;
    height: 100vh;
    overflow: hidden;
    display: flex;
    justify-content: center;
    align-items: center;
    background-image: url('../assets/login_bg.jpg');
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
  }
  
  .background-animation {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    z-index: 1;
  }
  
  .canvas {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    z-index: 1;
  }
  
  .login-container {
    position: relative;
    z-index: 2;
    display: flex;
    justify-content: center;
    align-items: center;
    width: 100%;
    height: 100%;
  }
  
  /* 登录框样式 - 完全透明 */
  .logo_box {
    width: 400px;
    height: 500px;
    padding: 35px;
    color: #EEE;
    position: relative;
    background: transparent !important;
    backdrop-filter: none !important;
    -webkit-backdrop-filter: none !important;
  }
  
  .logo_box::before {
    display: none !important;
  }
  
  .logo_box h3 {
    text-align: center;
    height: 20px;
    font: 24px "microsoft yahei", Helvetica, Tahoma, Arial, "Microsoft jhengHei", sans-serif;
    color: #FFFFFF;
    line-height: 20px;
    padding: 0 0 35px 0;
    margin: 0;
    text-shadow: 0 0 10px rgba(156, 217, 249, 0.5);
    font-weight: 300;
    letter-spacing: 2px;
  }
  
  .forms {
    width: 280px;
    height: 485px;
  }
  
  .logon_inof {
    width: 100%;
    min-height: 450px;
    padding-top: 35px;
    position: relative;
  }
  
  .input_outer {
    height: 46px;
    padding: 0 5px;
    margin-bottom: 30px;
    border-radius: 50px;
    position: relative;
    border: 1px solid rgba(156, 217, 249, 0.3) !important;
    background: rgba(255, 255, 255, 0.05);
    transition: all 0.3s ease;
  }
  
  .input_outer:hover {
    border-color: rgba(156, 217, 249, 0.6) !important;
    box-shadow: 0 0 15px rgba(156, 217, 249, 0.2);
  }
  
  .input_outer:focus-within {
    border-color: rgba(156, 217, 249, 0.9) !important;
    box-shadow: 0 0 20px rgba(156, 217, 249, 0.4);
    background: rgba(255, 255, 255, 0.08);
  }
  
  .u_user {
    width: 25px;
    height: 25px;
    position: absolute;
    margin: 10px 13px;
    z-index: 2;
    background: linear-gradient(45deg, #9cd9f9, #4da6ff);
    -webkit-mask: url('@/assets/login_ico.png') -125px 0 no-repeat;
    mask: url('@/assets/login_ico.png') -125px 0 no-repeat;
    -webkit-mask-size: 150px 60px;
    mask-size: 150px 60px;
  }
  
  .us_uer {
    width: 25px;
    height: 25px;
    position: absolute;
    margin: 10px 13px;
    z-index: 2;
    background: linear-gradient(45deg, #9cd9f9, #4da6ff);
    -webkit-mask: url('@/assets/login_ico.png') -125px -34px no-repeat;
    mask: url('@/assets/login_ico.png') -125px -34px no-repeat;
    -webkit-mask-size: 150px 60px;
    mask-size: 150px 60px;
  }
  
  .l-login {
    position: absolute;
    z-index: 1;
    left: 50px;
    top: 0;
    height: 46px;
    font: 14px "microsoft yahei", Helvetica, Tahoma, Arial, "Microsoft jhengHei";
    line-height: 46px;
  }
  
  .text {
    width: 220px;
    height: 46px;
    outline: none;
    display: inline-block;
    font: 16px "microsoft yahei", Helvetica, Tahoma, Arial, "Microsoft jhengHei";
    margin-left: 50px;
    border: none;
    background: transparent;
    line-height: 46px;
    color: #FFFFFF !important;
    padding: 0;
    letter-spacing: 1px;
  }
  
  .text::placeholder {
    color: rgba(156, 217, 249, 0.6);
    font-size: 14px;
  }
  
  /* 按钮样式 */
  .mb2 {
    margin-bottom: 20px;
  }
  
  .mb2 a {
    text-decoration: none;
    outline: none;
    cursor: pointer;
    display: block;
  }
  
  .submit {
    padding: 15px;
    margin-top: 20px;
    display: block;
  }
  
  .act-but {
    line-height: 20px;
    text-align: center;
    font-size: 20px;
    border-radius: 50px;
    background: linear-gradient(90deg, rgba(156, 217, 249, 0.2), rgba(0, 150, 230, 0.3));
    border: 1px solid rgba(156, 217, 249, 0.4);
    color: #FFFFFF;
    transition: all 0.3s ease;
    font-weight: 300;
    letter-spacing: 2px;
    position: relative;
    overflow: hidden;
  }
  
  .act-but::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
    transition: 0.5s;
  }
  
  .act-but:hover {
    background: linear-gradient(90deg, rgba(156, 217, 249, 0.3), rgba(0, 150, 230, 0.4));
    border-color: rgba(156, 217, 249, 0.7);
    box-shadow: 0 0 20px rgba(156, 217, 249, 0.3);
    transform: translateY(-2px);
  }
  
  .act-but:hover::before {
    left: 100%;
  }
  
  .back-btn {
    background: linear-gradient(90deg, rgba(102, 102, 102, 0.2), rgba(68, 68, 68, 0.3));
    border: 1px solid rgba(255, 255, 255, 0.3);
  }
  
  .back-btn:hover {
    background: linear-gradient(90deg, rgba(102, 102, 102, 0.3), rgba(68, 68, 68, 0.4));
    border-color: rgba(255, 255, 255, 0.5);
    box-shadow: 0 0 15px rgba(255, 255, 255, 0.2);
  }
  
  /* 注册链接 */
  .register-link {
    text-align: center;
    margin-top: 20px;
    color: rgba(13, 154, 231, 0.7);
    font-size: 13px;
    text-shadow: 0 0 5px rgba(156, 217, 249, 0.3);
  }
  
  /* 响应式设计 */
  @media (max-width: 480px) {
    .logo_box {
      width: 90%;
      min-width: 300px;
      height: auto;
      min-height: 400px;
      padding: 25px;
    }
    
    .logo_box h3 {
      font-size: 20px;
    }
    
    .input_outer {
      height: 40px;
    }
    
    .text {
      height: 40px;
      line-height: 40px;
      font-size: 14px;
    }
    
    .u_user, .us_uer {
      margin: 7px 13px;
    }
    
    .act-but {
      font-size: 18px;
      padding: 12px;
    }
  }
  
  /* 确保登录框完全透明 */
  .logo_box, .logon_inof, .input_outer {
    background: transparent !important;
  }
  
  .input_outer input {
    background: transparent !important;
  }

  .link{
    color: aqua;
  }

  .forgot-password {
  text-align: right;
  margin-top: 10px;
}
  .forgotLink {
    color: #1e80ff;
    text-decoration: none;
    font-size: 14px;
  }
  .forgotLink:hover {
    text-decoration: underline;
  }
  </style>