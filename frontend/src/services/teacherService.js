import api from './api'

export const teacherService = {
  dashboard() {
    return api.get('/teacher/dashboard/')
  },
  assignments() {
    return api.get('/teacher/assignments/')
  },
  students(params = {}) {
    return api.get('/teacher/students/', { params })
  },
  assessmentSetups() {
    return api.get('/teacher/assessment-setups/')
  },
  createAssessmentSetup(payload) {
    return api.post('/teacher/assessment-setups/', payload)
  },
  updateAssessmentSetup(id, payload) {
    return api.patch(`/teacher/assessment-setups/${id}/`, payload)
  },
  deleteAssessmentSetup(id) {
    return api.delete(`/teacher/assessment-setups/${id}/`)
  },
  assessmentComponents() {
    return api.get('/teacher/assessment-components/')
  },
  createAssessmentComponent(payload) {
    return api.post('/teacher/assessment-components/', payload)
  },
  updateAssessmentComponent(id, payload) {
    return api.patch(`/teacher/assessment-components/${id}/`, payload)
  },
  deleteAssessmentComponent(id) {
    return api.delete(`/teacher/assessment-components/${id}/`)
  },
  results() {
    return api.get('/teacher/results/')
  },
  createResult(payload) {
    return api.post('/teacher/results/', payload)
  },
  updateResult(id, payload) {
    return api.patch(`/teacher/results/${id}/`, payload)
  },
  resultComponentScores() {
    return api.get('/teacher/result-component-scores/')
  },
  createResultComponentScore(payload) {
    return api.post('/teacher/result-component-scores/', payload)
  },
  updateResultComponentScore(id, payload) {
    return api.patch(`/teacher/result-component-scores/${id}/`, payload)
  },
}
