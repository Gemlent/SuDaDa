<template>
  <div id="container">
    <div class="register-form page-transition">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px" label-position="top">
        <p class="title">{{ $t('register.title') }}</p>

        <!-- 基础信息 -->
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item :label="$t('register.username')" prop="username">
              <el-input v-model="form.username" :placeholder="$t('register.usernamePlaceholder')" clearable />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item :label="$t('register.name')" prop="name">
              <el-input v-model="form.name" :placeholder="$t('register.namePlaceholder')" clearable />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item :label="$t('register.password')" prop="password">
              <el-input v-model="form.password" type="password" show-password :placeholder="$t('register.passwordPlaceholder')" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item :label="$t('register.confirmPwd')" prop="confirmPwd">
              <el-input v-model="form.confirmPwd" type="password" show-password :placeholder="$t('register.confirmPwdPlaceholder')" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item :label="$t('register.email')" prop="email">
              <el-input v-model="form.email" :placeholder="$t('register.emailPlaceholder')" clearable />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item :label="$t('register.phone')" prop="phone">
              <el-input v-model="form.phone" :placeholder="$t('register.phonePlaceholder')" clearable />
            </el-form-item>
          </el-col>
        </el-row>

        <!-- 个人扩展信息 -->
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item :label="$t('register.location')" prop="location">
              <el-input v-model="form.location" :placeholder="$t('register.locationPlaceholder')" clearable />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item :label="$t('register.role')" prop="role">
              <el-input v-model="form.role" :placeholder="$t('register.rolePlaceholder')" clearable />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item :label="$t('register.company')" prop="company">
              <el-input v-model="form.company" :placeholder="$t('register.companyPlaceholder')" clearable />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item :label="$t('register.education')" prop="education">
              <el-input v-model="form.education" :placeholder="$t('register.educationPlaceholder')" clearable />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item :label="$t('register.wechat')" prop="wechat">
          <el-input v-model="form.wechat" :placeholder="$t('register.wechatPlaceholder')" clearable />
        </el-form-item>

        <el-form-item :label="$t('register.introduction')" prop="introduction">
          <el-input v-model="form.introduction" type="textarea" :rows="3" :placeholder="$t('register.introductionPlaceholder')" clearable />
        </el-form-item>

        <!-- 可选字段 -->
        <el-form-item :label="$t('register.avatar')" prop="avatar">
          <el-input v-model="form.avatar" :placeholder="$t('register.avatarPlaceholder')" clearable />
        </el-form-item>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item :label="$t('register.website')" prop="website">
              <el-input v-model="form.website" :placeholder="$t('register.websitePlaceholder')" clearable />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item :label="$t('register.github')" prop="github">
              <el-input v-model="form.github" :placeholder="$t('register.githubPlaceholder')" clearable />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item prop="agree">
          <el-checkbox v-model="form.agree">
            {{ $t('register.agree') }}
            <a class="link" href="/agreements/user" target="_blank">{{ $t('register.userAgreement') }}</a>
            {{ $t('register.and') }}
            <a class="link" href="/agreements/privacy" target="_blank">{{ $t('register.privacyPolicy') }}</a>
          </el-checkbox>
        </el-form-item>

        <div class="button-group">
          <el-button class="login-button back-btn" @click="backToLogin">{{ $t('register.backToLogin') }}</el-button>
          <el-button class="login-button forgot-btn" @click="reset">{{ $t('register.clearBtn') }}</el-button>
          <el-button class="login-button login-btn" type="primary" @click="register" :loading="loading">{{ $t('register.registerBtn') }}</el-button>
        </div>

        <div class="register-link">
          <span>{{ $t('register.hasAccount') }}</span>
          <router-link to="/login" class="link">{{ $t('register.goLogin') }}</router-link>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { registerApi } from '@/api/public'
import { useUserStore } from '@/stores/userStore'

const router = useRouter()
const userStore = useUserStore()
const loading = ref(false)

