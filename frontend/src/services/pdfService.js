import api from './api'

export const pdfService = {
  resultPdf(id) {
    return api.get(`/results/${id}/pdf/`, { responseType: 'blob' })
  },
  studentResultPdf(studentId) {
    return api.get(`/students/${studentId}/results/pdf/`, { responseType: 'blob' })
  },
}
