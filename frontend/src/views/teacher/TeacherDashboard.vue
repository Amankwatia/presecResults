<script setup>
import { BookOpen, GraduationCap } from '@lucide/vue'
import { onMounted, ref } from 'vue'

import DashboardCard from '../../components/DashboardCard.vue'
import LoadingSpinner from '../../components/LoadingSpinner.vue'
import { teacherService } from '../../services/teacherService'

const stats = ref({
  total_assignments: 0,
  draft_results: 0,
  submitted_results: 0,
  approved_results: 0,
})
const assignments = ref([])
const isLoading = ref(true)
const errorMessage = ref('')

async function loadDashboard() {
  isLoading.value = true
  errorMessage.value = ''

  try {
    const [dashboardResponse, assignmentsResponse] = await Promise.all([
      teacherService.dashboard(),
      teacherService.assignments(),
    ])
    stats.value = dashboardResponse.data
    assignments.value = assignmentsResponse.data
  } catch (error) {
    errorMessage.value = error.response?.data?.detail || 'Could not load teacher dashboard.'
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
      <p class="text-secondary mb-0">Assigned classes, drafts, submissions, and approved results.</p>
    </div>

    <LoadingSpinner v-if="isLoading" />

    <div v-else-if="errorMessage" class="alert alert-danger mb-0" role="alert">
      {{ errorMessage }}
    </div>

    <template v-else>
      <div class="dashboard-grid">
        <DashboardCard label="Assignments" :value="stats.total_assignments" />
        <DashboardCard label="Draft Results" :value="stats.draft_results" />
        <DashboardCard label="Submitted" :value="stats.submitted_results" />
        <DashboardCard label="Approved" :value="stats.approved_results" />
      </div>

      <div class="d-grid gap-3">
        <div>
          <h3 class="h5 mb-1">My Assignments</h3>
          <p class="text-secondary mb-0">Class-subject combinations available for assessment setup and result entry.</p>
        </div>

        <div class="assignment-card-grid">
          <article v-for="assignment in assignments" :key="assignment.id" class="assignment-card border bg-white">
            <div class="assignment-icon">
              <GraduationCap :size="22" />
            </div>
            <div>
              <p class="text-secondary small mb-1">{{ assignment.school_class_name }}</p>
              <h4 class="h6 mb-1">{{ assignment.subject_name }}</h4>
              <p class="small mb-0">
                <BookOpen :size="14" />
                <span>{{ assignment.teacher_name }}</span>
              </p>
            </div>
          </article>

          <div v-if="assignments.length === 0" class="content-section text-secondary">
            No class-subject assignments yet.
          </div>
        </div>
      </div>
    </template>
  </section>
</template>
