<script setup>
import { BookOpen, ClipboardCheck, GraduationCap, LayoutDashboard, Users } from '@lucide/vue'

defineProps({
  role: {
    type: String,
    required: true,
  },
})

const adminLinks = [
  { label: 'Dashboard', to: '/admin/dashboard', icon: LayoutDashboard },
  { label: 'Teachers', to: '/admin/teachers', icon: Users },
  { label: 'Students', to: '/admin/students', icon: GraduationCap },
  { label: 'Classes', to: '/admin/classes', icon: BookOpen },
  { label: 'Subjects', to: '/admin/subjects', icon: BookOpen },
  { label: 'Assignments', to: '/admin/teacher-assignments', icon: ClipboardCheck },
  { label: 'Approvals', to: '/admin/results', icon: ClipboardCheck },
]

const teacherLinks = [
  { label: 'Dashboard', to: '/teacher/dashboard', icon: LayoutDashboard },
  { label: 'Assessment Setup', to: '/teacher/assessment-setup', icon: ClipboardCheck },
  { label: 'Result Entry', to: '/teacher/results/entry', icon: GraduationCap },
  { label: 'My Results', to: '/teacher/results', icon: BookOpen },
]
</script>

<template>
  <aside class="app-sidebar bg-dark text-white">
    <div class="sidebar-brand">
      <span class="brand-mark">SR</span>
      <span class="sidebar-brand-title fw-semibold">Results System</span>
    </div>

    <nav class="nav flex-column gap-1">
      <RouterLink
        v-for="link in role === 'admin' ? adminLinks : teacherLinks"
        :key="link.to"
        :to="link.to"
        class="nav-link app-sidebar-link"
        active-class="active"
      >
        <component :is="link.icon" :size="18" />
        <span>{{ link.label }}</span>
      </RouterLink>
    </nav>
  </aside>
</template>