const formRef = ref()
const form = reactive({
  username: '',
  password: '',
  confirmPwd: '',
  email: '',
  phone: '',
  name: '',
  location: '',
  role: '',
  company: '',
  education: '',
  wechat: '',
  avatar: '',
  website: '',
  github: '',
  introduction: '',
  agree: false
})

// 自定义校验
const validatePass = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请输入密码'))
  } else {
    if (form.confirmPwd !== '') {
      formRef.value?.validateField('confirmPwd')
    }
    callback()
  }
}
const validatePass2 = (rule, value, callback) => {
  if (value === '') {
    callback(new Error('请再次输入密码'))
  } else if (value !== form.password) {
    callback(new Error('两次输入密码不一致'))
  } else {
    callback()
  }
}

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '长度 3~20 个字符', trigger: 'blur' },
    { pattern: /^[a-zA-Z0-9_\-]+$/, message: '仅限字母/数字/下划线/中划线', trigger: 'blur' }
  ],
  password: [
    { validator: validatePass, trigger: 'blur' },
    { min: 6, max: 32, message: '长度 6~32 个字符', trigger: 'blur' }
  ],
  confirmPwd: [
    { validator: validatePass2, trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '邮箱格式不正确', trigger: 'blur' }
  ],
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '手机号格式不正确', trigger: 'blur' }
  ],
  name: [
    { required: true, message: '请输入姓名', trigger: 'blur' }
  ],
  location: [
    { required: true, message: '请输入所在地', trigger: 'blur' }
  ],
  role: [
    { required: true, message: '请输入角色/职位', trigger: 'blur' }
  ],
  company: [
    { required: true, message: '请输入公司/组织', trigger: 'blur' }
  ],
  education: [
    { required: true, message: '请输入教育背景', trigger: 'blur' }
  ],
  wechat: [
    { required: true, message: '请输入微信号', trigger: 'blur' }
  ],
  avatar: [
    { type: 'url', message: '请输入正确的URL地址', trigger: 'blur', required: false }
  ],
  website: [
    { type: 'url', message: '请输入正确的URL地址', trigger: 'blur', required: false }
  ],
  agree: [
    {
      validator: (_, v, cb) => v ? cb() : cb(new Error('请先阅读并同意协议')), trigger: 'change'
    }
  ],
  introduction: [
    { max: 255, message: '简介不能超过255个字符', trigger: 'blur' }
  ]
}

const register = async () => {
  await formRef.value?.validate()
  loading.value = true
  try {
    const payload = {
      username: form.username,
      password: form.password,
      email: form.email,
      phone: form.phone,
      name: form.name,
      location: form.location,
      role: form.role,
      company: form.company,
      education: form.education,
      wechat: form.wechat,
      avatar: form.avatar || undefined,
      website: form.website || undefined,
      github: form.github || undefined,
      introduction: form.introduction || undefined
    }
    const res = await registerApi(payload)
    if (res?.code === 1) {
      userStore.setUser(res.data)
      window.dispatchEvent(new Event('auth:changed'))
      ElMessage.success('注册成功，已为你自动登录')
      router.replace('/home')
    } else {
      ElMessage.error(res?.msg || '注册失败，请稍后重试')
    }
  } catch (e) {
    console.error('注册失败：', e)
    ElMessage.error('注册失败，请稍后重试')
  } finally {
    loading.value = false
  }
}

const backToLogin = () => {
  router.push('/login')
}

const reset = () => {
  formRef.value?.resetFields()
}
</script>

<style scoped>
#container {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 24px 12px;
  background-image: url("@/assets/login_bg.jpg");
}
.register-form {
  width: 700px;
  max-width: 96vw;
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
.link {
  color: #1e80ff;
  cursor: pointer;
  text-decoration: none;
}
.link:hover { opacity: .9; }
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
.register-link {
  text-align: center;
  margin-top: 14px;
  color: #6b7280;
  font-size: 13px;
}
</style>