<script setup>
import { Edit, Plus, Trash2, X } from '@lucide/vue'
import { computed, onMounted, reactive, ref } from 'vue'

import LoadingSpinner from '../../components/LoadingSpinner.vue'
import { teacherService } from '../../services/teacherService'

const defaultComponents = ['Individual work', 'Mid-term', 'Practicals', 'Group project']

const assignments = ref([])
const setups = ref([])
const isLoading = ref(true)
const isSaving = ref(false)
const errorMessage = ref('')
const editingId = ref(null)
const selectedAssignmentKey = ref('')
const form = reactive({
  term: 'First Term',
  academic_year: '2026/2027',
  raw_exam_maximum: '',
  components: defaultComponents.map((name) => ({ name, max_mark: '' })),
})

const assignmentOptions = computed(() =>
  assignments.value.map((assignment) => ({
    key: `${assignment.school_class}:${assignment.subject}`,
    label: `${assignment.school_class_name} - ${assignment.subject_name}`,
    school_class: assignment.school_class,
    subject: assignment.subject,
  })),
)

function selectedAssignment() {
  return assignmentOptions.value.find((assignment) => assignment.key === selectedAssignmentKey.value)
}

function resetForm() {
  editingId.value = null
  selectedAssignmentKey.value = ''
  form.term = 'First Term'
  form.academic_year = '2026/2027'
  form.raw_exam_maximum = ''
  form.components = defaultComponents.map((name) => ({ name, max_mark: '' }))
}

function editSetup(setup) {
  editingId.value = setup.id
  selectedAssignmentKey.value = `${setup.school_class}:${setup.subject}`
  form.term = setup.term
  form.academic_year = setup.academic_year
  form.raw_exam_maximum = setup.raw_exam_maximum
  form.components = defaultComponents.map((name) => {
    const component = setup.components.find((item) => item.name === name)
    return {
      id: component?.id,
      name,
      max_mark: component?.max_mark ?? '',
    }
  })
}

function formatErrors(error, fallback) {
  const data = error.response?.data
  if (!data || typeof data === 'string') return fallback
  const firstKey = Object.keys(data)[0]
  const firstValue = data[firstKey]
  if (Array.isArray(firstValue)) return firstValue[0]
  if (typeof firstValue === 'string') return firstValue
  return fallback
}

async function loadPageData() {
  isLoading.value = true
  errorMessage.value = ''

  try {
    const [assignmentsResponse, setupsResponse] = await Promise.all([
      teacherService.assignments(),
      teacherService.assessmentSetups(),
    ])
    assignments.value = assignmentsResponse.data
    setups.value = setupsResponse.data
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || 'Could not load assessment setups.'
  } finally {
    isLoading.value = false
  }
}

async function saveComponents(assessmentSetupId) {
  for (const component of form.components) {
    const payload = {
      assessment_setup: assessmentSetupId,
      name: component.name,
      max_mark: component.max_mark,
    }

    if (component.id) {
      await teacherService.updateAssessmentComponent(component.id, payload)
    } else {
      await teacherService.createAssessmentComponent(payload)
    }
  }
}

async function saveSetup() {
  const assignment = selectedAssignment()

  if (!assignment) {
    errorMessage.value = 'Select an assigned class and subject.'
    return
  }

  isSaving.value = true
  errorMessage.value = ''

  const payload = {
    school_class: assignment.school_class,
    subject: assignment.subject,
    term: form.term,
    academic_year: form.academic_year,
    ca_weight: '50.00',
    exam_weight: '50.00',
    raw_exam_maximum: form.raw_exam_maximum,
  }

  try {
    let setupId = editingId.value

    if (editingId.value) {
      await teacherService.updateAssessmentSetup(editingId.value, payload)
    } else {
      const response = await teacherService.createAssessmentSetup(payload)
      setupId = response.data.id
    }

    await saveComponents(setupId)
    resetForm()
    await loadPageData()
  } catch (error) {
    errorMessage.value = formatErrors(error, 'Could not save assessment setup.')
  } finally {
    isSaving.value = false
  }
}

