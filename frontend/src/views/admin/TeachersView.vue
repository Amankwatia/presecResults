<script setup>
import { Edit, Plus, Trash2, X } from '@lucide/vue'
import { computed, onMounted, reactive, ref } from 'vue'

import LoadingSpinner from '../../components/LoadingSpinner.vue'
import { adminService } from '../../services/adminService'

const teachers = ref([])
const isLoading = ref(true)
const isSaving = ref(false)
const errorMessage = ref('')
const search = ref('')
const editingId = ref(null)
const form = reactive({
  name: '',
  email: '',
  password: '',
  is_active: true,
})

const filteredTeachers = computed(() => {
  const query = search.value.trim().toLowerCase()
  if (!query) return teachers.value
  return teachers.value.filter(
    (teacher) =>
      teacher.name.toLowerCase().includes(query) || teacher.email.toLowerCase().includes(query),
  )
})

function resetForm() {
  editingId.value = null
  form.name = ''
  form.email = ''
  form.password = ''
  form.is_active = true
}

function editTeacher(teacher) {
  editingId.value = teacher.id
  form.name = teacher.name
  form.email = teacher.email
  form.password = ''
  form.is_active = teacher.is_active
}

function formatErrors(error, fallback) {
  const data = error.response?.data
  if (!data || typeof data === 'string') return fallback
  const firstKey = Object.keys(data)[0]
  const firstValue = data[firstKey]
  return Array.isArray(firstValue) ? firstValue[0] : fallback
}

async function loadTeachers() {
  isLoading.value = true
  errorMessage.value = ''

  try {
    const response = await adminService.teachers()
    teachers.value = response.data
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || 'Could not load teachers.'
  } finally {
    isLoading.value = false
  }
}

async function saveTeacher() {
  isSaving.value = true
  errorMessage.value = ''

  const payload = {
    name: form.name,
    email: form.email,
    is_active: form.is_active,
  }

  if (form.password) {
    payload.password = form.password
  }

  try {
    if (editingId.value) {
      await adminService.updateTeacher(editingId.value, payload)
    } else {
      await adminService.createTeacher(payload)
    }
    resetForm()
    await loadTeachers()
  } catch (error) {
    errorMessage.value = formatErrors(error, 'Could not save teacher.')
  } finally {
    isSaving.value = false
  }
}

async function deleteTeacher(id) {
  errorMessage.value = ''

  try {
    await adminService.deleteTeacher(id)
    await loadTeachers()
  } catch {
    errorMessage.value = 'Could not delete teacher. They may already have assignments or results.'
  }
}

onMounted(loadTeachers)
</script>

<template>
  <section class="d-grid gap-3">
    <div class="d-flex flex-column flex-md-row justify-content-between gap-3">
      <div>
        <h2 class="h4 mb-1">Teachers</h2>
        <p class="text-secondary mb-0">Create and manage teacher login accounts.</p>
      </div>
      <input v-model="search" class="form-control search-input" type="search" placeholder="Search teachers" />
    </div>

    <form class="content-section teacher-form-grid" @submit.prevent="saveTeacher">
      <div>
        <label class="form-label" for="teacherName">Name</label>
        <input id="teacherName" v-model.trim="form.name" class="form-control" required />
      </div>
      <div>
        <label class="form-label" for="teacherEmail">Email</label>
        <input id="teacherEmail" v-model.trim="form.email" class="form-control" type="email" required />
      </div>
      <div>
        <label class="form-label" for="teacherPassword">Password</label>
        <input
          id="teacherPassword"
          v-model="form.password"
          class="form-control"
          type="password"
          :required="!editingId"
          autocomplete="new-password"
        />
      </div>
      <div class="form-check align-self-end mb-2">
        <input id="teacherActive" v-model="form.is_active" class="form-check-input" type="checkbox" />
        <label class="form-check-label" for="teacherActive">Active</label>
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
            <th>Name</th>
            <th>Email</th>
            <th>Status</th>
            <th class="text-end">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="teacher in filteredTeachers" :key="teacher.id">
            <td>{{ teacher.name }}</td>
            <td>{{ teacher.email }}</td>
            <td>
              <span class="badge" :class="teacher.is_active ? 'text-bg-success' : 'text-bg-secondary'">
                {{ teacher.is_active ? 'Active' : 'Inactive' }}
              </span>
            </td>
            <td>
              <div class="d-flex justify-content-end gap-2">
                <button class="btn btn-sm btn-outline-secondary icon-button" type="button" @click="editTeacher(teacher)">
                  <Edit :size="16" />
                </button>
                <button
                  class="btn btn-sm btn-outline-danger icon-button"
                  type="button"
                  @click="deleteTeacher(teacher.id)"
                >
                  <Trash2 :size="16" />
                </button>
              </div>
            </td>
          </tr>
          <tr v-if="filteredTeachers.length === 0">
            <td colspan="4" class="text-center text-secondary py-4">No teachers found</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
