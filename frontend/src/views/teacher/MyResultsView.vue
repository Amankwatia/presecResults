<script setup>
import { Download, Send } from '@lucide/vue'
import { computed, onMounted, ref } from 'vue'

import LoadingSpinner from '../../components/LoadingSpinner.vue'
import { pdfService } from '../../services/pdfService'
import { resultService } from '../../services/resultService'
import { teacherService } from '../../services/teacherService'
import { downloadBlob } from '../../utils/downloadFile'

const results = ref([])
const isLoading = ref(true)
const submittingId = ref(null)
const downloadingId = ref(null)
const errorMessage = ref('')
const successMessage = ref('')
const filter = ref('all')

const visibleResults = computed(() => {
  if (filter.value === 'all') return results.value
  return results.value.filter((result) => result.status === filter.value)
})

async function loadResults() {
  isLoading.value = true
  errorMessage.value = ''

  try {
    const response = await teacherService.results()
    results.value = response.data
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || 'Could not load results.'
  } finally {
    isLoading.value = false
  }
}

async function submitResult(id) {
  submittingId.value = id
  errorMessage.value = ''
  successMessage.value = ''

  try {
    await resultService.submit(id)
    successMessage.value = 'Result submitted for approval.'
    await loadResults()
  } catch (error) {
    errorMessage.value = error.response?.data?.[0] || error.response?.data?.detail || 'Could not submit result.'
  } finally {
    submittingId.value = null
  }
}

async function downloadResult(result) {
  downloadingId.value = result.id
  errorMessage.value = ''
  successMessage.value = ''

  try {
    const response = await pdfService.resultPdf(result.id)
    downloadBlob(response.data, `${result.student_id}_result_slip.pdf`)
  } catch {
    errorMessage.value = 'Could not download result PDF.'
  } finally {
    downloadingId.value = null
  }
}

onMounted(loadResults)
</script>

<template>
  <section class="d-grid gap-3">
    <div class="d-flex flex-column flex-md-row justify-content-between gap-3">
      <div>
        <h2 class="h4 mb-1">My Results</h2>
        <p class="text-secondary mb-0">Review draft results and submit them for admin approval.</p>
      </div>
      <select v-model="filter" class="form-select search-input">
        <option value="all">All statuses</option>
        <option value="draft">Draft</option>
        <option value="submitted">Submitted</option>
        <option value="approved">Approved</option>
      </select>
    </div>

    <div v-if="errorMessage" class="alert alert-danger mb-0" role="alert">{{ errorMessage }}</div>
    <div v-if="successMessage" class="alert alert-success mb-0" role="status">{{ successMessage }}</div>
    <LoadingSpinner v-if="isLoading" />

    <div v-else class="table-responsive border bg-white">
      <table class="table align-middle mb-0">
        <thead>
          <tr>
            <th>Student ID</th>
            <th>Student Name</th>
            <th>Class</th>
            <th>Subject</th>
            <th>CA /50</th>
            <th>Exam /50</th>
            <th>Final /100</th>
            <th>Grade</th>
            <th>Status</th>
            <th class="text-end">Action</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="result in visibleResults" :key="result.id">
            <td class="fw-semibold">{{ result.student_id }}</td>
            <td>{{ result.student_name }}</td>
            <td>{{ result.school_class_name }}</td>
            <td>{{ result.subject_name }}</td>
            <td>{{ result.ca_score }}</td>
            <td>{{ result.exam_score }}</td>
            <td>{{ result.final_total }}</td>
            <td class="fw-semibold">{{ result.grade || '-' }}</td>
            <td>
              <span
                class="badge"
                :class="{
                  'text-bg-secondary': result.status === 'draft',
                  'text-bg-warning': result.status === 'submitted',
                  'text-bg-success': result.status === 'approved',
                }"
              >
                {{ result.status }}
              </span>
            </td>
            <td>
              <div class="d-flex justify-content-end gap-2">
                <button
                  v-if="result.status === 'approved'"
                  class="btn btn-sm btn-outline-secondary d-inline-flex align-items-center gap-2"
                  type="button"
                  :disabled="downloadingId === result.id"
                  :title="`Download ${result.student_id} result PDF`"
                  @click="downloadResult(result)"
                >
                  <span v-if="downloadingId === result.id" class="spinner-border spinner-border-sm"></span>
                  <Download v-else :size="16" />
                  <span>PDF</span>
                </button>
                <button
                  class="btn btn-sm btn-primary d-inline-flex align-items-center gap-2"
                  type="button"
                  :disabled="result.status !== 'draft' || submittingId === result.id"
                  @click="submitResult(result.id)"
                >
                  <span v-if="submittingId === result.id" class="spinner-border spinner-border-sm"></span>
                  <Send v-else :size="16" />
                  <span>Submit</span>
                </button>
              </div>
            </td>
          </tr>
          <tr v-if="visibleResults.length === 0">
            <td colspan="10" class="text-center text-secondary py-4">No results found</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
