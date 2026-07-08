<script setup>
import { Edit, Plus, Trash2, X } from '@lucide/vue'
import { computed, onMounted, reactive, ref } from 'vue'

import LoadingSpinner from '../../components/LoadingSpinner.vue'
import { adminService } from '../../services/adminService'

const students = ref([])
const classes = ref([])
const isLoading = ref(true)
const isSaving = ref(false)
const errorMessage = ref('')
const search = ref('')
const editingId = ref(null)
const form = reactive({
  student_id: '',
  full_name: '',
  school_class: '',
  phone_number: '',
  date_of_birth: '',
})

const filteredStudents = computed(() => {
  const query = search.value.trim().toLowerCase()
  if (!query) return students.value
  return students.value.filter(
    (student) =>
      student.student_id.toLowerCase().includes(query) ||
      student.full_name.toLowerCase().includes(query) ||
      student.school_class_name.toLowerCase().includes(query),
  )
})

function resetForm() {
  editingId.value = null
  form.student_id = ''
  form.full_name = ''
  form.school_class = ''
  form.phone_number = ''
  form.date_of_birth = ''
}

function editStudent(student) {
  editingId.value = student.id
  form.student_id = student.student_id
  form.full_name = student.full_name
  form.school_class = student.school_class
  form.phone_number = student.phone_number || ''
  form.date_of_birth = student.date_of_birth || ''
}

function formatErrors(error, fallback) {
  const data = error.response?.data
  if (!data || typeof data === 'string') return fallback
  const firstKey = Object.keys(data)[0]
  const firstValue = data[firstKey]
  return Array.isArray(firstValue) ? firstValue[0] : fallback
}

async function loadStudentsPage() {
  isLoading.value = true
  errorMessage.value = ''

  try {
    const [studentsResponse, classesResponse] = await Promise.all([
      adminService.students(),
      adminService.classes(),
    ])
    students.value = studentsResponse.data
    classes.value = classesResponse.data
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || 'Could not load students.'
  } finally {
    isLoading.value = false
  }
}

async function saveStudent() {
  isSaving.value = true
  errorMessage.value = ''

  const payload = {
    student_id: form.student_id,
    full_name: form.full_name,
    school_class: form.school_class,
    phone_number: form.phone_number || null,
    date_of_birth: form.date_of_birth || null,
  }

  try {
    if (editingId.value) {
      await adminService.updateStudent(editingId.value, payload)
    } else {
      await adminService.createStudent(payload)
    }
    resetForm()
    await loadStudentsPage()
  } catch (error) {
    errorMessage.value = formatErrors(error, 'Could not save student.')
  } finally {
    isSaving.value = false
  }
}

async function deleteStudent(id) {
  errorMessage.value = ''

  try {
    await adminService.deleteStudent(id)
    await loadStudentsPage()
  } catch {
    errorMessage.value = 'Could not delete student. They may already have results.'
  }
}

onMounted(loadStudentsPage)
</script>

<template>
  <section class="d-grid gap-3">
    <div class="d-flex flex-column flex-md-row justify-content-between gap-3">
      <div>
        <h2 class="h4 mb-1">Students</h2>
        <p class="text-secondary mb-0">Create student records and assign them to classes.</p>
      </div>
      <input v-model="search" class="form-control search-input" type="search" placeholder="Search students" />
    </div>

    <form class="content-section student-form-grid" @submit.prevent="saveStudent">
      <div>
        <label class="form-label" for="studentId">Student ID</label>
        <input id="studentId" v-model.trim="form.student_id" class="form-control" required />
      </div>
      <div>
        <label class="form-label" for="studentName">Full name</label>
        <input id="studentName" v-model.trim="form.full_name" class="form-control" required />
      </div>
      <div>
        <label class="form-label" for="studentClass">Class</label>
        <select id="studentClass" v-model="form.school_class" class="form-select" required>
          <option value="" disabled>Select class</option>
          <option v-for="schoolClass in classes" :key="schoolClass.id" :value="schoolClass.id">
            {{ schoolClass.name }}
          </option>
        </select>
      </div>
      <div>
        <label class="form-label" for="studentPhone">Phone</label>
        <input id="studentPhone" v-model.trim="form.phone_number" class="form-control" />
      </div>
      <div>
        <label class="form-label" for="studentDob">Date of birth</label>
        <input id="studentDob" v-model="form.date_of_birth" class="form-control" type="date" />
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
            <th>Student ID</th>
            <th>Name</th>
            <th>Class</th>
            <th>Phone</th>
            <th>Date of Birth</th>
            <th class="text-end">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="student in filteredStudents" :key="student.id">
            <td class="fw-semibold">{{ student.student_id }}</td>
            <td>{{ student.full_name }}</td>
            <td>{{ student.school_class_name }}</td>
            <td>{{ student.phone_number || '-' }}</td>
            <td>{{ student.date_of_birth || '-' }}</td>
            <td>
              <div class="d-flex justify-content-end gap-2">
                <button class="btn btn-sm btn-outline-secondary icon-button" type="button" @click="editStudent(student)">
                  <Edit :size="16" />
                </button>
                <button
                  class="btn btn-sm btn-outline-danger icon-button"
                  type="button"
                  @click="deleteStudent(student.id)"
                >
                  <Trash2 :size="16" />
                </button>
              </div>
            </td>
          </tr>
          <tr v-if="filteredStudents.length === 0">
            <td colspan="6" class="text-center text-secondary py-4">No students found</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
