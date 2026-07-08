<script setup>
import { Save } from '@lucide/vue'
import { computed, onMounted, reactive, ref, watch } from 'vue'

import LoadingSpinner from '../../components/LoadingSpinner.vue'
import { teacherService } from '../../services/teacherService'

const setups = ref([])
const students = ref([])
const results = ref([])
const selectedSetupId = ref('')
const isLoading = ref(true)
const isSaving = ref(false)
const errorMessage = ref('')
const successMessage = ref('')
const entries = reactive({})

const selectedSetup = computed(() =>
  setups.value.find((setup) => setup.id === Number(selectedSetupId.value)),
)

const selectedStudents = computed(() => students.value)

function resultForStudent(studentId) {
  return results.value.find(
    (result) =>
      result.student === studentId &&
      result.assessment_setup === Number(selectedSetupId.value),
  )
}

function buildEntry(student) {
  const result = resultForStudent(student.id)
  const componentScores = {}

  selectedSetup.value.components.forEach((component) => {
    const existingScore = result?.component_scores?.find(
      (score) => score.assessment_component === component.id,
    )
    componentScores[component.id] = {
      id: existingScore?.id,
      score: existingScore?.score ?? '',
    }
  })

  entries[student.id] = {
    resultId: result?.id,
    raw_exam_score: result?.raw_exam_score ?? '',
    componentScores,
    status: result?.status ?? 'draft',
    raw_ca_total: result?.raw_ca_total ?? '0.00',
    raw_ca_maximum: result?.raw_ca_maximum ?? '0.00',
    ca_score: result?.ca_score ?? '0.00',
    exam_score: result?.exam_score ?? '0.00',
    final_total: result?.final_total ?? '0.00',
    grade: result?.grade || '-',
  }
}

function isEntryLocked(studentId) {
  return entries[studentId]?.status !== 'draft'
}

function resetEntries() {
  Object.keys(entries).forEach((key) => {
    delete entries[key]
  })
}

async function loadBaseData() {
  isLoading.value = true
  errorMessage.value = ''

  try {
    const [setupsResponse, resultsResponse] = await Promise.all([
      teacherService.assessmentSetups(),
      teacherService.results(),
    ])
    setups.value = setupsResponse.data
    results.value = resultsResponse.data
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || 'Could not load result entry data.'
  } finally {
    isLoading.value = false
  }
}

async function loadStudentsForSetup() {
  resetEntries()
  students.value = []
  successMessage.value = ''

  if (!selectedSetup.value) return

  isLoading.value = true
  errorMessage.value = ''

  try {
    const response = await teacherService.students({
      school_class: selectedSetup.value.school_class,
    })
    students.value = response.data
    students.value.forEach(buildEntry)
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || 'Could not load students.'
  } finally {
    isLoading.value = false
  }
}

function validateEntry(student) {
  const entry = entries[student.id]

  for (const component of selectedSetup.value.components) {
    const score = Number(entry.componentScores[component.id].score)
    const maxMark = Number(component.max_mark)

    if (Number.isNaN(score) || score < 0 || score > maxMark) {
      throw new Error(`${student.full_name}: ${component.name} must be between 0 and ${component.max_mark}.`)
    }
  }

  const examScore = Number(entry.raw_exam_score)
  const examMaximum = Number(selectedSetup.value.raw_exam_maximum)

  if (Number.isNaN(examScore) || examScore < 0 || examScore > examMaximum) {
    throw new Error(`${student.full_name}: exam score must be between 0 and ${selectedSetup.value.raw_exam_maximum}.`)
  }
}

async function saveStudentResult(student) {
  const entry = entries[student.id]
  validateEntry(student)

  const resultPayload = {
    student: student.id,
    school_class: selectedSetup.value.school_class,
    subject: selectedSetup.value.subject,
    assessment_setup: selectedSetup.value.id,
    raw_exam_score: entry.raw_exam_score,
    raw_exam_maximum: selectedSetup.value.raw_exam_maximum,
    term: selectedSetup.value.term,
    academic_year: selectedSetup.value.academic_year,
    status: 'draft',
  }

  let resultId = entry.resultId

  if (resultId) {
    await teacherService.updateResult(resultId, resultPayload)
  } else {
    const response = await teacherService.createResult(resultPayload)
    resultId = response.data.id
    entry.resultId = resultId
  }

  for (const component of selectedSetup.value.components) {
    const scoreEntry = entry.componentScores[component.id]
    const payload = {
      result: resultId,
      assessment_component: component.id,
      score: scoreEntry.score,
    }

    if (scoreEntry.id) {
      await teacherService.updateResultComponentScore(scoreEntry.id, payload)
    } else {
      const response = await teacherService.createResultComponentScore(payload)
      scoreEntry.id = response.data.id
    }
  }
}

