import api from './api'

export const resultService = {
  approve(id) {
    return api.post(`/admin/results/${id}/approve/`)
  },
  submit(id) {
    return api.post(`/teacher/results/${id}/submit/`)
  },
}
