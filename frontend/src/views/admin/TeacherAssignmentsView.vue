<script setup>
import { Edit, Plus, Trash2, X } from '@lucide/vue'
import { computed, onMounted, reactive, ref } from 'vue'

import LoadingSpinner from '../../components/LoadingSpinner.vue'
import { adminService } from '../../services/adminService'

const assignments = ref([])
const teachers = ref([])
const classes = ref([])
const subjects = ref([])
const isLoading = ref(true)
const isSaving = ref(false)
const errorMessage = ref('')
const search = ref('')
const editingId = ref(null)
const form = reactive({
  teacher: '',
  school_class: '',
  subject: '',
})

const filteredAssignments = computed(() => {
  const query = search.value.trim().toLowerCase()
  if (!query) return assignments.value
  return assignments.value.filter(
    (assignment) =>
      assignment.teacher_name.toLowerCase().includes(query) ||
      assignment.teacher_email.toLowerCase().includes(query) ||
      assignment.school_class_name.toLowerCase().includes(query) ||
      assignment.subject_name.toLowerCase().includes(query),
  )
})

function resetForm() {
  editingId.value = null
  form.teacher = ''
  form.school_class = ''
  form.subject = ''
}

function editAssignment(assignment) {
  editingId.value = assignment.id
  form.teacher = assignment.teacher
  form.school_class = assignment.school_class
  form.subject = assignment.subject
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
    const [assignmentsResponse, teachersResponse, classesResponse, subjectsResponse] =
      await Promise.all([
        adminService.teacherAssignments(),
        adminService.teachers(),
        adminService.classes(),
        adminService.subjects(),
      ])

    assignments.value = assignmentsResponse.data
    teachers.value = teachersResponse.data.filter((teacher) => teacher.is_active)
    classes.value = classesResponse.data
    subjects.value = subjectsResponse.data
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || 'Could not load teacher assignments.'
  } finally {
    isLoading.value = false
  }
}

async function saveAssignment() {
  isSaving.value = true
  errorMessage.value = ''

  const payload = {
    teacher: form.teacher,
    school_class: form.school_class,
    subject: form.subject,
  }

  try {
    if (editingId.value) {
      await adminService.updateTeacherAssignment(editingId.value, payload)
    } else {
      await adminService.createTeacherAssignment(payload)
    }
    resetForm()
    await loadPageData()
  } catch (error) {
    errorMessage.value = formatErrors(error, 'Could not save teacher assignment.')
  } finally {
    isSaving.value = false
  }
}

async function deleteAssignment(id) {
  errorMessage.value = ''

  try {
    await adminService.deleteTeacherAssignment(id)
    await loadPageData()
  } catch {
    errorMessage.value = 'Could not delete assignment. It may already be linked to assessment setups or results.'
  }
}

onMounted(loadPageData)
</script>

<template>
  <section class="d-grid gap-3">
    <div class="d-flex flex-column flex-md-row justify-content-between gap-3">
      <div>
        <h2 class="h4 mb-1">Teacher Assignments</h2>
        <p class="text-secondary mb-0">Assign teachers to specific class and subject combinations.</p>
      </div>
      <input v-model="search" class="form-control search-input" type="search" placeholder="Search assignments" />
    </div>

    <form class="content-section assignment-form-grid" @submit.prevent="saveAssignment">
      <div>
        <label class="form-label" for="assignmentTeacher">Teacher</label>
        <select id="assignmentTeacher" v-model="form.teacher" class="form-select" required>
          <option value="" disabled>Select teacher</option>
          <option v-for="teacher in teachers" :key="teacher.id" :value="teacher.id">
            {{ teacher.name }} - {{ teacher.email }}
          </option>
        </select>
      </div>

      <div>
        <label class="form-label" for="assignmentClass">Class</label>
        <select id="assignmentClass" v-model="form.school_class" class="form-select" required>
          <option value="" disabled>Select class</option>
          <option v-for="schoolClass in classes" :key="schoolClass.id" :value="schoolClass.id">
            {{ schoolClass.name }}
          </option>
        </select>
      </div>

      <div>
        <label class="form-label" for="assignmentSubject">Subject</label>
        <select id="assignmentSubject" v-model="form.subject" class="form-select" required>
          <option value="" disabled>Select subject</option>
          <option v-for="subject in subjects" :key="subject.id" :value="subject.id">
            {{ subject.name }}
          </option>
        </select>
      </div>

      <div class="d-flex align-items-end gap-2">
        <button class="btn btn-primary d-inline-flex align-items-center gap-2" type="submit" :disabled="isSaving">
          <Plus v-if="!editingId" :size="18" />
          <Edit v-else :size="18" />
          <span>{{ editingId ? 'Update' : 'Create' }}</span>
        </button>
        <button v-if="editingId" class="btn btn-outline-secondary icon-button" type="button" @click="resetForm">
          <X :size="18" />
        </button>
      </div>
    </form>

    <div v-if="errorMessage" class="alert alert-danger mb-0" role="alert">{{ errorMessage }}</div>
    <LoadingSpinner v-if="isLoading" />

    <div v-else class="table-responsive border bg-white">
      <table class="table align-middle mb-0">
        <thead>
          <tr>
            <th>Teacher</th>
            <th>Email</th>
            <th>Class</th>
            <th>Subject</th>
            <th class="text-end">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="assignment in filteredAssignments" :key="assignment.id">
            <td>{{ assignment.teacher_name }}</td>
            <td>{{ assignment.teacher_email }}</td>
            <td>{{ assignment.school_class_name }}</td>
            <td>{{ assignment.subject_name }}</td>
            <td>
              <div class="d-flex justify-content-end gap-2">
                <button
                  class="btn btn-sm btn-outline-secondary icon-button"
                  type="button"
                  @click="editAssignment(assignment)"
                >
                  <Edit :size="16" />
                </button>
                <button
                  class="btn btn-sm btn-outline-danger icon-button"
                  type="button"
                  @click="deleteAssignment(assignment.id)"
                >
                  <Trash2 :size="16" />
                </button>
              </div>
            </td>
          </tr>
          <tr v-if="filteredAssignments.length === 0">
            <td colspan="5" class="text-center text-secondary py-4">No assignments found</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
