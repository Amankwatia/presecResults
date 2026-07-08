import { createRouter, createWebHistory } from 'vue-router'

import { useAuthStore } from '../stores/authStore'
import AdminLayout from '../layouts/AdminLayout.vue'
import AuthLayout from '../layouts/AuthLayout.vue'
import TeacherLayout from '../layouts/TeacherLayout.vue'
import LoginView from '../views/auth/LoginView.vue'
import AdminDashboard from '../views/admin/AdminDashboard.vue'
import ClassesView from '../views/admin/ClassesView.vue'
import ResultsApprovalView from '../views/admin/ResultsApprovalView.vue'
import StudentsView from '../views/admin/StudentsView.vue'
import SubjectsView from '../views/admin/SubjectsView.vue'
import TeacherAssignmentsView from '../views/admin/TeacherAssignmentsView.vue'
import TeachersView from '../views/admin/TeachersView.vue'
import AssessmentSetupView from '../views/teacher/AssessmentSetupView.vue'
import MyResultsView from '../views/teacher/MyResultsView.vue'
import ResultEntryView from '../views/teacher/ResultEntryView.vue'
import TeacherDashboard from '../views/teacher/TeacherDashboard.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/login' },
    {
      path: '/',
      component: AuthLayout,
      children: [{ path: 'login', name: 'login', component: LoginView, meta: { guestOnly: true } }],
    },
    {
      path: '/admin',
      component: AdminLayout,
      meta: { requiresAuth: true, role: 'admin' },
      children: [
        { path: '', redirect: '/admin/dashboard' },
        { path: 'dashboard', name: 'admin-dashboard', component: AdminDashboard },
        { path: 'teachers', name: 'admin-teachers', component: TeachersView },
        { path: 'students', name: 'admin-students', component: StudentsView },
        { path: 'classes', name: 'admin-classes', component: ClassesView },
        { path: 'subjects', name: 'admin-subjects', component: SubjectsView },
        {
          path: 'teacher-assignments',
          name: 'admin-teacher-assignments',
          component: TeacherAssignmentsView,
        },
        { path: 'results', name: 'admin-results', component: ResultsApprovalView },
      ],
    },
    {
      path: '/teacher',
      component: TeacherLayout,
      meta: { requiresAuth: true, role: 'teacher' },
      children: [
        { path: '', redirect: '/teacher/dashboard' },
        { path: 'dashboard', name: 'teacher-dashboard', component: TeacherDashboard },
        {
          path: 'assessment-setup',
          name: 'teacher-assessment-setup',
          component: AssessmentSetupView,
        },
        { path: 'results/entry', name: 'teacher-result-entry', component: ResultEntryView },
        { path: 'results', name: 'teacher-results', component: MyResultsView },
      ],
    },
  ],
})

router.beforeEach((to) => {
  const authStore = useAuthStore()

  if (to.meta.guestOnly && authStore.isAuthenticated) {
    return authStore.role === 'admin' ? '/admin/dashboard' : '/teacher/dashboard'
  }

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    return { path: '/login', query: { redirect: to.fullPath } }
  }

  if (to.meta.role && authStore.role !== to.meta.role) {
    return authStore.role === 'admin' ? '/admin/dashboard' : '/teacher/dashboard'
  }

  return true
})

export default router
