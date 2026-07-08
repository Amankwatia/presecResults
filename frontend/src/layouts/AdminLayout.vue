<script setup>
import Navbar from '../components/Navbar.vue'
import Sidebar from '../components/Sidebar.vue'
</script>

<template>
  <div class="app-shell">
    <Sidebar class="d-none d-lg-flex" role="admin" />

    <div class="offcanvas offcanvas-start text-bg-dark" tabindex="-1" id="mobileSidebar">
      <div class="offcanvas-body p-0">
        <Sidebar role="admin" />
      </div>
    </div>

    <div class="app-main">
      <Navbar title="Admin" />
      <main class="app-content">
        <RouterView />
      </main>
    </div>
  </div>
</template>
