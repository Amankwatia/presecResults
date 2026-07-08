<script setup>
import { Edit, Plus, Trash2, X } from '@lucide/vue'
import { computed, onMounted, reactive, ref } from 'vue'

import LoadingSpinner from '../../components/LoadingSpinner.vue'
import { adminService } from '../../services/adminService'

const subjects = ref([])
const isLoading = ref(true)
const isSaving = ref(false)
const errorMessage = ref('')
const search = ref('')
const editingId = ref(null)
const form = reactive({ name: '' })

const filteredSubjects = computed(() => {
  const query = search.value.trim().toLowerCase()
  if (!query) return subjects.value
  return subjects.value.filter((item) => item.name.toLowerCase().includes(query))
})

function resetForm() {
  editingId.value = null
  form.name = ''
}

function editSubject(item) {
  editingId.value = item.id
  form.name = item.name
}

async function loadSubjects() {
  isLoading.value = true
  errorMessage.value = ''

  try {
    const response = await adminService.subjects()
    subjects.value = response.data
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || 'Could not load subjects.'
  } finally {
    isLoading.value = false
  }
}

async function saveSubject() {
  isSaving.value = true
  errorMessage.value = ''

  try {
    if (editingId.value) {
      await adminService.updateSubject(editingId.value, { name: form.name })
    } else {
      await adminService.createSubject({ name: form.name })
    }
    resetForm()
    await loadSubjects()
  } catch (error) {
    errorMessage.value = error.response?.data?.name?.[0] || 'Could not save subject.'
  } finally {
    isSaving.value = false
  }
}

async function deleteSubject(id) {
  errorMessage.value = ''

  try {
    await adminService.deleteSubject(id)
    await loadSubjects()
  } catch {
    errorMessage.value = 'Could not delete subject. It may already be linked to assignments or results.'
  }
}

onMounted(loadSubjects)
</script>

<template>
  <section class="d-grid gap-3">
    <div class="d-flex flex-column flex-md-row justify-content-between gap-3">
      <div>
        <h2 class="h4 mb-1">Subjects</h2>
        <p class="text-secondary mb-0">Create and manage subjects.</p>
      </div>
      <input v-model="search" class="form-control search-input" type="search" placeholder="Search subjects" />
    </div>

    <form class="content-section admin-form-grid" @submit.prevent="saveSubject">
      <div>
        <label class="form-label" for="subjectName">Subject name</label>
        <input id="subjectName" v-model.trim="form.name" class="form-control" required />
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
            <th class="text-end">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in filteredSubjects" :key="item.id">
            <td>{{ item.name }}</td>
            <td>
              <div class="d-flex justify-content-end gap-2">
                <button class="btn btn-sm btn-outline-secondary icon-button" type="button" @click="editSubject(item)">
                  <Edit :size="16" />
                </button>
                <button class="btn btn-sm btn-outline-danger icon-button" type="button" @click="deleteSubject(item.id)">
                  <Trash2 :size="16" />
                </button>
              </div>
            </td>
          </tr>
          <tr v-if="filteredSubjects.length === 0">
            <td colspan="2" class="text-center text-secondary py-4">No subjects found</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
