<template>
  <div id="container">
    <div class="forgot-form page-transition">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px" label-position="top">
        <p class="title">{{ $t('forgotPassword.title') }}</p>

        <el-form-item :label="$t('forgotPassword.username')" prop="username">
          <el-input v-model="form.username" :placeholder="$t('forgotPassword.username')" clearable />
        </el-form-item>

        <el-form-item :label="$t('forgotPassword.identifier')" prop="identifier">
          <el-input v-model="form.identifier" :placeholder="$t('forgotPassword.identifier')" clearable />
        </el-form-item>

        <el-form-item :label="$t('forgotPassword.captcha')" prop="code">
          <div style="display: flex; align-items: center;">
            <el-input v-model="form.code" :placeholder="$t('forgotPassword.captcha')" style="width: 200px" />
            <span class="captcha-box">{{ generatedCode }}</span>
            <el-button type="text" @click="refreshCaptcha" style="margin-left: 8px;">{{ $t('forgotPassword.refresh') }}</el-button>
          </div>
        </el-form-item>

        <el-form-item :label="$t('forgotPassword.newPassword')" prop="newPassword">
          <el-input v-model="form.newPassword" type="password" show-password :placeholder="$t('forgotPassword.newPassword')" />
        </el-form-item>

        <el-form-item :label="$t('forgotPassword.confirmPassword')" prop="confirmPassword">
          <el-input v-model="form.confirmPassword" type="password" show-password :placeholder="$t('forgotPassword.confirmPassword')" />
        </el-form-item>

        <div class="button-group">
          <el-button class="login-button back-btn" @click="goBack">{{ $t('forgotPassword.backToLogin') }}</el-button>
          <el-button class="login-button login-btn" type="primary" @click="submit" :loading="loading">{{ $t('forgotPassword.resetBtn') }}</el-button>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { resetApi } from '@/api/public'

const router = useRouter()
const loading = ref(false)
const formRef = ref()

const generatedCode = ref('')

const generateCaptcha = () => {
  let code = ''
  for (let i = 0; i < 4; i++) {
    code += Math.floor(Math.random() * 10)
  }
  generatedCode.value = code
}

const refreshCaptcha = () => {
  generateCaptcha()
}

const form = reactive({
  username: '',
  identifier: '',
  code: '',
  newPassword: '',
  confirmPassword: ''
})

const validatePass = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请输入新密码'))
  } else {
    if (form.confirmPassword !== '') {
      formRef.value?.validateField('confirmPassword')
    }
    callback()
  }
}
const validatePass2 = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请再次输入新密码'))
  } else if (value !== form.newPassword) {
    callback(new Error('两次输入密码不一致'))
  } else {
    callback()
  }
}

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  identifier: [
    { required: true, message: '请输入手机号或邮箱', trigger: 'blur' }
  ],
  code: [
    { required: true, message: '请输入验证码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== generatedCode.value) {
          callback(new Error('验证码错误'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ],
  newPassword: [
    { validator: validatePass, trigger: 'blur' },
    { min: 6, max: 32, message: '长度 6~32 个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    { validator: validatePass2, trigger: 'blur' }
  ]
}

const submit = async () => {
  await formRef.value?.validate()
  loading.value = true
  try {
    const res = await resetApi({
      username: form.username,
      identifier: form.identifier,
      code: '1',
      newPassword: form.newPassword
    })
    if (res.code === 1) {
      ElMessage.success('密码重置成功，请使用新密码登录')
      router.push('/login')
    } else {
      ElMessage.error(res.msg || '重置失败，请检查信息')
    }
  } catch (error) {
    console.error(error)
    ElMessage.error('网络错误')
  } finally {
    loading.value = false
  }
}

const goBack = () => {
  router.push('/login')
}

onMounted(() => {
  generateCaptcha()
})
</script>

<style scoped>
/* 你的原有样式保持不变 */
</style>

<style scoped>
#container {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 24px 12px;
  background-image: url("@/assets/login_bg.jpg");
}
.forgot-form {
  width: 460px;
  border-radius: 12px;
  border: 1px solid var(--border-color, #e5e7eb);
  background: #fff;
  padding: 32px 28px;
  box-shadow: 0 6px 20px rgba(0,0,0,0.08);
}
.title {
  margin: 0 0 24px;
  font-size: 20px;
  font-weight: 700;
  text-align: center;
  color: var(--text-color, #111);
}
.el-form-item {
  margin-bottom: 16px;
}
:deep(.el-input__wrapper) {
  border-radius: 8px;
  box-shadow: 0 0 0 1px #d1d5db inset;
}
:deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1px #9ca3af inset;
}
:deep(.is-focus .el-input__wrapper) {
  box-shadow: 0 0 0 2px #1e80ff inset;
}
.captcha-box {
  display: inline-block;
  width: 80px;
  height: 36px;
  line-height: 36px;
  text-align: center;
  background: #f0f0f0;
  border: 1px solid #d1d5db;
  border-radius: 4px;
  margin-left: 8px;
  font-weight: bold;
  letter-spacing: 2px;
  user-select: none;
}
.button-group {
  display: flex;
  gap: 10px;
  margin-top: 8px;
}
.login-button {
  flex: 1;
  height: 40px;
  border-radius: 8px;
  font-size: 15px;
}
.login-btn {
  background: #1e80ff;
  border-color: #1e80ff;
  color: #fff;
}
.login-btn:hover {
  background: #0b5ed7;
  border-color: #0b5ed7;
}
.back-btn {
  background: #f5f7fa;
  color: #111;
  border-color: #e5e7eb;
}
.back-btn:hover { background: #e5e7eb; }
</style>