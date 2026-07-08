import { defineStore } from 'pinia'

export const useResultStore = defineStore('results', {
  state: () => ({
    items: [],
    loading: false,
    error: null,
  }),
})
