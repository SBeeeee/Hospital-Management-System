<template>
    <div v-if="show" :class="`alert alert-${type} alert-dismissible fade show`" role="alert">
      <i :class="`bi ${icon}`"></i> {{ message }}
      <button type="button" class="btn-close" @click="$emit('close')"></button>
    </div>
  </template>
  
  <script>
  export default {
    name: 'AlertMessage',
    props: {
      type: {
        type: String,
        default: 'info'
      },
      message: {
        type: String,
        required: true
      },
      show: {
        type: Boolean,
        default: true
      }
    },
    computed: {
      icon() {
        const icons = {
          success: 'bi-check-circle',
          danger: 'bi-exclamation-triangle',
          warning: 'bi-exclamation-circle',
          info: 'bi-info-circle'
        }
        return icons[this.type] || 'bi-info-circle'
      }
    },
    emits: ['close']
  }
  </script>