async function deleteSetup(id) {
  errorMessage.value = ''

  try {
    await teacherService.deleteAssessmentSetup(id)
    await loadPageData()
  } catch {
    errorMessage.value = 'Could not delete setup. It may already be linked to results.'
  }
}

onMounted(loadPageData)
</script>

<template>
  <section class="d-grid gap-3">
    <div>
      <h2 class="h4 mb-1">Assessment Setup</h2>
      <p class="text-secondary mb-0">Set CA component maximum marks and raw exam maximum for assigned subjects.</p>
    </div>

    <LoadingSpinner v-if="isLoading" />

    <template v-else>
      <form class="content-section d-grid gap-3" @submit.prevent="saveSetup">
        <div class="assessment-form-grid">
          <div>
            <label class="form-label" for="assignment">Class and subject</label>
            <select id="assignment" v-model="selectedAssignmentKey" class="form-select" :disabled="Boolean(editingId)" required>
              <option value="" disabled>Select assignment</option>
              <option v-for="assignment in assignmentOptions" :key="assignment.key" :value="assignment.key">
                {{ assignment.label }}
              </option>
            </select>
          </div>
          <div>
            <label class="form-label" for="term">Term</label>
            <select id="term" v-model="form.term" class="form-select" required>
              <option>First Term</option>
              <option>Second Term</option>
              <option>Third Term</option>
            </select>
          </div>
          <div>
            <label class="form-label" for="academicYear">Academic year</label>
            <input id="academicYear" v-model.trim="form.academic_year" class="form-control" required />
          </div>
          <div>
            <label class="form-label" for="examMaximum">Raw exam maximum</label>
            <input
              id="examMaximum"
              v-model="form.raw_exam_maximum"
              class="form-control"
              type="number"
              min="1"
              step="0.01"
              required
            />
          </div>
        </div>

        <div class="assessment-component-grid">
          <div v-for="component in form.components" :key="component.name">
            <label class="form-label">{{ component.name }}</label>
            <input
              v-model="component.max_mark"
              class="form-control"
              type="number"
              min="1"
              step="0.01"
              required
            />
          </div>
        </div>

        <div class="d-flex flex-wrap gap-2">
          <button class="btn btn-primary d-inline-flex align-items-center gap-2" type="submit" :disabled="isSaving">
            <Plus v-if="!editingId" :size="18" />
            <Edit v-else :size="18" />
            <span>{{ editingId ? 'Update setup' : 'Create setup' }}</span>
          </button>
          <button v-if="editingId" class="btn btn-outline-secondary icon-button" type="button" @click="resetForm">
            <X :size="18" />
          </button>
        </div>
      </form>

      <div v-if="errorMessage" class="alert alert-danger mb-0" role="alert">{{ errorMessage }}</div>

      <div class="table-responsive border bg-white">
        <table class="table align-middle mb-0">
          <thead>
            <tr>
              <th>Class</th>
              <th>Subject</th>
              <th>Term</th>
              <th>Academic Year</th>
              <th>CA Components</th>
              <th>Exam Max</th>
              <th class="text-end">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="setup in setups" :key="setup.id">
              <td>{{ setup.school_class_name }}</td>
              <td>{{ setup.subject_name }}</td>
              <td>{{ setup.term }}</td>
              <td>{{ setup.academic_year }}</td>
              <td>
                <span v-for="component in setup.components" :key="component.id" class="badge text-bg-light me-1 mb-1">
                  {{ component.name }}: {{ component.max_mark }}
                </span>
              </td>
              <td>{{ setup.raw_exam_maximum }}</td>
              <td>
                <div class="d-flex justify-content-end gap-2">
                  <button class="btn btn-sm btn-outline-secondary icon-button" type="button" @click="editSetup(setup)">
                    <Edit :size="16" />
                  </button>
                  <button class="btn btn-sm btn-outline-danger icon-button" type="button" @click="deleteSetup(setup.id)">
                    <Trash2 :size="16" />
                  </button>
                </div>
              </td>
            </tr>
            <tr v-if="setups.length === 0">
              <td colspan="7" class="text-center text-secondary py-4">No assessment setups found</td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </section>
</template>
