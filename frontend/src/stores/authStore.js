import { defineStore } from 'pinia'

import { authService } from '../services/authService'
import { clearStoredAuth, getStoredAuth, saveStoredAuth } from '../services/authStorage'

export const useAuthStore = defineStore('auth', {
  state: () => getStoredAuth(),
  getters: {
    isAuthenticated: (state) => Boolean(state.accessToken),
    role: (state) => state.user?.role ?? null,
  },
  actions: {
    persist() {
      saveStoredAuth({
        user: this.user,
        accessToken: this.accessToken,
        refreshToken: this.refreshToken,
      })
    },
    setSession({ user, access, refresh }) {
      this.user = user
      this.accessToken = access
      this.refreshToken = refresh
      this.persist()
    },
    clearSession() {
      this.user = null
      this.accessToken = null
      this.refreshToken = null
      clearStoredAuth()
    },
    async login(credentials) {
      const response = await authService.login(credentials)
      this.setSession(response.data)
      return this.user
    },
    async logout() {
      const refresh = this.refreshToken

      if (refresh) {
        try {
          await authService.logout(refresh)
        } catch {
          // A stale refresh token should not block local logout.
        }
      }

      this.clearSession()
    },
    async fetchCurrentUser() {
      const response = await authService.me()
      this.user = response.data
      this.persist()
      return this.user
    },
  },
})
