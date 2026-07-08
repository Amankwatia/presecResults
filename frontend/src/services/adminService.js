import api from './api'

export const adminService = {
  dashboard() {
    return api.get('/admin/dashboard/')
  },
  teachers() {
    return api.get('/admin/teachers/')
  },
  createTeacher(payload) {
    return api.post('/admin/teachers/', payload)
  },
  updateTeacher(id, payload) {
    return api.patch(`/admin/teachers/${id}/`, payload)
  },
  deleteTeacher(id) {
    return api.delete(`/admin/teachers/${id}/`)
  },
  students() {
    return api.get('/admin/students/')
  },
  createStudent(payload) {
    return api.post('/admin/students/', payload)
  },
  updateStudent(id, payload) {
    return api.patch(`/admin/students/${id}/`, payload)
  },
  deleteStudent(id) {
    return api.delete(`/admin/students/${id}/`)
  },
  classes() {
    return api.get('/admin/classes/')
  },
  createClass(payload) {
    return api.post('/admin/classes/', payload)
  },
  updateClass(id, payload) {
    return api.patch(`/admin/classes/${id}/`, payload)
  },
  deleteClass(id) {
    return api.delete(`/admin/classes/${id}/`)
  },
  subjects() {
    return api.get('/admin/subjects/')
  },
  createSubject(payload) {
    return api.post('/admin/subjects/', payload)
  },
  updateSubject(id, payload) {
    return api.patch(`/admin/subjects/${id}/`, payload)
  },
  deleteSubject(id) {
    return api.delete(`/admin/subjects/${id}/`)
  },
  teacherAssignments() {
    return api.get('/admin/teacher-assignments/')
  },
  createTeacherAssignment(payload) {
    return api.post('/admin/teacher-assignments/', payload)
  },
  updateTeacherAssignment(id, payload) {
    return api.patch(`/admin/teacher-assignments/${id}/`, payload)
  },
  deleteTeacherAssignment(id) {
    return api.delete(`/admin/teacher-assignments/${id}/`)
  },
  results() {
    return api.get('/admin/results/')
  },
}
