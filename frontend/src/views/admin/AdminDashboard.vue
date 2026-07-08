<script setup>
import { onMounted, ref } from 'vue'

import DashboardCard from '../../components/DashboardCard.vue'
import LoadingSpinner from '../../components/LoadingSpinner.vue'
import { adminService } from '../../services/adminService'

const stats = ref({
  total_teachers: 0,
  total_students: 0,
  total_classes: 0,
  total_subjects: 0,
  total_results_entered: 0,
  results_pending_approval: 0,
})
const isLoading = ref(true)
const errorMessage = ref('')

async function loadDashboard() {
  isLoading.value = true
  errorMessage.value = ''

  try {
    const response = await adminService.dashboard()
    stats.value = response.data
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || 'Could not load dashboard data.'
  } finally {
    isLoading.value = false
  }
}

onMounted(loadDashboard)
</script>

<template>
  <section class="d-grid gap-4">
    <div>
      <h2 class="h4 mb-1">Dashboard</h2>
      <p class="text-secondary mb-0">Overview of teachers, students, classes, subjects, and results.</p>
    </div>

    <LoadingSpinner v-if="isLoading" />

    <div v-else-if="errorMessage" class="alert alert-danger mb-0" role="alert">
      {{ errorMessage }}
    </div>

    <div v-else class="dashboard-grid">
      <DashboardCard label="Teachers" :value="stats.total_teachers" />
      <DashboardCard label="Students" :value="stats.total_students" />
      <DashboardCard label="Classes" :value="stats.total_classes" />
      <DashboardCard label="Subjects" :value="stats.total_subjects" />
      <DashboardCard label="Results Entered" :value="stats.total_results_entered" />
      <DashboardCard label="Pending Approval" :value="stats.results_pending_approval" />
    </div>
  </section>
</template>
