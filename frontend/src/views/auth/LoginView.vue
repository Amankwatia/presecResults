<script setup>
import { LogIn } from '@lucide/vue'
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { useAuthStore } from '../../stores/authStore'

const authStore = useAuthStore()
const route = useRoute()
const router = useRouter()

const form = reactive({
  email: '',
  password: '',
})
const errorMessage = ref('')
const isSubmitting = ref(false)

async function submitLogin() {
  errorMessage.value = ''
  isSubmitting.value = true

  try {
    const user = await authStore.login(form)
    const fallback = user.role === 'admin' ? '/admin/dashboard' : '/teacher/dashboard'
    await router.push(route.query.redirect || fallback)
  } catch (error) {
    errorMessage.value =
      error.response?.data?.detail || 'Login failed. Please check your email and password.'
  } finally {
    isSubmitting.value = false
  }
}
</script>

<template>
  <form class="d-grid gap-3" @submit.prevent="submitLogin">
    <div>
      <p class="auth-kicker small mb-2">Student Results</p>
      <h1 class="h3 mb-0">Sign in</h1>
    </div>

    <div v-if="errorMessage" class="alert alert-danger mb-0" role="alert">
      {{ errorMessage }}
    </div>

    <div>
      <label class="form-label" for="email">Email</label>
      <input
        id="email"
        v-model.trim="form.email"
        class="form-control"
        type="email"
        autocomplete="email"
        required
      />
    </div>

    <div>
      <label class="form-label" for="password">Password</label>
      <input
        id="password"
        v-model="form.password"
        class="form-control"
        type="password"
        autocomplete="current-password"
        required
      />
    </div>

    <button
      class="btn btn-primary d-inline-flex justify-content-center align-items-center gap-2"
      type="submit"
      :disabled="isSubmitting"
    >
      <span v-if="isSubmitting" class="spinner-border spinner-border-sm" aria-hidden="true"></span>
      <LogIn v-else :size="18" />
      <span>{{ isSubmitting ? 'Signing in' : 'Sign in' }}</span>
    </button>
  </form>
</template>
