<script setup>
defineProps({
  label: {
    type: String,
    required: true,
  },
  value: {
    type: [Number, String],
    required: true,
  },
})
</script>

<template>
  <div class="dashboard-card border bg-white">
    <p class="dashboard-card-label mb-0">{{ label }}</p>
    <strong class="dashboard-card-value">{{ value }}</strong>
  </div>
</template>
