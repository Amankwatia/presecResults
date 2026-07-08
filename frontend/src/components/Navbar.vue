<script setup>
import { LogOut, Menu } from '@lucide/vue'
import { computed } from 'vue'
import { useRouter } from 'vue-router'

import { useAuthStore } from '../stores/authStore'

defineProps({
  title: {
    type: String,
    required: true,
  },
})

const authStore = useAuthStore()
const router = useRouter()
const userName = computed(() => authStore.user?.name ?? 'User')
const userInitial = computed(() => userName.value.trim().charAt(0).toUpperCase() || 'U')

async function handleLogout() {
  await authStore.logout()
  await router.push('/login')
}
</script>

<template>
  <nav class="app-navbar border-bottom bg-white">
    <button
      class="btn btn-light d-lg-none icon-button"
      type="button"
      data-bs-toggle="offcanvas"
      data-bs-target="#mobileSidebar"
      aria-label="Open navigation"
    >
      <Menu :size="20" />
    </button>

    <div>
      <p class="text-secondary small mb-0">Student Results</p>
      <h1 class="h5 mb-0">{{ title }}</h1>
    </div>

    <div class="d-flex align-items-center gap-3">
      <span class="user-pill d-none d-sm-inline-flex">
        <span class="user-avatar">{{ userInitial }}</span>
        <span>{{ userName }}</span>
      </span>
      <button
        class="btn btn-outline-secondary btn-sm d-inline-flex align-items-center gap-2"
        type="button"
        @click="handleLogout"
      >
        <LogOut :size="16" />
        <span>Logout</span>
      </button>
    </div>
  </nav>
</template>
