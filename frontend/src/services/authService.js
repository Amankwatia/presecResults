import api from './api'

export const authService = {
  login(credentials) {
    return api.post('/auth/login/', credentials)
  },
  logout(refresh) {
    return api.post('/auth/logout/', { refresh })
  },
  me() {
    return api.get('/auth/me/')
  },
  refresh(refresh) {
    return api.post('/auth/refresh/', { refresh })
  },
}
