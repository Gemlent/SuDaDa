<!-- /src/views/Reset.vue -->
<template>
  <div id="container">
    <div class="reset-form page-transition">
      <p class="title">{{ $t('reset.title') }}</p>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px">
        <el-form-item :label="$t('reset.username')" prop="username">
          <el-input v-model="form.username" :placeholder="$t('reset.username')" clearable />
        </el-form-item>

        <el-form-item :label="$t('reset.oldPassword')" prop="oldPassword">
          <el-input v-model="form.oldPassword" type="password" show-password :placeholder="$t('reset.oldPassword')" />
        </el-form-item>

        <el-form-item :label="$t('reset.newPassword')" prop="newPassword">
          <el-input v-model="form.newPassword" type="password" show-password :placeholder="$t('reset.newPassword')" />
        </el-form-item>

        <el-form-item :label="$t('reset.confirmPassword')" prop="confirmPwd">
          <el-input v-model="form.confirmPwd" type="password" show-password :placeholder="$t('reset.confirmPassword')" />
        </el-form-item>

        <div class="button-group">
          <el-button class="btn back-btn" @click="back">{{ $t('reset.backBtn') }}</el-button>
          <el-button class="btn primary" type="primary" @click="submit">{{ $t('reset.submitBtn') }}</el-button>
        </div>
      </el-form>

      <div class="hint">
        <span>{{ $t('reset.hint') }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/userStore'

const router = useRouter()
const userStore = useUserStore()

const formRef = ref()
const form = reactive({
  username: '',
  oldPassword: '',
  newPassword: '',
  confirmPwd: ''
})
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  oldPassword: [{ required: true, message: '请输入旧密码', trigger: 'blur' }],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, max: 32, message: '长度 6~32 个字符', trigger: 'blur' }
  ],
  confirmPwd: [
    { required: true, message: '请再次输入新密码', trigger: 'blur' },
    {
      validator: (_, v, cb) => {
        if (!v) return cb(new Error('请再次输入新密码'))
        if (v !== form.newPassword) return cb(new Error('两次输入的密码不一致'))
        cb()
      },
      trigger: 'blur'
    }
  ]
}

const submit = async () => {
  await formRef.value?.validate()
  try {
    // 调用实际API
    // const res = await resetByOldPwdApi({ ... })
    // if (res.code === 1) { ... }
    ElMessage.success('（演示）密码修改成功，请重新登录')
    userStore.clearUser?.()
    window.dispatchEvent(new Event('auth:changed'))
    router.replace('/login')
  } catch (e) {
    console.error(e)
    ElMessage.error('修改失败，请稍后重试')
  }
}

const back = () => router.push('/login')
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
.reset-form {
  width: 460px;
  border-radius: 12px;
  border: 1px solid #e5e7eb;
  background: #fff;
  padding: 28px 24px;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.08);
}

.title {
  margin: 2px 0 18px;
  font-size: 20px;
  font-weight: 700;
  text-align: center;
  color: #111;
}

/* 表单状态 */
.el-form-item {
  margin-bottom: 16px;
}

:deep(.el-form-item__label) {
  color: #444;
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

/* 按钮组 */
.button-group {
  display: flex;
  gap: 10px;
  margin-top: 6px;
}

.btn {
  flex: 1;
  height: 40px;
  border-radius: 8px;
  font-size: 15px;
}

.primary {
  background: #1e80ff;
  border-color: #1e80ff;
  color: #fff;
}

.back-btn {
  background: #f5f7fa;
  color: #111;
  border-color: #e5e7eb;
}

.back-btn:hover {
  background: #e5e7eb;
}

/* 底部提示 */
.hint {
  text-align: center;
  margin-top: 12px;
  color: #6b7280;
  font-size: 13px;
}
</style>