async function saveAllResults() {
  if (!selectedSetup.value) {
    errorMessage.value = 'Select an assessment setup first.'
    return
  }

  isSaving.value = true
  errorMessage.value = ''
  successMessage.value = ''

  try {
    for (const student of selectedStudents.value) {
      if (!isEntryLocked(student.id)) {
        await saveStudentResult(student)
      }
    }

    successMessage.value = 'Scores saved as draft.'
    const resultsResponse = await teacherService.results()
    results.value = resultsResponse.data
    students.value.forEach(buildEntry)
  } catch (error) {
    errorMessage.value = error.message || error.response?.data?.detail || 'Could not save scores.'
  } finally {
    isSaving.value = false
  }
}

watch(selectedSetupId, loadStudentsForSetup)
onMounted(loadBaseData)
</script>

<template>
  <section class="d-grid gap-3">
    <div>
      <h2 class="h4 mb-1">Result Entry</h2>
      <p class="text-secondary mb-0">Enter raw CA component scores and raw exam scores for assigned classes.</p>
    </div>

    <div class="content-section">
      <label class="form-label" for="setup">Assessment setup</label>
      <select id="setup" v-model="selectedSetupId" class="form-select">
        <option value="" disabled>Select setup</option>
        <option v-for="setup in setups" :key="setup.id" :value="setup.id">
          {{ setup.school_class_name }} - {{ setup.subject_name }} - {{ setup.term }} {{ setup.academic_year }}
        </option>
      </select>
    </div>

    <div v-if="errorMessage" class="alert alert-danger mb-0" role="alert">{{ errorMessage }}</div>
    <div v-if="successMessage" class="alert alert-success mb-0" role="status">{{ successMessage }}</div>

    <LoadingSpinner v-if="isLoading" />

    <template v-else-if="selectedSetup">
      <div class="table-responsive border bg-white">
        <table class="table align-middle mb-0 result-entry-table">
          <thead>
            <tr>
              <th>Student ID</th>
              <th>Student Name</th>
              <th v-for="component in selectedSetup.components" :key="component.id">
                {{ component.name }} / {{ component.max_mark }}
              </th>
              <th>Raw CA</th>
              <th>CA /50</th>
              <th>Exam / {{ selectedSetup.raw_exam_maximum }}</th>
              <th>Exam /50</th>
              <th>Final /100</th>
              <th>Grade</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="student in selectedStudents" :key="student.id">
              <td class="fw-semibold">{{ student.student_id }}</td>
              <td>{{ student.full_name }}</td>
              <td v-for="component in selectedSetup.components" :key="component.id">
                <input
                  v-model="entries[student.id].componentScores[component.id].score"
                  class="form-control score-input"
                  type="number"
                  min="0"
                  :max="component.max_mark"
                  step="0.01"
                  :disabled="isEntryLocked(student.id)"
                  required
                />
              </td>
              <td>{{ entries[student.id].raw_ca_total }} / {{ entries[student.id].raw_ca_maximum }}</td>
              <td>{{ entries[student.id].ca_score }}</td>
              <td>
                <input
                  v-model="entries[student.id].raw_exam_score"
                  class="form-control score-input"
                  type="number"
                  min="0"
                  :max="selectedSetup.raw_exam_maximum"
                  step="0.01"
                  :disabled="isEntryLocked(student.id)"
                  required
                />
              </td>
              <td>{{ entries[student.id].exam_score }}</td>
              <td>{{ entries[student.id].final_total }}</td>
              <td class="fw-semibold">{{ entries[student.id].grade }}</td>
              <td>
                <span
                  class="badge"
                  :class="{
                    'text-bg-secondary': entries[student.id].status === 'draft',
                    'text-bg-warning': entries[student.id].status === 'submitted',
                    'text-bg-success': entries[student.id].status === 'approved',
                  }"
                >
                  {{ entries[student.id].status }}
                </span>
              </td>
            </tr>
            <tr v-if="selectedStudents.length === 0">
              <td :colspan="selectedSetup.components.length + 9" class="text-center text-secondary py-4">
                No students found for this class
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="d-flex justify-content-end">
        <button
          class="btn btn-primary d-inline-flex align-items-center gap-2"
          type="button"
          :disabled="isSaving || selectedStudents.length === 0"
          @click="saveAllResults"
        >
          <span v-if="isSaving" class="spinner-border spinner-border-sm"></span>
          <Save v-else :size="18" />
          <span>Save Draft Scores</span>
        </button>
      </div>
    </template>

    <div v-else class="content-section text-secondary">Create an assessment setup before entering scores.</div>
  </section>
</template>
